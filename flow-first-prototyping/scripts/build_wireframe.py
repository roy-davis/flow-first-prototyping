#!/usr/bin/env python3
"""Build and check the proto.wireframe clickable wireframe.

Usage:
    python3 build_wireframe.py [docs/ux-ui] [--no-smoke] [--walks N]

Reads docs/ux-ui/wireframe/wireframe.spec.json, checks it against the page
state charts and screen projections, merges it into assets/wireframe-shell.html
and writes docs/ux-ui/wireframe/index.html.

The spec may not invent behaviour. Build fails when:
  - a spec state is not a chart state, or a chart state has no spec state
  - a spec transition does not cite an existing chart transition (from + trigger),
    or lands on a screen the chart does not exit to
  - a chart transition has no spec transition
  - a non-system transition cannot be fired from any button in its state
  - a button's bucket differs from the projection bucket of the transition it fires
  - a button names a trigger that no transition uses

Kind, story, state labels and screen names are copied from the charts, so the
spec never restates them. With Node available, a smoke test then loads the
built page in a minimal fake DOM, renders every state and clicks at random
through the prototype, failing on any exception, an unreachable state, an
ambiguous transition, or a broken invariant.
"""
from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SHELL = SKILL / "assets" / "wireframe-shell.html"
PLACEHOLDER = "/*__WIREFRAME_SPEC__*/null"
STATE_ID = re.compile(r"^PG\d+_[A-Z]+$")


def table(text: str, heading: str) -> list[dict[str, str]]:
    """Rows of the first table under a heading, keyed by header cell."""
    m = re.search(rf"^{re.escape(heading)}\s*$(.*?)(?=^#{{1,{heading.count('#')}}}\s|\Z)", text, re.S | re.M)
    if not m:
        return []
    lines = [l for l in m.group(1).splitlines() if l.startswith("|")]
    if len(lines) < 2:
        return []
    cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
    head = cells(lines[0])
    return [dict(zip(head, cells(l))) for l in lines[2:]]


def load_charts(root: Path):
    states, transitions, screens = {}, [], {}
    for path in sorted((root / "statecharts" / "pages").glob("pg*.md")):
        text = path.read_text()
        title = re.search(r"^# (PG\d+) (.+?) — ", text, re.M)
        if title:
            screens[title.group(1)] = title.group(2).strip()
        for label, sid in re.findall(r'^\s*state "([^"]+)" as (\w+)', text, re.M):
            if STATE_ID.match(sid):
                states[sid] = {"label": label, "screen": sid.split("_")[0]}
        for row in table(text, "## Transitions"):
            transitions.append({
                "from": row.get("From", ""), "trigger": row.get("Trigger", ""), "to": row.get("To", ""),
                "kind": row.get("Kind", ""), "story": row.get("Mapped story", ""), "file": path.name,
            })
    return states, transitions, screens


def load_buckets(root: Path) -> list[tuple[str, str, str, str]]:
    rows = []
    for path in sorted((root / "screen-projections").glob("pg*.md")):
        for row in table(path.read_text(), "## Transition priority"):
            key = next((k for k in row if k.startswith("From")), None)
            parts = [p.strip() for p in (row.get(key) or "").split("→")]
            if len(parts) == 3:
                rows.append((parts[0], parts[1], parts[2], row.get("Bucket", "").strip()))
    return rows


def projection_bucket(rows, frm: str, trigger: str, to: str) -> str | None:
    exact = [b for f, t, d, b in rows if f == frm and t == trigger]
    if exact:
        return exact[0]
    loose = [b for f, t, d, b in rows if f == frm and d == to and (trigger.startswith(t) or t.startswith(trigger))]
    return loose[0] if len(loose) == 1 else None


def walk_buttons(nodes, frags, seen=None):
    """Every btn element reachable in a UI tree, following fragments once."""
    seen = seen or set()
    for n in nodes or []:
        if not isinstance(n, dict):
            continue
        if n.get("t") == "btn":
            yield n
        if n.get("t") == "frag" and n.get("name") not in seen:
            yield from walk_buttons(frags.get(n.get("name"), []), frags, seen | {n.get("name")})
        for key in ("children",):
            yield from walk_buttons(n.get(key), frags, seen)
        for key in ("left", "right"):
            if isinstance(n.get(key), dict):
                yield from walk_buttons([n[key]], frags, seen)


