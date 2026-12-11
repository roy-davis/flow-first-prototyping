---
name: flow-first-prototyping
description: Build state-first rapid prototype artifacts with proto.* commands into ./docs/ux-ui, including actors, journeys, stories, flows, domain states, application and page-level state charts, state-to-view projections, focused screen specs, UI-agent rendering contracts, continuity checks, and readiness reviews. Use when the user asks to create, update, review, map, or run behavior-driven UX/UI prototyping workflows.
---

# Flow-First Prototyping

A command-driven skill for building rapid prototype artifacts from actors, journeys, stories, app shape, flows, domain states, application navigation, and page behavior. State charts define behavioral possibility before screens; state-to-view projections convert that possibility into focused visual hierarchy. All outputs are written under `./docs/ux-ui/` in the current working directory.

This file is the routing guide. Detailed templates live in `references/` and should be loaded only for the command being run.

## Core Rules

- Use `./docs/ux-ui/` as the canonical output root unless the user explicitly overrides it for the run.
- Use the `proto.*` command namespace only. Do not emit or revive older `spec.*` command names.
- For standard artifact commands, ask the input question first, validate existing context, write the requested output, list assumptions, ask about gaps, then stop.
- If the user provides input inline with the command, treat it as the answer and proceed directly to validation.
- `nothing` is valid input. Draft from existing `docs/ux-ui/` artifacts and mark inferences as assumptions.
- Do not continue to the next command automatically unless the invoked command is explicitly a shortcut workflow.
- Do not synthesize screens, UI handoffs, or generation prompts before application and page state charts exist. Run `proto.statecharts`, then `proto.project`, before `proto.screens`.
- Load `references/state-first-ui.md` for `proto.journeys`, `proto.stories`, `proto.statecharts`, `proto.project`, `proto.screens`, `proto.ui`, `proto.generate`, or generated-UI review. Journeys and stories are on this list because they record the priority data the projection later consumes; a command that captures a field must be able to see the contract that reads it.

## Intent Ontology

Two rules make the artifact chain traceable and stop the same judgement being made twice in different files.

### Stable IDs

Every artifact carries an ID in its frontmatter. IDs are allocated in file order at creation, are never reused, and survive renames — they are what every cross-reference points at.

| Layer | ID | Assigned by |
|---|---|---|
| Actor | `AC01` | `proto.actors` |
| Journey | `JN01` | `proto.journeys` |
| Story | `US01` | `proto.stories` |
| Flow | `FL01` | `proto.flows` |
| Screen | `PG01` | `proto.map` |
| Page chart | `ST-PG01` | derived from the screen ID |
| Projection | `PJ-PG01` | derived from the screen ID |

Every artifact opens with YAML frontmatter carrying its `id`, `type`, and typed links to the artifacts it depends on. Keep the existing `> File:` blockquote header as well — it is the human anchor and many template rules reference it.

### One owner per field

Each field that feeds the density decision has exactly one home. A command may read any of them; it may only write its own.

| Field | Owner | Read by | Never set in |
|---|---|---|---|
| `path_type` — Primary / Alternate / Edge | Journey | Projection, as Centrality | Story, chart, projection |
| `story_weight` — primary / secondary / tertiary | Story | Projection, as Bucket input | Journey, chart, screen |
| `frequency` — high / medium / low | Story | Projection, as Frequency | Journey, chart, screen |
| `mapped_story` — `US01` | Page chart | Projection lookup | Story, screen |
| `kind` — advance / pause / resume / reset / cancel / destroy / recover / system | Page chart | Projection, screen spec | Story, journey |
| Consequence, reversibility | Projection | Screen spec | Story, journey |
| `bucket` — hero / secondary / demoted / latent / system | Projection | Screen spec, UI-agent | Story, journey, chart |
| Scope priority — Must / Should / Nice | Story and inventory | `proto.reduce` | — |

**Scope priority and story weight are different axes and both are kept.** Scope priority answers "does this ship". Story weight answers "how loud is this on screen". A must-have altitude-calibration setting is `Must-have` and `tertiary`.

