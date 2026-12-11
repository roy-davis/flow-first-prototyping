#!/usr/bin/env python3
"""Validate state-first charts, the intent chain, and state-to-view projections."""

from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path


MERMAID_BLOCK = re.compile(r"```mermaid\s+(stateDiagram-v2.*?)```", re.DOTALL)
TRANSITION = re.compile(
    r"^\s*(\[\*\]|[A-Za-z][A-Za-z0-9_]*)\s*-->\s*(\[\*\]|[A-Za-z][A-Za-z0-9_]*)",
    re.MULTILINE,
)
FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)

STORY_WEIGHTS = {"primary", "secondary", "tertiary"}
FREQUENCIES = {"high", "medium", "low", "unknown"}
PATH_TYPES = {"Primary", "Alternate", "Edge"}
KINDS = {
    "advance",
    "pause",
    "resume",
    "reset",
    "cancel",
    "destroy",
    "recover",
    "system",
}
BUCKETS = {"hero", "secondary", "demoted", "latent", "system"}
PLACEHOLDER = re.compile(r"^\[.*\]$")


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Minimal YAML-subset reader: scalars and inline lists only."""
    match = FRONTMATTER.match(text)
    if not match:
        return None
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        line = line.split("#", 1)[0].rstrip()
        if not line or line.startswith(" ") or ":" not in line:
            continue
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def inline_list(value: str) -> list[str]:
    return [item.strip().strip('"').strip("'") for item in value.strip("[]").split(",") if item.strip()]


def section_rows(text: str, heading: str) -> list[list[str]]:
    """Table rows under a heading, up to the next heading of the same or higher level."""
    pattern = re.compile(
        rf"^{re.escape(heading)}\s*$(.*?)(?=^#{{1,{heading.count('#')}}}\s|\Z)",
        re.DOTALL | re.MULTILINE,
    )
    match = pattern.search(text)
    if not match:
        return []

    parsed: list[tuple[list[str], bool]] = []
    for line in match.group(1).splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not cells:
            continue
        separator = bool("".join(cells)) and set("".join(cells)) <= {"-", ":"}
        parsed.append((cells, separator))

    # A row immediately followed by a |---| separator is a header row.
    rows: list[list[str]] = []
    for index, (cells, separator) in enumerate(parsed):
        if separator:
            continue
        if index + 1 < len(parsed) and parsed[index + 1][1]:
            continue
        rows.append(cells)
    return rows


def is_placeholder(value: str) -> bool:
    return not value or value in {"", "—", "-", "–"} or bool(PLACEHOLDER.match(value))


def declared_states(block: str) -> dict[str, str]:
    return {
        alias: label
        for label, alias in re.findall(
            r'^\s*state\s+"([^"]+)"\s+as\s+([A-Za-z][A-Za-z0-9_]*)',
            block,
            re.MULTILINE,
        )
    }


def table_rows(path: Path) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not cells or cells[0] in {"ID", "---"} or set(cells[0]) == {"-"}:
            continue
        rows.append(cells)
    return rows


def validate_chart(text: str, label: str, errors: list[str]) -> int:
    blocks = MERMAID_BLOCK.findall(text)
    if len(blocks) != 1:
        errors.append(f"{label} must contain exactly one Mermaid stateDiagram-v2 block; found {len(blocks)}")
        return 0
    block = blocks[0]
    aliases = set(declared_states(block))
    transitions = TRANSITION.findall(block)
    for source, destination in transitions:
        for endpoint in (source, destination):
            if endpoint != "[*]" and endpoint not in aliases:
                errors.append(f"{label} transition references undeclared state alias {endpoint}")
    return len(transitions)


def collect_intent(
    root: Path, errors: list[str], warnings: list[str]
) -> tuple[dict[str, dict[str, str]], bool]:
    """Read journey/story/flow frontmatter and validate the intent chain.

    Returns the story index and whether the project has been migrated to IDs.
    """
    journeys: dict[str, dict[str, str]] = {}
    stories: dict[str, dict[str, str]] = {}
    seen_ids: dict[str, str] = {}
    scanned = 0
    with_frontmatter = 0

    for layer, folder, prefix in (
        ("journey", "journeys", "JN"),
        ("story", "stories", "US"),
        ("flow", "flows", "FL"),
    ):
        directory = root / folder
        if not directory.exists():
            continue
        for path in sorted(directory.glob("*.md")):
            if path.name == "overview.md":
                continue
            scanned += 1
            fields = parse_frontmatter(path.read_text(encoding="utf-8"))
            if fields is None:
                continue
            with_frontmatter += 1
            artifact_id = fields.get("id", "")
            if not artifact_id:
                errors.append(f"{folder}/{path.name} has frontmatter but no id")
                continue
            if not re.fullmatch(rf"{prefix}\d+", artifact_id):
                errors.append(f"{folder}/{path.name} id {artifact_id} does not match {prefix}nn")
            if artifact_id in seen_ids:
                errors.append(f"duplicate id {artifact_id} in {path.name} and {seen_ids[artifact_id]}")
            else:
                seen_ids[artifact_id] = path.name
            fields["_file"] = path.name
            if layer == "journey":
                journeys[artifact_id] = fields
            elif layer == "story":
                stories[artifact_id] = fields

    migrated = with_frontmatter > 0
    if scanned and not migrated:
        warnings.append(
            f"no frontmatter found in {scanned} journey/story/flow files — "
            "project predates the intent ontology; run the migration in change-patterns.md"
        )
        return stories, False
    if scanned and with_frontmatter < scanned:
        warnings.append(
            f"{scanned - with_frontmatter} of {scanned} journey/story/flow files have no frontmatter — partial migration"
        )

    for story_id, fields in sorted(stories.items()):
        name = fields["_file"]
        weight = fields.get("story_weight", "")
        frequency = fields.get("frequency", "")
        path_type = fields.get("path_type", "")

        if weight not in STORY_WEIGHTS:
            errors.append(f"stories/{name} story_weight {weight or '(missing)'} not in {sorted(STORY_WEIGHTS)}")
        if frequency not in FREQUENCIES:
            errors.append(f"stories/{name} frequency {frequency or '(missing)'} not in {sorted(FREQUENCIES)}")
        elif frequency == "unknown":
            warnings.append(f"stories/{name} frequency is unknown — projection will assume medium")
        if path_type not in PATH_TYPES:
            errors.append(f"stories/{name} path_type {path_type or '(missing)'} not in {sorted(PATH_TYPES)}")

        journey_id = fields.get("journey", "")
        if journey_id and journeys and journey_id not in journeys:
            errors.append(f"stories/{name} references unknown journey {journey_id}")

    # A journey's primary path should be reflected by at least one Primary story.
    for journey_id, fields in sorted(journeys.items()):
        owned = [s for s in stories.values() if s.get("journey") == journey_id]
        if owned and not any(s.get("path_type") == "Primary" for s in owned):
            errors.append(
                f"journeys/{fields['_file']} ({journey_id}) has {len(owned)} stories but none on the primary path"
            )

    return stories, migrated


def validate_transitions_table(
    text: str,
    label: str,
    edges: set[tuple[str, str]],
    stories: dict[str, dict[str, str]],
    errors: list[str],
    warnings: list[str],
) -> None:
    rows = section_rows(text, "## Transitions")
    if not rows:
        warnings.append(f"{label} has no Transitions table — story ownership and kinds cannot be checked")
        return

    tabled: set[tuple[str, str]] = set()
    for cells in rows:
        if len(cells) < 5:
            errors.append(f"{label} Transitions row has fewer than 5 columns: {' | '.join(cells)}")
            continue
        source, _trigger, destination, kind, story = cells[0], cells[1], cells[2], cells[3], cells[4]
        if is_placeholder(source) or is_placeholder(destination):
            continue
        tabled.add((source, destination))
        if (source, destination) not in edges:
            errors.append(f"{label} Transitions row {source} --> {destination} has no matching Mermaid edge")
        if kind not in KINDS:
            errors.append(f"{label} transition {source} --> {destination} kind {kind or '(missing)'} not in {sorted(KINDS)}")
        story_id = story.split()[0] if story else ""
        if kind == "system" or story.startswith("—"):
            continue
        if not re.fullmatch(r"US\d+", story_id):
            errors.append(f"{label} user transition {source} --> {destination} has no owning story")
        elif stories and story_id not in stories:
            errors.append(f"{label} transition {source} --> {destination} references unknown story {story_id}")

    for source, destination in sorted(edges - tabled):
        if source == "[*]" or destination == "[*]":
            continue
        errors.append(f"{label} Mermaid edge {source} --> {destination} has no Transitions row")


def validate_projection_buckets(text: str, label: str, errors: list[str]) -> None:
    rows = section_rows(text, "## Transition priority")
    hero = 0
    for cells in rows:
        bucket = next((cell for cell in cells if cell in BUCKETS), None)
        if bucket is None:
            joined = " | ".join(cells)
            if "/" in joined or is_placeholder(cells[0]):
                continue  # template row listing the allowed values
            errors.append(f"{label} transition-priority row has no bucket: {joined}")
            continue
        if bucket == "hero":
            hero += 1

    slices = len(section_rows(text, "## State-to-view projection"))
    if hero > max(slices, 1):
        errors.append(f"{label} derives {hero} hero actions across {slices} view slices; ceiling is one per slice")
    if "Ceiling check:" not in text:
        errors.append(f"{label} Density decision lacks a Ceiling check line")


def validate_screen_buckets(text: str, label: str, errors: list[str]) -> None:
    rows = section_rows(text, "### Actions")
    hero = 0
    for cells in rows:
        bucket = next((cell for cell in cells if cell in BUCKETS), None)
        if bucket is None:
            continue
        if bucket == "hero":
            hero += 1
    # The ceiling is one hero per view slice, not per screen. Slices are the rows of
    # the spec's per-slice table: "Action hierarchy" (lean) or "Action priority and
    # density" (full). This mirrors validate_projection_buckets.
    slices = max(
        len(section_rows(text, "### Action hierarchy")),
        len(section_rows(text, "### Action priority and density")),
    )
    if hero > max(slices, 1):
        errors.append(
            f"{label} declares {hero} hero actions across {slices} view slices; "
            "a screen renders at most one per view slice"
        )


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/ux-ui").resolve()
    inventory_path = root / "screens" / "inventory.md"
    sitemap_path = root / "screens" / "sitemap.md"
    csv_path = root / "screens" / "page-state-design-links.csv"
    states_path = root / "data" / "states.md"
    application_path = root / "statecharts" / "application.md"
    pages_dir = root / "statecharts" / "pages"
    projections_dir = root / "screen-projections"
    screens_dir = root / "screens"
    errors: list[str] = []
    warnings: list[str] = []

    required = [inventory_path, sitemap_path, states_path, application_path, pages_dir]
    for path in required:
        if not path.exists():
            errors.append(f"missing required path: {path}")
    if errors:
        print("Structural state-chart validation: FAIL")
        print("\n".join(f"- {error}" for error in errors))
        return 1

    stories, migrated = collect_intent(root, errors, warnings)

    screens: dict[str, tuple[str, str]] = {}
    for cells in table_rows(inventory_path):
        if len(cells) >= 6 and re.fullmatch(r"PG\d{2}", cells[0]) and cells[4] == "In":
            screens[cells[0]] = (cells[1], cells[5].strip("`"))
    screen_ids_by_name = {name: screen_id for screen_id, (name, _) in screens.items()}

    sitemap_pairs: set[tuple[str, str]] = set()
    for cells in table_rows(sitemap_path):
        if len(cells) < 3:
            continue
        # A source cell of the form "Any ..." fans out to every in-scope screen.
        # Exclusions are declared in the row's own Notes cell as "excludes: PG00, PG05"
        # so no project's screen IDs are baked into this script.
        if cells[0].startswith("Any "):
            destination_id = screen_ids_by_name.get(cells[2])
            excluded = set(re.findall(r"PG\d{2}", " ".join(cells[3:]).split("excludes:", 1)[-1])) if "excludes:" in " ".join(cells[3:]) else set()
            if destination_id:
                for source_id in screens:
                    if source_id not in excluded and source_id != destination_id:
                        sitemap_pairs.add((source_id, destination_id))
            continue
        source_id = screen_ids_by_name.get(cells[0])
        destination_id = screen_ids_by_name.get(cells[2])
        if source_id and destination_id and source_id != destination_id:
            sitemap_pairs.add((source_id, destination_id))

    states_by_screen: dict[str, list[str]] = defaultdict(list)
    if csv_path.exists():
        with csv_path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                design_id = row.get("Design ID", "")
                match = re.fullmatch(r"(PG\d{2})\.([A-Z]+)", design_id)
                if match:
                    states_by_screen[match.group(1)].append(design_id.replace(".", "_"))

    application = application_path.read_text(encoding="utf-8")
    application_transition_count = validate_chart(application, "application.md", errors)
    application_block = MERMAID_BLOCK.findall(application)[0] if MERMAID_BLOCK.findall(application) else ""
    application_pairs = set(TRANSITION.findall(application_block))
    for screen_id in screens:
        count = len(re.findall(rf'\bas\s+{re.escape(screen_id)}\b', application))
        if count != 1:
            errors.append(f"application.md must define {screen_id} exactly once; found {count}")

    expected_files: set[Path] = set()
    expected_projections: set[Path] = set()
    page_aliases_by_screen: dict[str, set[str]] = {}
    state_count = 0
    page_transition_count = 0
    for screen_id, (screen_name, spec_file) in screens.items():
        has_spec_file = spec_file not in {"", "-", "—", "–", "None", "none"} and spec_file.endswith(".md")
        slug = Path(spec_file).stem if has_spec_file else slugify(screen_name)
        chart_path = pages_dir / f"{screen_id.lower()}-{slug}.md"
        expected_files.add(chart_path)
        expected_projections.add(projections_dir / f"{screen_id.lower()}-{slug}.md")
        if not chart_path.exists():
            errors.append(f"missing page chart: {chart_path.name}")
            continue
        text = chart_path.read_text(encoding="utf-8")
        page_transition_count += validate_chart(text, chart_path.name, errors)
        page_block = MERMAID_BLOCK.findall(text)[0] if MERMAID_BLOCK.findall(text) else ""
        page_pairs = set(TRANSITION.findall(page_block))
        page_states = declared_states(page_block)
        page_aliases_by_screen[screen_id] = {
            alias for alias in page_states if not alias.startswith("Exit_")
        }
        stable_page_aliases = sorted(
            alias for alias in page_states if re.fullmatch(rf"{re.escape(screen_id)}_[A-Z]+", alias)
        )
        linked_aliases = states_by_screen.get(screen_id, [])
        state_count += len(linked_aliases) if linked_aliases else len(stable_page_aliases)
        for state_alias in linked_aliases:
            if state_alias not in page_states:
                errors.append(f"{chart_path.name} does not define linked state {state_alias}")
        if not stable_page_aliases:
            errors.append(f"{chart_path.name} has no stable {screen_id}_A-style page state aliases")

        if migrated:
            validate_transitions_table(text, chart_path.name, page_pairs, stories, errors, warnings)

        outgoing_by_alias: dict[str, set[str]] = defaultdict(set)
        for source, destination in page_pairs:
            outgoing_by_alias[source].add(destination)
        failure_terms = ("error", "failed", "failure", "degraded", "blocked", "unavailable", "expired")
        for alias, label in page_states.items():
            if any(term in label.lower() for term in failure_terms) and not outgoing_by_alias.get(alias):
                errors.append(f"{chart_path.name} failure state {alias} has no recovery or safe exit")
        for source_id, destination_id in sitemap_pairs:
            if source_id != screen_id:
                continue
            exit_alias = f"Exit_{destination_id}"
            if not re.search(rf'\bas\s+{re.escape(exit_alias)}\b', text):
                errors.append(f"{chart_path.name} lacks sitemap exit {exit_alias}")
            if not any(destination == exit_alias for _, destination in page_pairs):
                errors.append(f"{chart_path.name} has no transition into sitemap exit {exit_alias}")

    actual_files = set(pages_dir.glob("*.md"))
    for extra in sorted(actual_files - expected_files):
        errors.append(f"page chart has no in-scope inventory screen: {extra.name}")

    for source_id, destination_id in sorted(sitemap_pairs):
        if (source_id, destination_id) not in application_pairs:
            errors.append(f"application.md lacks sitemap transition {source_id} --> {destination_id}")
    for source_id, destination_id in sorted(application_pairs):
        if source_id in screens and destination_id in screens and source_id != destination_id:
            if (source_id, destination_id) not in sitemap_pairs:
                errors.append(f"application.md has chart-only transition {source_id} --> {destination_id}")

    projection_count = 0
    if projections_dir.exists():
        required_headings = {
            "## Core intent",
            "## State-family applicability",
            "## Boundary-event applicability",
            "## Transition priority",
            "## State-to-view projection",
            "## Density decision",
            "## Inference and supervision",
            "## Concurrency",
            "## Gaps",
        }
        for projection_path in sorted(expected_projections):
            if not projection_path.exists():
                errors.append(f"missing screen projection: {projection_path.name}")
                continue
            projection_count += 1
            projection_text = projection_path.read_text(encoding="utf-8")
            missing_headings = sorted(
                heading for heading in required_headings if heading not in projection_text
            )
            for heading in missing_headings:
                errors.append(f"{projection_path.name} lacks required heading {heading}")
            screen_id = projection_path.name[:4].upper()
            for alias in sorted(page_aliases_by_screen.get(screen_id, set())):
                if not re.search(rf"\b{re.escape(alias)}\b", projection_text):
                    errors.append(f"{projection_path.name} does not map chart state {alias}")
            if migrated:
                validate_projection_buckets(projection_text, projection_path.name, errors)
        actual_projections = {
            path for path in projections_dir.glob("*.md") if path.name != "index.md"
        }
        for extra in sorted(actual_projections - expected_projections):
            errors.append(f"screen projection has no in-scope page chart: {extra.name}")

    if migrated:
        for screen_id, (screen_name, spec_file) in sorted(screens.items()):
            has_spec_file = spec_file not in {"", "-", "—", "–", "None", "none"} and spec_file.endswith(".md")
            spec_path = screens_dir / (Path(spec_file).name if has_spec_file else f"{slugify(screen_name)}.md")
            if spec_path.exists():
                validate_screen_buckets(spec_path.read_text(encoding="utf-8"), spec_path.name, errors)

    states_text = states_path.read_text(encoding="utf-8")
    domain_objects = len(re.findall(r"^## Object:", states_text, re.MULTILINE))
    domain_blocks = MERMAID_BLOCK.findall(states_text)
    domain_charts = len(domain_blocks)
    if domain_objects != domain_charts:
        errors.append(f"data/states.md has {domain_objects} objects but {domain_charts} Mermaid charts")
    for index, block in enumerate(domain_blocks, start=1):
        validate_chart(f"```mermaid\n{block}```", f"data/states.md chart {index}", errors)

    status = "PASS" if not errors else "FAIL"
    print(f"Structural state-chart validation: {status}")
    print(f"Domain charts: {domain_charts}")
    print(f"Application screens: {len(screens)}")
    print(f"Application transitions: {application_transition_count}")
    print(f"Page charts: {len(expected_files)}")
    print(f"Page states: {state_count}")
    print(f"Page transitions: {page_transition_count}")
    if projections_dir.exists():
        print(f"Screen projections: {projection_count}")
    print(f"Stories indexed: {len(stories)}")
    print(f"Intent ontology: {'active' if migrated else 'not migrated'}")
    if warnings:
        print("Warnings:")
        print("\n".join(f"- {warning}" for warning in warnings))
    if errors:
        print("\n".join(f"- {error}" for error in errors))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