def check(spec: dict, root: Path) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    chart_states, chart_rows, screens = load_charts(root)
    buckets = load_buckets(root)
    states = spec.get("states", {})
    frags = spec.get("fragments", {})

    for sid in chart_states:
        if sid not in states:
            errors.append(f"chart state {sid} ({chart_states[sid]['label']}) has no wireframe state")
    for sid, st in states.items():
        if sid not in chart_states:
            errors.append(f"wireframe state {sid} is not in any page chart")
            continue
        if st.get("label") and st["label"] != chart_states[sid]["label"]:
            errors.append(f"{sid} label '{st['label']}' differs from chart label '{chart_states[sid]['label']}' (omit it; the build copies it)")
        st["label"] = chart_states[sid]["label"]
        st["screen"] = chart_states[sid]["screen"]
        for key in ("over",):
            if st.get(key) and st[key] not in states:
                errors.append(f"{sid}.{key} names unknown state {st[key]}")
    if spec.get("start") not in states:
        errors.append(f"start state {spec.get('start')} is not a wireframe state")
    spec["screens"] = {k: screens[k] for k in sorted(screens)}

    covered = set()
    for i, t in enumerate(spec.get("transitions", [])):
        where = f"transition {i + 1} ({t.get('from')} —{t.get('trigger')}→)"
        frm = t.get("from")
        frm_chart = "[*]" if frm == "*" else frm
        rows = [r for r in chart_rows if r["from"] == frm_chart and r["trigger"] == t.get("chart")]
        if not rows:
            errors.append(f"{where}: cites chart trigger '{t.get('chart')}', which {frm_chart} does not have")
            continue
        row = rows[0]
        covered.add((row["from"], row["trigger"]))
        t["kind"], t["story"] = row["kind"], ("" if row["story"].startswith("—") else row["story"])
        targets = t.get("targets") or ([t["to"]] if t.get("to") else [])
        if t.get("toExpr") and not t.get("targets"):
            errors.append(f"{where}: toExpr needs a targets list so the build can check it")
        if not targets:
            errors.append(f"{where}: needs to, or toExpr with targets")
        for tgt in targets:
            if tgt not in states:
                errors.append(f"{where}: target {tgt} is not a wireframe state")
            elif row["to"].startswith("Exit_"):
                want = row["to"].split("_", 1)[1]
                if not tgt.startswith(want + "_"):
                    errors.append(f"{where}: chart exits to {want} but wireframe lands on {tgt}")
            elif tgt != row["to"]:
                errors.append(f"{where}: chart goes to {row['to']} but wireframe lands on {tgt}")

    for r in chart_rows:
        if (r["from"], r["trigger"]) not in covered:
            errors.append(f"chart transition {r['from']} —{r['trigger']}→ {r['to']} ({r['file']}) has no wireframe transition")

    all_triggers = {t.get("trigger") for t in spec.get("transitions", [])}
    fired = set()
    for sid, st in states.items():
        outgoing = [t for t in spec.get("transitions", []) if t.get("from") == sid]
        for b in walk_buttons(st.get("ui"), frags):
            on = b.get("on", [])
            for trig in on:
                if trig not in all_triggers:
                    errors.append(f"{sid}: button '{b.get('label')}' fires unknown trigger '{trig}'")
            for t in outgoing:
                if t.get("trigger") not in on:
                    continue
                fired.add(id(t))
                t["viaButton"] = True
                if t.get("kind") == "system":
                    continue
                want = projection_bucket(buckets, sid, t["chart"], t["to"] if t.get("to") else (t.get("targets") or [""])[0])
                if want is None:
                    warnings.append(f"{sid}: no projection bucket found for '{t['chart']}'")
                elif b.get("bucket") != want:
                    errors.append(f"{sid}: button '{b.get('label')}' is {b.get('bucket')} but the projection puts '{t['chart']}' in {want}")
    for t in spec.get("transitions", []):
        if t.get("from") == "*" or t.get("kind") == "system" or t.get("auto") or t.get("after"):
            continue
        if id(t) not in fired:
            errors.append(f"{t.get('from')} —{t.get('chart')}→: no button in {t.get('from')} fires trigger '{t.get('trigger')}'")

    gaps = len(re.findall(r"\[copy gap", json.dumps(spec)))
    if gaps:
        warnings.append(f"{gaps} copy gap marker(s) — copy the screen specs do not define; resolve in proto.screens")
    return errors, warnings