A command that cannot resolve a field it needs records a **source gap** and repairs the owning artifact. It does not substitute a judgement of its own.

## Fidelity Modes

The skill runs in one of two modes. Mode changes how deep each artifact goes, not which artifacts exist.

**Explore (default).** For idea generation and early prototyping. Templates are ceilings, not checklists: fill only the fields that shape the concept, and write `Deferred (explore)` for the rest without treating it as a gap. Screen specs use the Lean template from `references/templates/screens-ui.md`. Do not run the full Heuristic Check, Screen Robustness table, or Interaction States matrix in explore mode. Assumptions may stay coarse. The goal is the cheapest artifact set that lets a generation tool render something worth reacting to.

**Commit.** For a validated direction heading toward real build or engineering handoff. Full templates apply, deferred fields must be resolved or explicitly cut via the gauntlet, and quality reviews (`proto.reduce`, `proto.continuity`, `proto.review`) become mandatory before handoff.

Mode is set by the user saying `explore mode` or `commit mode`, or inferred: engineering handoff commands (`contracts`, `data`, `actions`, `review`) always run in commit mode and require commit-depth screen specs for in-scope screens. If specs are still lean when a commit-mode command runs, list which screens need deepening and offer to upgrade them rather than silently proceeding. State the active mode in each command's output header.

Never block exploration on completeness. In explore mode, a question the user has not answered is an assumption to note, not a reason to stop.

## Command Behavior

| Behavior | Commands | Rule |
|---|---|---|
| Standard artifact command | `brief`, `value`, `actors`, `journeys`, `stories`, `outline`, `flows`, `states`, `design`, `map`, `screens`, `prepare`, `contracts`, `data`, `actions`, `patterns`, `review` | Ask for input first, output, then stop. |
| Divergence | `explore` | Generate 2–4 genuinely different concept directions before converging; the user picks or blends one; then stop. |
| Immediate inspection | `status` | Do not ask for input; scan `docs/ux-ui/`, write `index.md`, and report progress. |
| Compiled analysis | `statecharts`, `project`, `ui` | Do not ask for input; rebuild derived charts, state-to-view projections, or UI-agent contracts from canonical artifacts. |
| Focused review | `continuity`, `reduce` | Do not ask for input; `continuity` checks flow/transition continuity, `reduce` runs the subtraction gauntlet over stories, flows, and screens; write the review, then stop. |
| Prompt-only output | `generate` | Print one screen-generation prompt; write no files. |
| Change workflow | `change` | Use the change process in `references/workflows/change-patterns.md`. |
| Shortcut workflow | `sprint`, `oneshot` | Follow `references/workflows/shortcuts.md`; these intentionally group commands. |

## Screen Quality Rules

Use these rules especially for `proto.screens`, `proto.statecharts`, `proto.ui`, and `proto.review`:

- Product-specific direction wins. Do not override explicit palette, typography, platform, CTA, or tone rules with generic preferences.
- Capture the physical context of use when it affects the screen: who is using it, where, under what constraints, and in what state of mind.
- Specify realistic data ranges: zero, typical, maximum, long text, missing data, and permission-restricted data.
- Every consequential action needs defined states: default, focus, pressed/active, disabled, loading, success feedback, error feedback, and recovery.
- Every action that moves the user between screens or states needs a source, trigger, destination, resulting state, back/exit behavior, and blocked/error path.
- Treat charts as derived views of canonical transitions. A chart may not invent a screen, state, trigger, guard, or destination absent from flows, state models, the sitemap, or screen specs.
- Treat statecharts as possibility and screens as hierarchy. Map every meaningful state, but never render the entire graph or map every state node to a separate screen by default.
- Give each projected view one core intent, at most one dominant action, and two or three directly visible secondary action intents. Partition, demote, or progressively disclose competing transitions.
- Derive each transition's bucket from story weight, path type, and frequency rather than assigning it by judgement. Screen specs and UI-agent contracts render the bucket they are given and never promote one.
- Treat cancel, reset, pause, and delete as distinct intents even when they share a destination state. Each needs its own control, label, and confirmation posture.
- Evaluate Idle, Active, Interrupted, Complete, and Error/Degraded for each consequential process. Mark inapplicable families `N/A` with a reason instead of manufacturing states.
- Keep error, recovery, permission, and administrative controls latent until their state is active. Every error or degraded state needs a graph-supported recovery or exit.
- Define persisted interruption and re-entry, accessible transition announcements, focus behavior, AI-inference correction, and multi-instance behavior where applicable.
- If a secondary intent naturally arises from the object the user is currently touching, reading, writing, selecting, or editing, consider an in-flow contextual action before sending the user to a separate post-task screen.
- Copy must be exact where it affects UI generation: primary actions, empty states, errors, confirmations, destructive actions, offline messages, labels, and hints.
- Prefer fewer visible decisions. If a screen presents more than four simultaneous choices at one decision point, group them, sequence them, or mark it as a cognitive-load gap.
- Harden for production-shaped reality: long names, text expansion, offline/degraded states, duplicate taps, slow loading, partial data, unavailable permissions, touch targets, focus visibility, and responsive safe areas.

## Artifact Detail Boundaries

| Level | Right detail | Avoid |
|---|---|---|
| Journeys | Real-world context, mood shift, stakes, before/after app use, and which stages form the primary path | Button sequences, exact UI mechanics, story weights |
| Stories | One prototype-sized task slice: one actor, one trigger, one primary user-visible outcome, usually one screen or one adjacent screen transition, acceptance criteria, edge cases, story weight and frequency | Epic-sized chains, multi-intent titles with "and/then/through", full flow steps, rewriting the whole journey, deciding path type |
| App outline | Rough surfaces, navigation hypothesis, what should not become screens | Final screen inventory, components |
| Flows | Exact product sequence, branches, errors, exit states | Re-explaining actor motivation |
| States | Object lifecycle, allowed/blocked/hidden actions | Copywriting, layout, visual design |
| State charts | Whole-app navigation and one page's behavior at a time, with exact triggers, exits, transition kinds, and the story that owns each transition | Invented paths, component microstates, layout, story weights, or duplicating canonical prose |
| State-to-view projections | Derived buckets, consequence and reversibility, state grouping, active versus latent controls, density decisions, re-entry and accessibility contracts | New behavior, styling, component selection, re-deciding centrality or frequency, or one-screen-per-state mapping |

## In-Flow Intent Rule

Some important product actions emerge inside another task, not after it. If a user sees, selects, edits, writes, hears, drags, reviews, or otherwise focuses on an object and may want to act on that object, test whether the action belongs in-flow.

Prefer an in-flow contextual action when:
- the user already has the target object in focus
- delaying the action would make the user remember or re-find the object
- the secondary action is lightweight, optional, and reversible
- the user should return to the same flow, cursor position, scroll position, or selected object afterward

Prefer a separate screen or post-flow step when:
- the secondary action needs extended decision-making, review, permissions, or structured data
- the action changes the primary task's outcome
- the action is rare, destructive, or should not be available during focused work

For writing, reading, review, media, maps, lists, and editing surfaces, always scan for contextual capture, annotate, save, bookmark, tag, quote, clip, attach, or reuse actions that may be better handled inline.

## Story Sizing Rules

Stories must be small enough to become one primary flow and one focused screen-generation concern. A good story has one human or non-human actor, one trigger, one primary user-visible outcome, and usually one primary screen or one adjacent screen transition. Split a candidate when the title or task slice contains "and", "then", "through", or a chain such as "browse and start", "connect and index", "authorize and choose folder", or "discover and add".

Use this split test before writing stories:
- If the task requires more than one primary decision, split it.
- If the task naturally crosses more than two screens, split it unless the second screen is only confirmation or feedback.
- If acceptance criteria mix distinct intents — discovering, browsing, selecting, configuring, confirming, executing, reviewing results — split those into separate stories.
- If a setup task chains choosing, validating/authorizing, configuring, processing, and reviewing results, each step with its own failure modes is usually its own story.
- Keep acquisition/setup separate from ongoing use: "connect the thing", "review what was found", and "use one of the found things" are separate stories unless the product genuinely collapses them into one step.