SMOKE = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const walks = Number(process.argv[3] || 200), steps = Number(process.argv[4] || 80);
const code = html.match(/<script>([\s\S]*)<\/script>/)[1];
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
class N {
  constructor(tag) { this.tagName = tag; this.className = ""; this.children = []; this.parent = null; this._text = ""; this.disabled = false; this.onclick = null; this.title = "";
    const self = this; this.classList = { add: (c) => { self.className += " " + c; }, remove: (c) => { self.className = self.className.split(" ").filter((x) => x !== c).join(" "); } }; }
  get childNodes() { return this.children; }
  appendChild(n) { n.parent = this; this.children.push(n); return n; }
  append(...ns) { ns.forEach((n) => this.appendChild(n)); }
  remove() { if (this.parent) this.parent.children = this.parent.children.filter((x) => x !== this); }
  set innerHTML(v) { this.children = []; } set textContent(v) { this.children = []; this._text = String(v); }
  get textContent() { return this._text + this.children.map((c) => c.textContent).join(""); }
  all() { return [this, ...this.children.flatMap((c) => c.all())]; }
  querySelectorAll(sel) { const cls = sel.split(",").map((s) => s.trim().replace(".", "")); return this.all().filter((n) => n !== this && cls.some((c) => n.className.split(" ").includes(c))); }
}
const T = (s) => { const n = new N("#text"); n._text = s; return n; };
const ids = {}; for (const id of ["phone", "alias", "screen", "panel"]) { ids[id] = new N("div"); }
ids.phone.append(ids.alias, ids.screen);
let timers = []; let tid = 0;
globalThis.setTimeout = (f, ms) => { timers.push({ id: ++tid, f }); return tid; };
globalThis.clearTimeout = (id) => { timers = timers.filter((t) => t.id !== id); };
globalThis.location = { hash: "" };
globalThis.document = { title: "", body: new N("body"), createElement: (t) => new N(t), createTextNode: T, getElementById: (id) => ids[id] };
new Function(code)();
const W = globalThis.__wireframe;
const SPEC = JSON.parse(code.match(/const SPEC = ([\s\S]*?);\n  if \(!SPEC\)/)[1]);
const problems = new Set(); const seen = new Set(); const rendered = new Set();
const btns = (root) => root.all().filter((n) => n.tagName === "button" && !n.disabled && n.onclick);
const panelBtn = (label) => btns(ids.panel).find((b) => b.textContent.startsWith(label));
function audit(where) {
  const s = W.state(); seen.add(s);
  for (const v of W.violations()) problems.add(`invariant '${v}' broken in ${s} (${where})`);
  const groups = {};
  for (const t of W.outgoing(s)) { if (t.guard && /\ba\b/.test(t.guard)) continue; (groups[t.trigger] = groups[t.trigger] || []).push(t); }
  for (const [trig, ts] of Object.entries(groups)) { const live = ts.filter((t) => W.passes(t)); if (live.length > 1) problems.add(`ambiguous: ${live.length} '${trig}' transitions pass in ${s}`); }
}
const safe = (f, where) => { try { f(); } catch (e) { problems.add(`${where}: ${e.message}`); } };
// 1. Every state renders from its jump seed.
for (const sid of Object.keys(SPEC.states)) {
  const b = btns(ids.panel).find((x) => x.title === SPEC.states[sid].label && x.textContent === sid.split("_")[1]);
  if (!b) { problems.add(`no jump button for ${sid}`); continue; }
  safe(() => b.onclick(), `rendering ${sid}`); rendered.add(W.state()); audit(`jump ${sid}`);
}
// 2. Random walks, each from the start or from a seeded state, clicking anything enabled,
//    firing system events, timers and app restarts.
const jumps = btns(ids.panel).filter((b) => /^[A-Z]+$/.test(b.textContent) && b.title);
const fired = new Set();
for (let w = 0; w < walks; w++) {
  safe(() => panelBtn("Reset").onclick(), "reset");
  if (w % 2) safe(() => jumps[Math.floor(rnd() * jumps.length)].onclick(), "jump");
  for (let k = 0; k < steps; k++) {
    const options = [...btns(ids.screen), ...ids.phone.querySelectorAll(".sheet").flatMap((s) => btns(s)), ...btns(ids.panel).filter((b) => /^⚡|^Restart app/.test(b.textContent))];
    if (timers.length && rnd() < 0.25) { const t = timers.shift(); safe(t.f, `timer in ${W.state()}`); audit("timer"); continue; }
    if (!options.length) { problems.add(`dead end in ${W.state()}`); break; }
    const b = options[Math.floor(rnd() * options.length)]; const from = W.state();
    safe(() => b.onclick(), `clicking '${b.textContent}' in ${from}`); audit(`after '${b.textContent}' in ${from}`);
  }
  for (const x of W.log()) if (!x.jump) fired.add(`${x.from}|${x.trigger}`);
}
const unfired = SPEC.transitions.filter((t) => t.from !== "*" && !fired.has(`${t.from}|${t.trigger}`)).map((t) => `${t.from} —${t.chart}→`);
const missing = Object.keys(SPEC.states).filter((s) => !seen.has(s));
const total = SPEC.transitions.filter((t) => t.from !== "*").length;
console.log(JSON.stringify({ states: Object.keys(SPEC.states).length, reached: Object.keys(SPEC.states).length - missing.length, missing, fired: total - unfired.length, total, unfired, problems: [...problems].slice(0, 30) }));
"""


def smoke(built: Path, walks: int) -> tuple[list[str], str]:
    node = shutil.which("node")
    if not node:
        return [], "smoke test skipped: node not found"
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "smoke.js"
        script.write_text(SMOKE)
        run = subprocess.run([node, str(script), str(built), str(walks), "80"], capture_output=True, text=True, timeout=300)
    if run.returncode != 0:
        msg = [l for l in run.stderr.splitlines() if l.strip() and not l.strip().startswith("at ")]
        return [f"smoke test crashed: " + " | ".join(msg[:6])], ""
    result = json.loads(run.stdout.strip().splitlines()[-1])
    errors = list(result["problems"])
    if result["missing"]:
        errors.append("states never reached: " + ", ".join(result["missing"]))
    for t in result["unfired"]:
        print(f"warning: random walks never fired {t}; click it by hand")
    return errors, (f"smoke test: {walks} random walks; every state rendered; {result['reached']}/{result['states']} states reached; "
                    f"{result['fired']}/{result['total']} transitions fired; no exceptions, ambiguous guards or broken invariants")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = Path(args[0] if args else "docs/ux-ui").resolve()
    walks = 200
    if "--walks" in sys.argv:
        walks = int(sys.argv[sys.argv.index("--walks") + 1])
        args = [a for a in args if a != str(walks)]
    spec_path = root / "wireframe" / "wireframe.spec.json"
    if not spec_path.exists():
        print(f"No spec at {spec_path}")
        return 1
    spec = json.loads(spec_path.read_text())
    errors, warnings = check(spec, root)
    for w in warnings:
        print(f"warning: {w}")
    if errors:
        print("Wireframe build: FAIL")
        for e in errors:
            print(f"- {e}")
        return 1
    shell = SHELL.read_text()
    assert PLACEHOLDER in shell, "wireframe shell is missing its spec placeholder"
    payload = json.dumps(spec, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    built = root / "wireframe" / "index.html"
    title = html.escape(spec.get("title", "Prototype"))
    meta = (f'<meta name="claude:search" content="Clickable greyscale wireframe of the {title} app. '
            'Tap through its screens on a phone-sized frame while a side panel jumps to any state, fires system events '
            'and traces each transition. A low-fidelity, state-chart-driven prototype with no visual design.">')
    shell = shell.replace("<title>Wireframe</title>\n<!--__WIREFRAME_META__-->", f"<title>{title} — wireframe</title>\n{meta}")
    built.write_text(shell.replace(PLACEHOLDER, payload))
    summary = ""
    if "--no-smoke" not in sys.argv:
        smoke_errors, summary = smoke(built, walks)
        if smoke_errors:
            print("Wireframe build: FAIL (built, but the smoke test found problems)")
            for e in smoke_errors:
                print(f"- {e}")
            return 1
    n_t = len(spec.get("transitions", []))
    print("Wireframe build: PASS")
    print(f"States: {len(spec['states'])} across {len(spec['screens'])} screens; transitions: {n_t}")
    if summary:
        print(summary)
    print(f"Wrote {built.relative_to(root.parent.parent) if root.parent.parent in built.parents else built}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