Journeys may remain broad end-to-end arcs. Stories should be the smaller task slices extracted from journey stages; do not collapse all stages of a journey into one story.

## Reduce, Then Split

A design is not done when everything has been added; it is done when nothing more can be removed. Every `proto.*` command generates artifacts from existing artifacts, which biases the whole chain toward addition. This section is the counterweight. It applies whenever `proto.flows` would extend a flow, `proto.map`/`proto.screens` would add or merge a screen, `proto.change` would add anything, or `proto.reduce` is run.

### The subtraction gauntlet

Before any requirement earns a place on a screen — and before any overloaded screen earns a split — run it through these five questions, in order. Only a requirement that survives all five may be added or relocated.

1. **Cut** — What breaks if this doesn't exist? If the answer is speculative ("someone might want it"), it is cut, not kept. Record it in the Cut ledger with the reason.
2. **Defer** — Is the need real but not needed to prove this prototype's core value? Mark it explicitly out of scope for this pass. Deferred is a decision, not a euphemism for "added quietly later".
3. **Absorb** — Does an existing screen, flow, pattern, or state already cover this need? If yes, reference the existing artifact; do not create a parallel surface.
4. **Default away** — Can the system decide instead of asking the user? A decision that becomes a default removes the control, the screen space, the state, and the error path it was dragging behind it. Prefer a good default with an escape hatch over a mandatory choice.
5. **Demote** — Must this be visible in the primary flow, or can it live in an overflow menu, settings, or a secondary surface? Keep it, but subtract it from what the user must see and weigh by default.

Only after a requirement survives all five does **split** become legitimate: relocate it to a new screen, variant flow, or sibling story. Split is the last resort a requirement earns, not the first response to a crowded screen.

### Split triggers (after the gauntlet)

**Split a flow when:** it implements more than one story's primary outcome; its branches serve more than one primary actor intent; or a condition exists only to support a second job with its own trigger and completion criteria. Move the second concern to a named variant flow (`[actor]-[scenario]-[variant].md`) or a new sibling story and flow.

**Split a screen when:** merging candidates would require more than one `Primary job`; two stories with `story_weight: primary` land on the same screen; a view slice derives more than one `hero` bucket; the `Decisions on this screen` table would exceed three medium/high-stakes decisions; or critical variants describe functionally different tasks rather than different conditions of the same task. Keep failed merges as separate screens and record the decision in inventory Notes.

The first two triggers are derivable rather than judged: if the ontology says two primary stories share a screen, the split is already decided and does not need re-arguing.

If `proto.screens` is drafting a screen and the Decisions or Actions tables grow past these ceilings, stop drafting, run the gauntlet on the excess, and only propose a split for what survives. Do not silently finish an overloaded spec.

### The Cut ledger

Cuts and deferrals must be recorded or they will be re-proposed by later commands. Maintain `docs/ux-ui/cut-ledger.md`: one table with columns Item, Decision (cut / deferred / absorbed into / defaulted / demoted to), Reason, Date, and Revisit trigger. Every command that adds screens, flows, or actions must check the ledger first and must not reintroduce a cut item without flagging it to the user.

## Output Structure

`prepare-brief.md` is the canonical prototype build brief. `build-brief.md` may be read as an optional legacy or alternate input when present, but it is not the normal output of this skill.

```
./docs/ux-ui/
  index.md                     traceability spine — one row per story, journey through to UI-agent; regenerate rather than hand-edit
  brief.md
  value-proposition.md
  concepts.md                  optional, from proto.explore — divergent directions
  design.md
  app-outline.md
  actions.md
  prepare-brief.md
  cut-ledger.md                what was cut, deferred, absorbed, defaulted, demoted — and why
  flow-continuity-review.md
  reduction-review.md
  readiness-review.md
  patterns.md                  optional, after first screens or generation feedback

  /ui-agent/                   compiled UI generation handoff
    README.md
    [screen-id]-[screen-name].md

  /actors/
    [actor-name].md
    permissions.md

  /journeys/
    overview.md
    journey-map.xlsx             Review-friendly companion workbook generated from journeys
    [actor]-[scenario].md

  /stories/
    overview.md
    [actor]-[story].md

  /flows/
    [actor]-[scenario].md

  /screens/
    inventory.md
    sitemap.md
    contracts.md
    page-state-design-links.csv
    [screen-name].md

  /statecharts/               compiled behavioral map; regenerate rather than hand-edit
    index.md
    application.md            high-level navigation state chart
    /pages/
      [screen-id]-[screen-name].md

  /screen-projections/        compiled state-to-view hierarchy; regenerate rather than hand-edit
    index.md
    [screen-id]-[screen-name].md

  /data/
    requirements.md
    states.md

  /verification/              optional, from proto.verify — TLA+ model of the page charts
    [Model].tla
    MC_[Variant].tla
    verify.json
    verification.md

  /wireframe/                 optional, from proto.wireframe — greyscale clickable prototype
    wireframe.spec.json
    index.html
```

## Actor Naming

Actors are any participant that can initiate actions, receive information, make decisions, or materially affect a flow. Human actors use human-centred names and context. Non-human actors, such as systems, services, agents, scheduled jobs, external providers, devices, or automation, use operational names and a separate template.

Human actors use alliterative names: a first name and role descriptor sharing the same starting letter, such as `Andy the App User`, `Rachel the Receptionist`, or `Sam the Supervisor`. The file name is the slugified actor name.

Non-human actors use clear operational names, such as `Sync Worker`, `Provider API`, `Recommendation Agent`, `Payment Gateway`, or `Device Sensor`. Do not anthropomorphise non-human actors unless the product explicitly presents them as an assistant or agent in the UI.

## Commands

| Command | Output | Load details from |
|---|---|---|
| `proto.help` | stdout | this file |
| `proto.status` | stdout, plus `docs/ux-ui/index.md` | this file |
| `proto.brief` | `docs/ux-ui/brief.md` | `references/templates/foundation.md` |
| `proto.value` | `docs/ux-ui/value-proposition.md` | `references/templates/foundation.md` |
| `proto.design` | `docs/ux-ui/design.md` | `references/templates/foundation.md` |
| `proto.actors` | `docs/ux-ui/actors/*.md`, `permissions.md` | `references/templates/actors.md` |
| `proto.journeys` | `docs/ux-ui/journeys/*.md`, `journey-map.xlsx` | `references/templates/journeys-flows-states.md` |
| `proto.stories` | `docs/ux-ui/stories/*.md` | `references/templates/journeys-flows-states.md` |
| `proto.explore` | `docs/ux-ui/concepts.md` | `references/templates/journeys-flows-states.md` |
| `proto.outline` | `docs/ux-ui/app-outline.md` | `references/templates/journeys-flows-states.md` |
| `proto.flows` | `docs/ux-ui/flows/*.md` | `references/templates/journeys-flows-states.md` |
| `proto.states` | `docs/ux-ui/data/states.md` | `references/templates/journeys-flows-states.md` |
| `proto.map` | `docs/ux-ui/screens/inventory.md`, `sitemap.md` | `references/templates/screens-ui.md` |
| `proto.screens` | `docs/ux-ui/screens/*.md`, `page-state-design-links.csv` | `references/templates/screens-ui.md` |
| `proto.statecharts` | `docs/ux-ui/statecharts/index.md`, `application.md`, `pages/*.md` | `references/templates/screens-ui.md` |
| `proto.project` | `docs/ux-ui/screen-projections/index.md`, one projection per in-scope screen | `references/state-first-ui.md`, `references/templates/screens-ui.md` |
| `proto.verify` | `docs/ux-ui/verification/` (TLA+ model, `verify.json`, `verification.md`) | `references/templates/screens-ui.md`; runs with `scripts/run_tlc.py` |
| `proto.wireframe` | `docs/ux-ui/wireframe/wireframe.spec.json`, built `wireframe/index.html` | `references/templates/screens-ui.md`; builds with `scripts/build_wireframe.py` |
| `proto.prepare` | `docs/ux-ui/prepare-brief.md` | `references/templates/screens-ui.md` |
| `proto.ui` | `docs/ux-ui/ui-agent/*` | `references/templates/screens-ui.md` |
| `proto.continuity` | `docs/ux-ui/flow-continuity-review.md` | `references/templates/screens-ui.md` |
| `proto.reduce` | `docs/ux-ui/reduction-review.md`, updates `cut-ledger.md` | this file's Reduce, Then Split section, plus `references/templates/screens-ui.md` |
| `proto.generate` | stdout only | `references/templates/screens-ui.md` |
| `proto.change` | updates affected files | `references/workflows/change-patterns.md` |
| `proto.patterns` | `docs/ux-ui/patterns.md` | `references/workflows/change-patterns.md` |
| `proto.contracts` | `docs/ux-ui/screens/contracts.md` | `references/templates/engineering-handoff.md` |
| `proto.data` | `docs/ux-ui/data/requirements.md` | `references/templates/engineering-handoff.md` |
| `proto.actions` | `docs/ux-ui/actions.md` | `references/templates/engineering-handoff.md` |
| `proto.review` | `docs/ux-ui/readiness-review.md` | `references/templates/engineering-handoff.md` |
| `proto.sprint` | grouped prototype files | `references/workflows/shortcuts.md` |
| `proto.oneshot` | full prototype artifact chain | `references/workflows/shortcuts.md` |

When loading a reference file, use the heading for the invoked command, for example `### proto.screens`. Do not load unrelated reference files unless the command's reference explicitly requires it.

## Recommended Flows

Prototype path (explore mode by default):
`proto.brief -> proto.actors -> proto.journeys -> proto.stories -> [proto.explore] -> proto.outline -> proto.flows -> proto.states -> proto.design -> proto.map -> proto.statecharts -> [proto.verify] -> proto.project -> proto.screens -> [proto.wireframe] -> proto.reduce -> proto.prepare -> proto.ui -> proto.continuity`

`proto.explore` is optional but recommended whenever the product shape is not already fixed — it is the only divergence step in the chain; everything after it converges.

Engineering handoff after prototype validation (commit mode):
`proto.contracts -> proto.data -> proto.actions -> proto.review`

Optional additions:
- `proto.value` can be added after `brief` for stakeholder alignment.
- `proto.patterns` should be added after first screens or UI generation feedback, not speculatively.
- `proto.generate` can be used after `screens` for a single screen prompt.
- `proto.statecharts` should be rerun after `proto.map`, `proto.screens`, or any `proto.change` that alters navigation, screen states, actions, or transitions.
- `proto.project` must run after `proto.statecharts` and before `proto.screens`; rerun it whenever journeys, charts, actor context, interruption assumptions, or transition priorities change.
- If `proto.screens` discovers missing behavior, repair the canonical flow, state model, inventory, or sitemap and rerun `proto.statecharts` plus `proto.project` instead of silently adding the behavior in a screen spec.
- `proto.continuity` can be rerun after `proto.ui`, after a UI generation pass, or after `proto.change` to catch broken transitions before broader readiness review.
- `proto.verify` checks the page charts exhaustively with the TLC model checker. Each promise in the flows, states and stories becomes a property, and TLC either proves it for every path of a small configuration or prints the shortest path that breaks it. Run it after `proto.statecharts`, before projections and screens are built on top, and rerun it after any change to the charts. It needs Java and `tla2tools.jar`.
- `proto.wireframe` is the cheapest way to click through the behaviour before any visual design: a greyscale prototype that runs the page charts, with hierarchy taken only from projection buckets. Its build fails if the wireframe invents or misses chart behaviour. Rerun it after any change to charts or projections.
- `proto.reduce` can be rerun any time the artifact set feels bloated or a screen is trying to do too much; it runs the subtraction gauntlet first and proposes splits only for what survives.

## Standard Step Pattern

For standard artifact commands:

1. Ask the command's input question and wait unless inline input was provided.
2. Validate relevant existing files and note missing inputs.
3. Draft or update the artifact using the command template.
4. Add an assumptions section when inference was required.
5. Ask concise questions about meaningful gaps.
6. Write the output, then stop with: `Step complete. Review the output, then reply with corrections or the next proto.* command.`

## Help Command

For `proto.help`, print the command table, recommended flows, behavior matrix, and output root from this file. No file reading is required.

## Status Command

For `proto.status`, scan `./docs/ux-ui/` immediately, write the traceability spine, and report grouped progress.

### The traceability spine

Write `docs/ux-ui/index.md` — one row per story, tracing it from journey through to UI-agent contract. This is the file a human or an agent reads to answer "where does this idea live now" without opening five per-layer overviews.

```markdown
# Artifact Index

> File: docs/ux-ui/index.md
> Generated by proto.status. Regenerate rather than hand-edit.

| Story | Weight | Freq | Journey | Path | Flow | Screen | Chart | Projection | UI-agent |
|---|---|---|---|---|---|---|---|---|---|
| US01 Quick boil | primary | high | JN01 | Primary | FL01 | PG01 | ST-PG01 | PJ-PG01 | ✓ |
| US04 High altitude | tertiary | low | JN01 | Edge | FL04 | PG01 | ST-PG01 | PJ-PG01 | ✓ |

## Chain gaps

| Artifact | Missing | Next command |
|---|---|---|
| US07 | flow, screen | proto.flows |

## Unresolved fields

| Artifact | Field | Owner | Effect if unresolved |
|---|---|---|---|
| US07 | frequency | story | Projection cannot derive a bucket |
```

Populate `Weight`, `Freq` and `Path` from the story frontmatter. Leave a cell blank and add a Chain gaps row when the artifact does not exist yet. Add an Unresolved fields row for any owned field that is missing or still `unknown` outside explore mode.

If artifacts exist but carry no IDs or frontmatter, report this once as a migration rather than as per-file failures, and point at `proto.change` (see `references/workflows/change-patterns.md`).

### Grouped progress

- Foundation: `brief.md`, `value-proposition.md`, `design.md`
- Actors: files under `actors/`, plus `permissions.md`
- Journeys: `journeys/overview.md`, `journeys/journey-map.xlsx`, plus journey files
- Stories: `stories/overview.md`, plus story files
- App outline: `app-outline.md`
- Flows: flow files
- States: `data/states.md`
- Screens: `screens/inventory.md`, `screens/sitemap.md`, screen files, `page-state-design-links.csv`
- State charts: `statecharts/index.md`, `statecharts/application.md`, and one `statecharts/pages/*.md` file per in-scope screen
- Screen projections: `screen-projections/index.md` and one projection file per in-scope screen
- Prototype handoff: `prepare-brief.md`, `ui-agent/README.md`, UI-agent screen files
- Quality reviews: `flow-continuity-review.md`, `readiness-review.md`, `reduction-review.md`, `cut-ledger.md`
- Engineering handoff: `screens/contracts.md`, `data/requirements.md`, `actions.md`
- Optional: `patterns.md`

Show done/missing status, a done count, the number of chain gaps and unresolved fields, and the next recommended command. If `./docs/ux-ui/` does not exist, print: `No docs/ux-ui folder found. Run proto.brief to start.`

## Design and Pattern Ownership

`index.md` owns nothing. It is a generated view over every other artifact's frontmatter and exists so the chain can be read in one pass. Never resolve a conflict in its favour.

`design.md` owns upfront cross-screen UI decisions: platform, visual language, action hierarchy, navigation, state treatment, copy rules, accessibility, and global constraints.

`statecharts/` owns the compiled map of behavioral possibility. `screen-projections/` owns the derived translation into core intent, priority, state grouping, active versus latent controls, density, partitioning, re-entry, inference supervision, accessibility, and concurrency. Screen specs consume both and may not silently redefine them.

`patterns.md` owns reusable decisions learned after screens or generation feedback. It captures recurring interaction patterns and anti-patterns. It is not a component catalogue and should not duplicate the base design system.

## AGENTS.md Snippet

```md
# Agents

Use the skill at ~/.codex/skills/flow-first-prototyping/SKILL.md

All proto.* commands are available. Read from and write to ./docs/ux-ui/
```
