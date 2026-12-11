# State Charts, Screen Projection, Screen, Prepare, and UI-Agent Commands

Detailed templates and behavior for screen inventory, screen specs, prototype briefs, and UI-agent handoff files.

Load `../state-first-ui.md` for every command in this file that translates flows or state charts into screens or generated UI.

---

### proto.map

**Output:** `./docs/ux-ui/screens/inventory.md` and `./docs/ux-ui/screens/sitemap.md`
**Reads:** `docs/ux-ui/app-outline.md`, `docs/ux-ui/journeys/`, `docs/ux-ui/stories/`, `docs/ux-ui/flows/`, `docs/ux-ui/actors/`

Collect all screens from the app outline, each flow's exit states and steps, each story's acceptance criteria where they imply a screen, and each journey's screens-implied table. Check `docs/ux-ui/cut-ledger.md` first and do not reintroduce cut items without flagging them. Before adding a candidate to the inventory, run it through the subtraction gauntlet from `SKILL.md` — a candidate that can be absorbed into an existing screen, defaulted away, or demoted to a secondary surface should not become a screen. Before merging two surviving candidates into the same screen, apply the split triggers: if merging would combine more than one `Primary job`, push a screen past three medium/high-stakes decisions, or combine functionally different critical variants, keep them as separate screens — distinguish their names and note the decision in the inventory Notes column.

Use `app-outline.md` as the sanity-check baseline, not as a binding inventory. If the final inventory adds, removes, merges, or splits candidates from the outline, call that out in Notes so the user can review the structural change.

**Screen types:** List / Detail / Form / Dashboard / Empty / Error / Confirmation / Settings / Auth

**Priority:** Must-have / Should-have / Nice-to-have

**Canonical screen naming:**
- Name pages as stable app surfaces or Figma frame names, not as purpose/action hybrids.
- Do not combine a page with its primary action using slash names. For example, use `Home`, not `Home / Resume`; make resume a state such as `Resume available`.
- Avoid state, task, or mode words in top-level page names when a simpler noun names the surface. Examples: `Library`, not `Library Browsing`; `Sources`, not `Sources Overview`; `SMB Setup`, not `SMB Source Setup`; `Sync Progress`, not `Source Sync Progress`; `Remove Source`, not `Remove Source Confirmation`.
- Keep nouns that genuinely identify a task-specific surface. Examples: `Provider Authorization`, `Folder Picker`, `Book Detail`, `Now Playing`, `Playback Recovery`, `Source Repair`.
- Put variants such as empty, loading, blocked, warning, resume-ready, confirmation, and restricted views in the screen state's name rather than the page name.

Ask the user to confirm prototype scope before finalising.

After producing `inventory.md`, also produce `sitemap.md` showing the navigation structure — how screens connect to each other. The sitemap shows canonical screens only, not state variants. Each screen appears once regardless of how many states it has.

**Template:**
```markdown
# Screen Inventory

> File: docs/ux-ui/screens/inventory.md

Total: [N] | In scope: [N] | Out of scope: [N]

## Screen list

| ID | Name | Type | Priority | Scope | File | Story | Flow | Actor | State |
|---|---|---|---|---|---|---|---|---|---|
| PG01 | | | Must-have | In | — | | | | |

> The File column starts empty. proto.screens fills it in as each screen file is written.
> Route column comes from proto.screens too — leave blank initially.

---

## [Screen name] — PG01

**Type:** | **Priority:** | **Scope:** In / Out
**Story:** [Story file] | **Flow:** [Flow file] | **Journey stage:** | **Actor:** [Actor name] | **State shown:**

**Purpose:** [One sentence]
**Entry points:**
**Exit points:**
**Notes:**
```

**Template (sitemap.md):**
```markdown
# Sitemap

> File: docs/ux-ui/screens/sitemap.md
> Canonical screens only. State variants are not separate nodes.

## Entry points

- [Screen name] — [how users arrive: app launch, direct URL, invitation link, etc.]

## Screen connections

Use a table so each transition has a clear trigger, destination, resulting state, and return behaviour. Do not list vague connections such as "continues" without naming the trigger.

| From | Trigger | To | Resulting state | Return / back behaviour | Notes |
|---|---|---|---|---|---|
| [screen-name] | [action, row tap, system event, deep link] | [screen-name] | [state shown on destination] | [where back/cancel returns] | |

## Flow continuity notes

- [Known loops, resume paths, interrupted flows, modal/sheet exits, or transitions that need special care]

## Orphaned screens

[Screens with no inbound path — may need an entry point or are deep-link only.]

- [Screen name]: [note]
```

---

---

### proto.screens

**Output:** one file per screen at `./docs/ux-ui/screens/[screen-name].md`, plus `./docs/ux-ui/screens/page-state-design-links.csv`
**File naming:** slugify the screen name from the inventory. Examples: `map-workspace.md`, `mob-movement.md`, `login.md`, `dashboard.md`
**Reads:** `docs/ux-ui/design.md`, `docs/ux-ui/screens/inventory.md`, `docs/ux-ui/screens/sitemap.md`, `docs/ux-ui/data/states.md`, `docs/ux-ui/journeys/`, `docs/ux-ui/stories/`, `docs/ux-ui/flows/`, `docs/ux-ui/statecharts/application.md`, `docs/ux-ui/statecharts/pages/`, `docs/ux-ui/screen-projections/index.md`, `docs/ux-ui/screen-projections/`
**Also reads if present:** `docs/ux-ui/screens/contracts.md`, `docs/ux-ui/data/requirements.md`, `docs/ux-ui/actions.md`

Generate one file per in-scope screen from the inventory. Do not produce a combined file. After writing all screen files, update `docs/ux-ui/screens/inventory.md` to fill in the File column for each screen.

**State-first gate:** Stop with a gap report if the application chart, any in-scope page chart, or any matching screen projection is missing. Do not infer a screen directly from a journey or create behavior that is absent from the chart. If screen synthesis exposes a missing state or transition, repair its canonical flow, domain state, inventory, or sitemap; rerun `proto.statecharts` and `proto.project`; then resume.

**Screen synthesis pipeline:**

1. Read the page chart as the complete behavioral possibility for the screen.
2. Read the matching projection as the required hierarchy: buckets, state grouping, active versus latent controls, density decision, interruption/re-entry, accessibility, and inference treatment.
3. Copy each action's bucket and surface from the projection. Do not recompute them, and do not promote one.
4. Confirm one core intent and at most one hero action for every projected view slice.
5. Apply the projection's wizard, progressive-disclosure, contextual overlay, mode-switch, dedicated-screen, or overflow decision.
6. Write the screen spec without flattening all states or controls into the default view, and without restating the projection's tables.
7. Check every screen State and Action against the chart and projection before writing the CSV.

**The screen spec makes no strategic decisions.** By this point what to show, what to demote, what to hide, and what to split have all been decided upstream and are readable from the projection. A screen spec that finds itself arguing about density is a signal that the projection has an unresolved gap — go back and repair it rather than settling it here.

After all screen files are written, generate `docs/ux-ui/screens/page-state-design-links.csv`. This CSV is a lightweight Figma linking tracker for designers. It lists each canonical page row and every stable page-chart state so behavioral coverage remains traceable. States grouped into one projected view may point to the same eventual Figma frame or variant; a CSV row does not require a separate artboard.

**CSV naming rules:**
- Use the canonical screen names from `docs/ux-ui/screens/inventory.md`; do not reintroduce purpose/action hybrid names.
- Top-level page rows use the screen ID only: `PG01`, `PG02`, etc.
- Sub-state rows use the stable state IDs assigned by the page chart: `PG01.A`, `PG01.B`, `PG01.C`.
- For every in-scope screen, include one sub-state row for every stable page-chart state alias. When several states share a projected view, keep their rows for traceability and allow them to share a Figma link; do not manufacture separate frames. Do not add rows for focus/pressed component microstates or exit-boundary aliases.
- The `Page / State Name` column merges the page and state name in this format: `[Page name] - [State name]`.
- Page rows use `[Page name] - Page overview`.
- State names should be human-readable labels, not raw code slugs. Example: `resume-available` becomes `Resume available`.
- Keep the `Figma Link` cells blank for the user to fill.
- Include out-of-scope screens as page rows only, with `Item Type` = `Page` and `State Type` = `Out of scope`.

**State Type classification:**
Use concise labels that help designers filter the CSV. Prefer these labels when applicable: `Default`, `Ready`, `Dashboard`, `List`, `Detail`, `Form`, `Settings`, `Auth`, `Confirmation`, `Empty`, `Loading`, `Error`, `Warning`, `Success`, `Dialog`, `Warning dialog`, `Loading dialog`, `Error dialog`, `Permission`, `Auth pending`, `Auth required`, `Auth error`, `Auth success`, `Progress`, `Progress queued`, `Progress partial`, `Playback`, `Playback paused`, `Repair`, `Completed`, `Out of scope`.

**CSV template:**
```csv
Design ID,Page / State Name,Item Type,State Type,Figma Link
PG01,Home - Page overview,Page,Dashboard,
PG01.A,Home - Resume available,Sub-state,Ready,
PG01.B,Home - No sources,Sub-state,Empty,
PG01.C,Home - Source unavailable,Sub-state,Error,
```

Each screen spec describes what the screen must do and how it must behave — not which components to use or how to implement it. The implementing agent makes those choices. Specifications that name specific libraries or prescribe exact implementations reduce the agent's ability to make good decisions.

**Fidelity routing:** In explore mode (the default — see Fidelity Modes in `SKILL.md`), use the Lean template below. In commit mode, use the Full template. A lean spec can be upgraded to full later; never demand full-template completeness during exploration.

**Lean template (explore mode):**
```markdown
---
id: PG01
type: screen
mode: explore
chart: ST-PG01
projection: PJ-PG01
stories: [US01]
---

# [Screen name]

> File: docs/ux-ui/screens/[screen-name].md
> Screen ID: PG01 | Mode: explore | Route: `/[path]` | Access: [ROLE]

### Design intent

- Primary job: [The one task the user completes here]
- Primary actor: [Who]
- Content priority: Primary: [what must dominate]. Secondary: [what supports]. Everything else is demoted or absent.
- Critical variants: [Only the states that change what the screen fundamentally shows — typically ready, empty, error]
- Anti-goals: [What this screen must not become]
- Entry points / exit paths: [One line each]

### State-to-view projection

> Source: `PJ-PG01` — docs/ux-ui/screen-projections/[screen-id]-[screen-name].md
> Read it alongside this spec. Do not restate its tables here.

- Core intent: [Exactly one — must match the projection]
- Default view slice: [Projection slice name and state aliases]
- Partitioning: [The projection's decision, named not re-argued]

### Action hierarchy

Buckets are copied from the projection, never re-decided. If a bucket looks wrong, repair the owning story's weight or path type and rerun `proto.project`.

| View slice | Hero (1 max) | Secondary (3 max) | Demoted | Latent | Density exception |
|---|---|---|---|---|---|
| | | | | | None |

### States

| State | Description | Transitions |
|---|---|---|
| `ready` | | |
| `empty` | | |
| `error` | | |

State rows must use the stable aliases and groupings from the page chart and screen projection. A chart state may share a view slice with another state; do not turn every state into a route or permanently visible panel.

### Actions

| Action | Description | Precondition | Bucket | Surface | Visible when |
|---|---|---|---|---|---|
| [Action] | | Always | hero | Main canvas | Always |
| [Action] | | [Condition] | demoted | Bottom sheet | User opens [disclosure] |
| [Action] | | [Condition] | latent | Inline banner | State `PG01_C` active |

### Layout regions

| Region | Purpose | Required content |
|---|---|---|

### Content

| Element | Copy |
|---|---|
| Page title | |
| Primary action label | |
| Empty state heading | |
| Error heading | |

### Screen generation prompt

[One dense paragraph: actor, job, what must be visible, how it behaves, critical variants. No component names.]

### Deferred to commit mode

Decisions table, in-flow contextual actions, transition contract, interaction states, data table, robustness table, visual indicators, full copy table, acceptance criteria, heuristic check.
```

**Full template (commit mode):**

Each screen ends with a **screen generation prompt** — one dense paragraph that gives the implementing agent everything it needs: who uses the screen, what they are trying to do, what must be visible, how it must behave, and what constraints apply. The prompt describes intent and behaviour, not implementation choices.

**Literal copy boundary:** Directional fields are not on-screen copy. Do not render text from Design intent, User state of mind, Usage context, Content priority, Anti-goals, Screen robustness, Layout regions, Acceptance criteria, or Heuristic check as visible UI text. Quotation marks inside directional fields do not make text literal copy. Only text listed under `### Content`, `### Copy requirements`, explicit labels/messages in `### Actions` or `### Interaction states`, and copy labelled as title/body/button/label/message inside a critical variant should be treated as visible copy. If a sentence from a directional field should appear in the UI, duplicate it under `### Content` and name the element it belongs to.

If the user has specified a target tool inline with the command, note it in the prompt header. Otherwise ask: "Which tool are you generating for — v0, Lovable, Bolt, Claude Design, Google Stitch, or other?"

```markdown
---
id: PG01
type: screen
mode: commit
chart: ST-PG01
projection: PJ-PG01
stories: [US01, US04]
---

# [Screen name]

> File: docs/ux-ui/screens/[screen-name].md
> Screen ID: PG01

| Attribute | Value |
|---|---|
| Route | `/[path]` |
| Access | [ROLE, ROLE] |
| Mobile | Critical / Supported / Not required |
| Scope | In scope / Out of scope |

### Design intent

- Primary purpose: [What this screen exists to do — one sentence]
- Primary actors: [Which human or non-human actors use, affect, or are represented on this screen]
- Primary job: [The core task the user is trying to complete]
- Principle served: [Which design principle from docs/ux-ui/value-proposition.md this screen most directly expresses]
- Entry points: [How users arrive here]
- Success outcome: [What a completed interaction looks like]
- Content priority: Primary: [what must be immediately visible]. Secondary: [what supports but is not critical]
- Critical variants: [Named rendering modes this screen must support, e.g. offline mode, empty state, permission-restricted view]
- User state of mind: [Rushed, exploring, anxious, focused, distracted, etc. — only include if it affects design]
- Usage context: [Device posture, environment, connectivity, interruption level, lighting, accessibility constraints]
- Data range: [Zero / typical / maximum records and long-text examples this screen must tolerate]
- Anti-goals: [What this screen must not become or must avoid visually/structurally]
- Fidelity target: [Sketch / Lo-fi / Mid-fi / Hi-fi / Production-ready]
- Exit paths: [Where users go after completing or abandoning the task]

### State-to-view projection

> Source: `PJ-PG01` — docs/ux-ui/screen-projections/[screen-id]-[screen-name].md
> Read it alongside this spec. Do not restate its state-to-view, transition-priority, or density tables here — they have one owner, and a second copy will drift.

- Core intent: [Exactly one — must match the projection]
- Default view slice: [Projection slice name and state aliases]
- Partition treatment: [The projection's decision, named not re-argued]

| View slice | What this spec adds beyond the projection |
|---|---|
| [slice name] | [Screen-specific rendering, copy, or data detail the projection does not carry. Write "Nothing" when the projection is sufficient.] |

### Action priority and density

Buckets are copied from the projection. A screen spec may not promote a bucket; if one looks wrong, repair the owning story's weight or path type and rerun `proto.project`.

| View slice | Hero (1 max) | Secondary (3 max) | Demoted | Latent | Main action-control count | Partition decision / exception |
|---|---|---|---|---|---:|---|
| | | | | | | |

### Related flows

- [Flow file name]: [One-line description of the relationship]

### Related stories

- [Story file name]: [What user task slice this screen supports]

### Decisions on this screen

Document decisions with meaningful consequences — approve, submit, delete, assign, configure, move. Not navigation choices. Write "None" if there are no consequential decisions.

| ID | Decision | Stakes | Reversible |
|---|---|---|---|
| D1 | | High/Med/Low | Yes / No |

For each Medium or High stakes decision:

**[Decision name] — D1**
- What the user is deciding: [Plain language]
- Options: [Choices available and what each means]
- Information required: [What must be visible to decide confidently]
- Risk if wrong: [Consequence]
- Reversible: Yes / No — Recovery: [How to undo or correct]
- Recommended default: [Safe option if one exists]
- Conditions that change this: [State or permission that changes options]

### States

| State | Description | Transitions |
|---|---|---|
| `loading` | | |
| `ready` | | |
| `error` | | |

Use the page chart's stable aliases. Cover every charted behavioral state through an active, latent, or shared view variant, but do not create one top-level screen or frame per state automatically.

### Actions

`Bucket` and `Surface` come from the projection. `Kind` comes from the page chart. Cancel, reset, pause, and destroy must not share a control even when they share a destination.

| Action | Description | Precondition | Kind | Bucket | Surface | Visible when |
|---|---|---|---|---|---|---|
| [Action name] | | Always | advance | hero | Main canvas | Always |
| [Action name] | | [Condition] | cancel | secondary | Main canvas | While `PG01_B` active |
| [Action name] | | [Condition] | recover | latent | Inline banner | State `PG01_C` active |

### In-flow contextual actions

List optional secondary actions that arise while the user is focused on a specific object on this screen. These should preserve the user's place in the primary task unless there is a strong reason to navigate away. Write None if no contextual action belongs on this screen.

| Moment / object | User intent | Trigger / affordance | Result | Preserve / return behaviour | When not available |
|---|---|---|---|---|---|
| [selected text / focused item / media position / row / field] | [capture / annotate / save / tag / attach / reuse] | [selection menu / inline action / sheet / row action] | [what is created or changed] | [cursor, scroll, selection, draft, playback, or route restored] | [blocked condition] |

### Transition contract

List every transition into or out of this screen, including state changes that keep the user on the same screen. Each row must line up with a flow step or sitemap connection.

| From | Trigger | To | Resulting state | Back / exit behaviour | Blocked / error behaviour |
|---|---|---|---|---|---|
| [source screen/state] | [action/event] | [destination screen/state] | [what the destination shows] | [return path] | [what happens if unavailable] |

### Interaction states

Define states for every consequential button, row action, input, menu, drag action, or destructive control. Use N/A only when the interaction does not exist on the target platform.

| Element or action | Default | Focus | Pressed / active | Disabled | Loading | Success feedback | Error feedback / recovery |
|---|---|---|---|---|---|---|---|
| [Element/action] | | | | | | | |

### Interruption, re-entry, and boundary events

Copy applicable decisions from the screen projection. Mark `N/A` with a reason rather than inventing platform events.

| Event | Applicable | Persisted state | Re-entry rendering | Available recovery / exit |
|---|---|---|---|---|
| Background / foreground | Yes / No — reason | | | |
| Reload, crash, or restored session | Yes / No — reason | | | |
| Connection loss / recovery | Yes / No — reason | | | |
| Permission revoked | Yes / No — reason | | | |
| Stale, duplicate, or concurrent update | Yes / No — reason | | | |

### Accessible state transitions

| Transition | Announcement / non-visual status | Focus behavior |
|---|---|---|
| | | |

### Inference and supervision

If AI, heuristics, or natural-language interpretation affects this screen, state what is inferred, what evidence/confidence is shown, and how the user corrects it without discarding unrelated work. Otherwise write `N/A — no inferred state affects this screen`.

### Data required

| Data | Source | Offline | Notes |
|---|---|---|---|
| [Data] | Server | Cached | |
| [Data] | Device | Real-time | |
| [Data] | Local | Local | |
| [Data] | Input | N/A | |

**Offline key:** Cached = available offline / Local = device only / Real-time = requires connection / N/A = derived or user input

### Screen robustness

Document realistic edge cases that change rendering or interaction. Mark N/A only after deciding the concern truly does not apply.

| Concern | Requirement |
|---|---|
| Empty / zero data | |
| Typical data | |
| Maximum / dense data | |
| Long text / overflow | |
| Text expansion / localization | |
| Loading / slow response | |
| Offline / degraded connection | |
| Permission / restricted access | |
| Duplicate or concurrent action | |
| Responsive / safe area | |
| Keyboard / focus | |

### Visual indicators

| Indicator | Meaning |
|---|---|
| [Symbol or colour] | [What it communicates] |

### Critical variants

**[Variant name]**
[What triggers this variant, what changes, and what the user can do in this mode]

### Layout regions

Describe the functional regions of this screen without specifying components or implementation. What must be present and what purpose does each region serve.

| Region | Purpose | Required content |
|---|---|---|
| [Region name] | [What it does for the user] | [What it must show] |

### Content

Only this section and explicitly quoted labels/messages elsewhere define literal on-screen copy. Directional guidance from earlier sections must not be rendered as visible text unless repeated here. Do not populate this table by lifting phrases from Content priority, Design intent, Anti-goals, Layout regions, or Acceptance criteria. If exact visible copy is missing, write `None specified` or add a gap note instead of inventing body or hint copy.

| Element | Copy |
|---|---|
| Page title | |
| Primary action label | |
| Empty state heading | |
| Empty state body | |
| Empty state CTA | |
| Error heading | |
| Error body | |
| Offline message | |
| Success message | |
| Confirmation heading | |
| Destructive action label | |
| Field labels / hints | |

### Screen generation prompt

> Target tool: [v0 / Lovable / Bolt / Claude Design / Google Stitch / other]

[One dense paragraph. Describe the actor, one core intent, default view slice, dominant action, subordinate actions, state-triggered variants, latent error/recovery controls, chosen partitioning, and applicable re-entry behavior. Do not enumerate the raw statechart or expose inactive controls. Ground every requirement in the actor's context and constraints. No bullet points. No component or library names.]

### Acceptance criteria

Generate from the design intent, critical variants, and actor constraints above. Keep to 5–8 criteria. The actor-job criterion is always first. All criteria must be verifiable by looking at the generated screen — nothing that requires running code.

- [ ] [Actor name] can [primary job] without scrolling on a standard phone screen
- [ ] Primary action is the most visually prominent interactive element
- [ ] Default view contains one core intent and no more than one dominant action
- [ ] Secondary and edge transitions follow the projection's subordinate, guarded, progressive, or latent treatment
- [ ] [Each critical variant] renders as a visually distinct state
- [ ] Empty state is shown when [condition] and includes [CTA label]
- [ ] Error state is shown when [condition] and explains what went wrong
- [ ] Error and recovery controls are absent before their triggering state is active
- [ ] Long content and maximum realistic data still fit without overlap or clipped primary actions
- [ ] Focus, disabled, loading, success, and error feedback are visually defined for consequential actions
- [ ] [Offline indicator] is visible when connectivity is unavailable (if applicable)
- [ ] All content uses realistic mock data — no placeholder text

### Heuristic check

For each item mark ✓ (defined), ✗ (missing — flag as gap), or N/A (not applicable).

**1. Visibility of system status** — does every action and state transition have defined feedback?
- [ ] Every action has defined success feedback
- [ ] Every action has defined error feedback and recovery path
- [ ] All loading and saving states are described

**2. Match between system and real world** — does the content use the actor's domain vocabulary, not internal terms?
- [ ] Labels, actions, and copy use the actor's domain language
- [ ] No unexplained internal terminology

**3. User control and freedom** — can the user exit or undo anything consequential?
- [ ] Every destructive action has a cancel or confirmation path
- [ ] The user can return from every exit point listed

**4. Error prevention** — does the spec prevent errors, not just handle them?
- [ ] High-stakes actions have preconditions or confirmation before executing
- [ ] The spec does not rely solely on error states to handle foreseeable bad inputs

**5. Error recovery** — are error states specific enough to produce useful feedback?
- [ ] Every error state names the condition, the message, and the recovery path
- [ ] No error state is described only as "show error"

**6. Flexibility and efficiency** — given the actor's timing, session length, and constraints, is the path efficient?
- [ ] The primary path fits within the actor's typical session duration or operational timing
- [ ] No mandatory steps that don't serve the primary job

**7. Cognitive load** — can the actor make the main decision without excess memory or comparison work?
- [ ] The screen has one clear primary focus
- [ ] No decision point presents more than four ungrouped visible choices
- [ ] The main content has no more than five competing action controls, or records a justified exception
- [ ] Required context is visible on the same screen; the actor does not need to remember it from a previous screen
- [ ] The screen serves exactly one `Primary job`; if it serves more than one, run the subtraction gauntlet on the excess before considering a split

**8. Responsive and accessibility resilience** — can the screen survive real device and input conditions?
- [ ] Touch targets meet the platform minimum
- [ ] Focus states are visible where keyboard or remote navigation is possible
- [ ] The layout accounts for safe areas, text expansion, and narrow viewports
- [ ] Render-changing transitions define a non-visual announcement and deliberate focus behavior

**9. State-first integrity** — does the screen preserve behavioral coverage without flattening the graph?
- [ ] Every page-chart state is mapped to an active, latent, or shared view slice
- [ ] Interrupted persisted work has a re-entry view, or interruption is marked N/A with a reason
- [ ] No inactive error, permission, recovery, or administrative controls appear in the default view
- [ ] No screen, route, action, or transition was invented after the projection step

**10. Intent fidelity** — does the screen render the hierarchy it was given?
- [ ] Every action's bucket matches the projection; no bucket was promoted in this spec
- [ ] Exactly one `hero` action per view slice, and no more than three `secondary`
- [ ] No `latent` action appears in the default view
- [ ] Cancel, reset, pause, and destroy have distinct controls where they share a destination
- [ ] The projection's tables are referenced, not restated

**Heuristic gaps:**
[List failing items with what is missing. For item 7 failures, do not just note the gap — run the subtraction gauntlet from `SKILL.md` on the excess (cut, defer, absorb, default away, demote) and only propose a split for what survives, naming the destination screen ID or secondary flow. Write "None" if all pass.]
```

---

---

### proto.statecharts

**Output:**
- `./docs/ux-ui/statecharts/index.md`
- `./docs/ux-ui/statecharts/application.md`
- `./docs/ux-ui/statecharts/pages/[screen-id]-[screen-name].md` — one file per in-scope screen

**Reads:** `docs/ux-ui/data/states.md`, `docs/ux-ui/flows/`, `docs/ux-ui/journeys/`, `docs/ux-ui/stories/`, `docs/ux-ui/screens/inventory.md`, and `docs/ux-ui/screens/sitemap.md`
**Also reads when regenerating after screen work:** `docs/ux-ui/screens/page-state-design-links.csv` and in-scope `docs/ux-ui/screens/[screen-name].md`

This is a compiled visualization command and the mandatory pre-screen behavioral gate. Do not ask for input. Build the complete `statecharts/` package from flows, domain states, inventory, and sitemap before `proto.screens`. Do not treat generated chart files as a new canonical source or preserve hand edits when upstream transitions change. Existing screen specs may provide regression evidence on a later regeneration, but they may not be the only source for a state or transition.

The package has three connected levels:

1. Domain object lifecycles remain canonical in `data/states.md`; `proto.states` renders one Mermaid state chart per object.
2. `statecharts/application.md` maps high-level entry points and navigation between canonical screens.
3. `statecharts/pages/*.md` maps the interaction states, input failures, applicable interruption/re-entry branches, local recovery paths, and navigation exits for one page.

**Mermaid rules:**
- Use fenced `mermaid` blocks containing `stateDiagram-v2` only.
- Use stable screen IDs (`PG01`). Assign page state IDs sequentially from the inventory and flow evidence (`PG01_A`, `PG01_B`, and so on); `proto.screens` later preserves these IDs in `page-state-design-links.csv`.
- Label transition edges with the exact trigger or system event. Do not use vague labels such as `continue` or `next`.
- Show `[*]` for real entry and terminal boundaries. For navigation to another page, use a clearly named boundary state such as `Exit_PG03`, labelled `Exit → PG03 Document review`.
- Page charts include render-changing page states, local drawers/panels/gates, loading/error/recovery branches, and page exits. Do not chart focus, hover, pressed, or other component microstates already covered by Interaction states.
- Evaluate Idle, Active/In progress, Paused/Interrupted, Complete, and Error/Degraded for every consequential process. Include applicable states and record non-applicable families with reasons in Coverage notes.
- Evaluate input-modality failures, background/foreground, restored session, connection loss, permission loss, stale data, and concurrency only when supported by platform and task evidence. Do not manufacture operating-system branches.
- Give every error or degraded state an outgoing retry, fallback, dismiss/return, contact/support, or safe terminal transition supported by the source artifacts.
- Model persisted re-entry as a real entry transition and never silently reset interrupted work to Idle.
- The application chart includes each canonical in-scope screen once. Keep page-local states out of it. Show external token-scoped entry separately from the authenticated staff application. Show out-of-scope screens only as explicitly deferred states, never as part of the active happy path.
- A chart may not invent a screen, route, state, trigger, action, or transition absent from flows, domain states, inventory, sitemap, stories, or actor context. Record a source gap rather than guessing.
- Every page chart carries a Transitions table alongside its Mermaid block. Every table row corresponds to exactly one Mermaid edge and every edge has a row.
- Every user-initiated transition names the story ID that owns it. A transition with no owning story is a source gap: record it rather than inventing a story to justify it.
- Every transition carries a `Kind` from the closed set in `../state-first-ui.md`: `advance`, `pause`, `resume`, `reset`, `cancel`, `destroy`, `recover`, `system`. Where cancel, reset, and pause reach the same state, each gets its own row and its own labelled edge.
- Tag a transition `inferred` in Notes when its target state is produced by AI, heuristic, or natural-language interpretation. Tagged states become supervisory nodes in the projection.
- Chart the failure transition for every input modality present in the source flow: ambiguity for numeric entry, misrecognition for voice, silent mismatch for presets, out-of-range for scroll or slider. An input with no failure edge is a source gap.
- Use the canonical boundary event names from `../state-first-ui.md` on boundary edges so behavior stays comparable across pages.

**Backfill after writing page charts:** for each story whose `story_weight` is `primary`, set `primary_outcome_state` in its frontmatter to the target alias of its mapped advancing transition. This is the only field `proto.statecharts` writes upstream.

**Validation before writing:**
- Every in-scope inventory screen has exactly one page-chart file.
- Every Transitions row maps to one Mermaid edge, and every edge has a row.
- Every user-initiated transition resolves to an existing story ID.
- Every transition has a `Kind`; no two kinds share a single labelled edge.
- Every render-changing state and transition evidenced by the source flows appears in its page chart, or the index records a named gap.
- Every outgoing sitemap transition appears as an exit in the source page chart.
- Every application-chart edge exists in `sitemap.md`, and every in-scope sitemap screen appears in the application chart.
- Every page-chart transition is supported by a referenced flow, domain state, sitemap connection, story criterion, or explicit actor/platform constraint.
- Entry, back/cancel, retry/recovery, and terminal/exit behavior are explicit where applicable.
- Every error/degraded state has an exit; every persisted interrupted state has a re-entry path; every omitted state family or boundary event has an applicability reason.

**`index.md` template:**
```markdown
# State Chart Index

> File: docs/ux-ui/statecharts/index.md
> Generated by proto.statecharts from canonical flows, state models, inventory, and sitemap before screen synthesis. Regenerate; do not hand-edit.

## Layers

| Layer | Canonical source | Chart output | Purpose |
|---|---|---|---|
| Domain object | data/states.md | Embedded per object | Business lifecycle and allowed transitions |
| Application | screens/sitemap.md | statecharts/application.md | Entry points and screen navigation |
| Page | flows + data/states.md + screens/inventory.md + screens/sitemap.md | statecharts/pages/[screen-id]-[screen-name].md | Render-changing interactions, interruption, recovery, and exits |

## Page chart coverage

| Screen ID | Screen | Source flows | Chart | States covered | Applicability / gaps |
|---|---|---|---|---:|---|
| PG01 | | | | | None |

## Validation

- [ ] Every in-scope screen has one chart.
- [ ] Every application edge exists in the sitemap.
- [ ] Every page state and outgoing transition is covered.
- [ ] Every applicable interrupted/error state has re-entry, recovery, or safe exit.
- [ ] No chart-only states or transitions were invented.
```

**`application.md` template:**
````markdown
# Application Navigation State Chart

> File: docs/ux-ui/statecharts/application.md
> Source: docs/ux-ui/screens/sitemap.md
> Scope: canonical screens and entry boundaries only; page-local interactions live under statecharts/pages/.

```mermaid
stateDiagram-v2
    state "PG00 School access" as PG00
    state "PG01 Home" as PG01
    state "PG02 Detail" as PG02

    [*] --> PG00: staff app entry
    PG00 --> PG01: access accepted
    PG01 --> PG02: select item
    PG02 --> PG01: back
```
````

**Per-page template:**
````markdown
---
id: ST-PG01
type: statechart_page
screen: PG01
---

# [PGxx] [Screen name] — Interaction State Chart

> File: docs/ux-ui/statecharts/pages/[screen-id]-[screen-name].md
> Source behavior: [flow files], docs/ux-ui/data/states.md, and docs/ux-ui/screens/sitemap.md
> Related flows: [flow files]
> Generated by proto.statecharts; regenerate rather than hand-edit.

```mermaid
stateDiagram-v2
    state "Ready" as PG01_A
    state "Loading" as PG01_B
    state "Error" as PG01_C
    state "Exit → PG02 Detail" as Exit_PG02

    [*] --> PG01_A
    PG01_A --> PG01_B: primary action
    PG01_B --> Exit_PG02: succeeds
    PG01_B --> PG01_C: fails
    PG01_C --> PG01_B: retry
    PG01_C --> PG01_A: dismiss
    Exit_PG02 --> [*]
```

## Transitions

One row per Mermaid edge. `Mapped story` is the story that owns the transition; `— (system)` when it is not user-initiated. `Kind` comes from the closed set in `../state-first-ui.md`.

| From | Trigger | To | Kind | Mapped story | Source evidence | Notes |
|---|---|---|---|---|---|---|
| PG01_A | primary action | PG01_B | advance | US01 | FL01 step 3 | |
| PG01_B | succeeds | Exit_PG02 | advance | US01 | FL01 step 5 | |
| PG01_B | fails | PG01_C | system | — (system) | FL01 error path | |
| PG01_C | retry | PG01_B | recover | US01 | FL01 error path | |
| PG01_C | dismiss | PG01_A | recover | US01 | FL01 error path | |

## Coverage notes

- Entry states: [states]
- Local states: [states]
- State-family applicability: Idle [state/N/A reason — what is visible on arrival]; Active [state/N/A reason — how it updates while running]; Interrupted [state/N/A reason — what is preserved]; Complete [state/N/A reason — what ends it]; Error/Degraded [state/N/A reason — what leads out].
- Boundary-event applicability: [canonical event name — state and re-entry resolution rule, or N/A reason]
- Input-modality failures: [input — modality — charted failure edge, or N/A reason]
- Inferred states: [tagged states and what is being inferred, or None]
- Concurrency: [multi-instance ordering, identity, simultaneous completion, post-action focus, or single-instance]
- Exit destinations: [screens or terminal receipt]
- Recovery paths: [retry/back/cancel paths]
- Cancel / reset / pause: [which exist on this page and how they differ, or N/A reason]
- Gaps: None / [named source gap]
````

After generation, run `scripts/validate_statecharts.py ./docs/ux-ui` from the skill folder when the script is available. This is a deterministic structural check for files, stable IDs, declared aliases, sitemap exits, canonical application edges, chart-only cross-page edges, story frontmatter, transition kinds, and story ownership of every user-initiated transition. It does not replace semantic review of trigger meaning or local interaction completeness.

The validator reports `Intent ontology: active` once artifacts carry frontmatter, and `not migrated` with a warning for older projects — those still pass, so an existing prototype is never blocked by the new fields. Report the number of application screens, page charts, states, transitions, stories indexed, and structural gaps, then run `proto.continuity` for the semantic audit.

---

---

### proto.project

**Output:**
- `./docs/ux-ui/screen-projections/index.md`
- `./docs/ux-ui/screen-projections/[screen-id]-[screen-name].md` — one per in-scope screen

**Reads:** `docs/ux-ui/journeys/`, `docs/ux-ui/stories/`, `docs/ux-ui/flows/`, `docs/ux-ui/actors/`, `docs/ux-ui/design.md`, `docs/ux-ui/screens/inventory.md`, `docs/ux-ui/screens/sitemap.md`, `docs/ux-ui/statecharts/application.md`, `docs/ux-ui/statecharts/pages/`, and `references/state-first-ui.md`

This is the mandatory state-to-view translation step between `proto.statecharts` and `proto.screens`. Do not ask for input. Rebuild projections from the charts and journey evidence. A projection determines hierarchy and partitioning but may not invent behavior, visual styling, routes, or components.

For each page:

1. Identify one core intent from the actor journey and story.
2. Evaluate Idle, Active, Interrupted, Complete, and Error/Degraded applicability.
3. Evaluate boundary events and mark unsupported events `N/A` with a reason.
4. **Resolve** each user-visible transition's centrality and frequency by following the chain: chart transition → `Mapped story` → that story's `path_type` and `frequency`. These are lookups. Do not decide them here.
5. **Decide** consequence and reversibility, which are properties of the transition rather than the journey.
6. **Derive** each transition's bucket using §4.2 of `../state-first-ui.md`, first match wins. Then check the ceilings: at most one `hero` and at most three `secondary` per view slice.
7. Group compatible behavioral states into view slices; keep inactive error, permission, recovery, and administrative controls latent.
8. Apply the density rules and choose any required wizard, progressive disclosure, contextual overlay, mode switch, dedicated screen, or overflow treatment.
9. Define re-entry, accessible announcement/focus behavior, AI-inference supervision, and concurrency where applicable.

**Source gaps stop the projection.** A transition whose mapped story is missing, or whose story lacks `path_type`, `story_weight`, or `frequency`, cannot have a bucket derived. Record it under Gaps and repair the upstream artifact. Never assign a bucket by judgement — a judged bucket is indistinguishable from a derived one once written, and it silently becomes evidence.

**Ceiling breaches are handled by subtraction, not layout.** If a slice derives more than one `hero`, that is a split trigger. If it derives more than three `secondary`, run the subtraction gauntlet from `SKILL.md`; survivors drop to `demoted`. If `demoted` cannot absorb the overflow, split and name the destination screen.

**`index.md` template:**

```markdown
# Screen Projection Index

> File: docs/ux-ui/screen-projections/index.md
> Generated from page state charts and journey evidence. Regenerate; do not hand-edit.

| Screen ID | Screen | Page chart | Projection | Chart states mapped | Hero | Secondary | Ceiling | Density result | Gaps |
|---|---|---|---|---:|---:|---:|---|---|---|
| PG01 | | | | | 1 | 2 | Pass | Pass / Exception | None |

## Validation

- [ ] Every in-scope page chart has exactly one projection.
- [ ] Every page-chart state alias appears in one state-to-view row.
- [ ] Every user-visible transition resolves to an owning story, and through it to centrality and frequency.
- [ ] Every user-visible transition has a derived bucket and a UI treatment.
- [ ] Each view slice has at most one hero and at most three secondary, or a recorded exception.
- [ ] Every view slice has one core intent and at most one dominant action.
- [ ] Cancel, reset, pause, and destroy transitions have distinct treatments where they share a destination.
- [ ] Error, interruption, inference, accessibility, and concurrency rules are resolved or marked N/A with evidence.
```

**Per-screen template:**

```markdown
---
id: PJ-PG01
type: projection
screen: PG01
chart: ST-PG01
stories: [US01, US04]
---

# [PGxx] [Screen name] — State-to-View Projection

> File: docs/ux-ui/screen-projections/[screen-id]-[screen-name].md
> Source chart: docs/ux-ui/statecharts/pages/[screen-id]-[screen-name].md
> Generated by proto.project; regenerate rather than hand-edit.

## Core intent

- Actor and journey moment:
- Core intent — exactly one:
- Primary success transition:
- Owning primary story: [US01 — the one story with story_weight: primary on this screen]

## State-family applicability

| Family | Applicable | Chart state aliases | Evidence / N/A reason | Re-entry implication |
|---|---|---|---|---|
| Idle | Yes / No | | | |
| Active / in progress | Yes / No | | | |
| Paused / interrupted | Yes / No | | | |
| Complete / elapsed | Yes / No | | | |
| Error / degraded | Yes / No | | | |

## Boundary-event applicability

| Event | Applicable | Chart transition/state | Required treatment / N/A reason |
|---|---|---|---|
| Background / foreground | Yes / No | | |
| Reload, crash, or restored session | Yes / No | | |
| Connection loss / recovery | Yes / No | | |
| Permission revoked | Yes / No | | |
| Stale, duplicate, or concurrent update | Yes / No | | |

## Transition priority

`Story`, `Centrality` and `Frequency` are lookups — story from the chart's Transitions table, centrality from that story's `path_type`, frequency from its `frequency`. `Consequence`, `Reversibility` and `UI treatment` are decided here. `Bucket` is derived by §4.2 of `references/state-first-ui.md`, not chosen.

| From → trigger → to | Kind | Story | Centrality | Frequency | Consequence | Reversibility | Bucket | UI treatment | Visibility condition |
|---|---|---|---|---|---|---|---|---|---|
| | advance / pause / resume / reset / cancel / destroy / recover / system | US01 | Primary / Supporting / Edge | High / Med / Low | High / Med / Low | Easy / Costly / Irreversible | hero / secondary / demoted / latent / system | | |

## State-to-view projection

| Behavioral state aliases | View slice / variant | Entry condition | Hero action | Secondary actions | Demoted actions | Latent actions | Exit or recovery | Accessibility event / focus |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

## Density decision

- Bucket tally per slice: hero [n] / secondary [n] / demoted [n] / latent [n]
- Ceiling check: hero ≤ 1, secondary ≤ 3 — Pass / Gauntlet applied / Split triggered
- Main action-control count:
- Independent setup decisions / parameters:
- Partition treatment: None / Wizard / Progressive disclosure / Contextual overlay / Mode switch / Dedicated screen / Overflow
- Exception and reason: None / [reason]
- Gauntlet outcome if a ceiling was breached: [what was cut, deferred, absorbed, defaulted, demoted, or split — and where it went]

## Intent semantics

Where cancel, reset, pause, and destroy share a destination state, record how each differs so they do not collapse into one control.

| Transition | Kind | What it preserves | What it discards | Confirmation | Returns to |
|---|---|---|---|---|---|
| | | | | Yes / No | |

Write `N/A — only [kind] exists on this screen` when there is nothing to distinguish.

## Inference and supervision

For each state tagged `inferred` in the page chart: what is inferred, what evidence or confidence is shown, where the supervisory step sits before the consequential action executes, and how the user corrects it without discarding unrelated work. Or `N/A — no inferred state`.

## Input-modality failures

| Input | Modality | Failure mode | Charted transition | Recovery treatment |
|---|---|---|---|---|
| | numeric / voice / preset / scroll / file / gesture | ambiguity / misrecognition / silent mismatch / out of range | | |

Write `N/A — no user input on this screen` when applicable.

## Concurrency

Ordering (creation / time remaining / completion / last touched), instance identity, simultaneous-completion handling, notification grouping, and which instance holds focus after an action. Or `N/A — single instance`.

## Gaps

None / [missing source behavior that must be repaired before proto.screens]

| Gap | Owning artifact | Field or behavior missing | Repair command |
|---|---|---|---|
| | US07 / JN01 / ST-PG01 | frequency / path_type / mapped story / recovery edge | proto.stories / proto.journeys / proto.statecharts |
```

Stop before `proto.screens` when any projection has an unresolved behavioral gap, an unmapped chart state, an unresolvable bucket, an error without recovery, or a view slice with more than one core intent. Do not solve those gaps by adding controls in the screen specification, and do not solve a missing weight or frequency by choosing one here.

After generation, rerun `scripts/validate_statecharts.py ./docs/ux-ui`. When `screen-projections/` exists, the validator also checks one projection per page chart, required projection sections, stable alias coverage, orphaned projections, bucket values, the hero ceiling against the number of view slices, and the presence of a Ceiling check line. Semantic priority, grouping, and applicability decisions still require `proto.continuity`.

---

---

### proto.prepare

**Output:** `./docs/ux-ui/prepare-brief.md`
**Reads:** `docs/ux-ui/design.md`, `docs/ux-ui/app-outline.md`, `docs/ux-ui/screens/inventory.md`, `docs/ux-ui/screens/sitemap.md`, `docs/ux-ui/screens/[screen-name].md` (all in-scope screen files), `docs/ux-ui/screen-projections/`, `docs/ux-ui/stories/`, `docs/ux-ui/flows/`
**Also reads if present:** `docs/ux-ui/statecharts/application.md`, `docs/ux-ui/screens/contracts.md`

Self-contained alongside `docs/ux-ui/design.md`. A generation tool with only these two files should be able to generate the prototype without reading anything else.

For mock data: use realistic specific values. "Jane Okafor, Meridian Publishing, 14 titles, Active" not "[Name], [Company], [Count], [Status]".

**Template:**
```markdown
# Prototype Build Brief

> File: docs/ux-ui/prepare-brief.md
> Self-contained generation brief for v0, Lovable, Bolt, Claude Design, Google Stitch. Use alongside docs/ux-ui/design.md.

## Overview

**Product:**
**Goal:** [What someone should be able to do]
**Fidelity:** Lo-fi / Mid-fi / Hi-fi
**Target tool:** v0 / Lovable / Bolt / Claude Design / Google Stitch / other
**Primary story:** [Story file name]
**Primary flow:** [Flow file name]
**Screens:** [Page IDs]

## Design system summary

- Framework:
- Component library + version:
- Styling:
- Dark mode:
- Navigation:
- Primary color:
- Border radius:
- Font:

## Global UI decisions

Summarise the cross-screen decisions from docs/ux-ui/design.md that the generator must follow.

- Navigation model:
- Primary action hierarchy:
- Focus/input model:
- Data freshness:
- Loading/empty/error treatment:
- Offline/degraded treatment:
- Provider/source identity:
- Layout constraints:
- Copy conventions:

(Full detail in docs/ux-ui/design.md)

## Screens to build

| Order | ID | Name | Spec file | Entry? | Notes |
|---|---|---|---|---|---|
| 1 | PG01 | | docs/ux-ui/screens/[screen-name].md | Yes | |

## Core flow

1. User at [PG01] — [what they see]
2. [Action] → [PG02]
3. [Continue]

## Mock data

### [Object]

| Field | Value |
|---|---|

## States to show

| Screen | State | How |
|---|---|---|
| PG01 | Loaded | Default |
| PG02 | Empty | Zero records |

## State-to-view hierarchy

| Screen / view slice | Core intent | Primary action | Secondary actions | Latent state-triggered controls | Partition treatment |
|---|---|---|---|---|---|
| PG01 / [slice] | | | | | |

## Implement

| From | Trigger | To |
|---|---|---|

## Stub (appear but not function)
- [Action] on [PG03]: toast only
- [Action] on [PG04]: disabled

## Edge cases

| Case | Screen | How |
|---|---|---|

## Do not
- Generate screens not in the inventory
- Render the full statechart or all recovery controls in the default view
- Create one route or artboard per behavioral state unless the projection explicitly requires it
- Expose inactive error, permission, recovery, or administrative controls
- Use components not in docs/ux-ui/design.md
- Use lorem ipsum
- Add navigation not in the design context

## Acceptance
- [ ] All screens render
- [ ] Primary flow completes end to end
- [ ] Visual style is consistent with docs/ux-ui/design.md requirements
- [ ] Empty, loading, and error states present on each screen
- [ ] Mobile layout correct at sm breakpoint
- [ ] Realistic mock data throughout
```

---

---

### proto.ui

**Output:**
- `./docs/ux-ui/ui-agent/README.md`
- `./docs/ux-ui/ui-agent/[screen-id]-[screen-name].md` — one file per in-scope screen

**Reads:** `docs/ux-ui/brief.md`, `docs/ux-ui/value-proposition.md`, `docs/ux-ui/design.md`, `docs/ux-ui/screens/inventory.md`, `docs/ux-ui/screens/sitemap.md`, `docs/ux-ui/screens/page-state-design-links.csv`, `docs/ux-ui/screens/[screen-name].md`, `docs/ux-ui/statecharts/application.md`, `docs/ux-ui/statecharts/pages/`, `docs/ux-ui/screen-projections/`, `docs/ux-ui/prepare-brief.md`, and `references/state-first-ui.md`
**Also reads if present:** `docs/ux-ui/build-brief.md`, `docs/ux-ui/patterns.md`

Use `./docs/ux-ui/` as the canonical project-relative output root. Do not write this package to any other folder unless the user explicitly overrides the root for that run.

This command compiles the canonical product specs into a UI-generation handoff package. It does not replace `docs/ux-ui/screens/*.md`. The canonical screen files remain the source of truth for product reasoning, flow traceability, actions, data, and states. The `ui-agent/` files are optimized for visual generation tools that perform better with a prescriptive screen rendering contract.

**Behaviour:**
- Does not follow the standard step pattern — no input question, no assumptions prompt, and no stop phrase.
- Read existing artifacts and write the compiled package immediately.
- Use `prepare-brief.md` as the canonical prototype brief. If `build-brief.md` exists, treat it as a legacy or alternate prototype brief and merge useful details, but prefer `prepare-brief.md` when the two conflict unless the user explicitly says otherwise. If neither exists, continue from design and screen files but include a gap note in `ui-agent/README.md` that global mock data is missing.
- Include only in-scope screens unless the user explicitly requests out-of-scope screens.
- Each screen contract must be self-contained enough to paste into a UI agent by itself.
- Preserve the source screen IDs and canonical screen names. Do not renumber screens.
- Stop with a gap report when a screen projection is missing, contains unresolved gaps, or conflicts with its chart. Do not flatten the raw statechart as a fallback.
- Do not copy `screens/page-state-design-links.csv` into `ui-agent/`. It remains canonical in `screens/`; use it to decide which states each UI-agent screen contract must render and link to it from `ui-agent/README.md`.

**Purpose of this package:**
- Make UI generation more consistent by front-loading visual language, state-to-view hierarchy, active versus latent controls, layout regions, mock data, content, negative constraints, interaction states, robustness requirements, and acceptance criteria.
- Convert broad product-spec sections into a screen-by-screen rendering contract.
- Avoid changing the canonical screen specs into a format that is noisier for product and engineering handoff.

**README.md structure:**
```markdown
# UI Agent Handoff

> File: docs/ux-ui/ui-agent/README.md
> Generated from docs/ux-ui/design.md, docs/ux-ui/screens/*.md, and docs/ux-ui/prepare-brief.md or docs/ux-ui/build-brief.md.

## Product and Design Context
[Condensed product purpose, target platform, target users, visual tone, interaction model, accessibility constraints, global visual rules, and the cross-screen UI decisions from docs/ux-ui/design.md.]

## Generation Rules
- [Global do and do-not rules from design.md, patterns.md, and the prototype brief.]
- [Cross-screen UI decisions from design.md that every screen contract must follow unless explicitly overridden.]
- Treat statecharts as behavioral possibility and screen projections as visual hierarchy. Never render the full graph, expose inactive recovery controls, or create one screen per state by default.
- Keep exactly one core intent and at most one dominant action in each view slice. Apply the projection's progressive disclosure, partitioning, guarded action, and density decisions.
- Do not render instruction fields as visible UI text. `User and usage context`, `Content priority`, `ANTI-GOALS`, data ranges, hardening notes, layout regions, and acceptance criteria are guidance. Quotation marks inside guidance do not make text visible copy. Literal visible text comes only from `CONTENT`, `COPY REQUIREMENTS`, explicit button/label/message entries, or copy labelled as title/body/button/label/message inside a state description.

## Screens

| ID | Screen | UI-agent file | View slices to render | Notes |
|---|---|---|---|---|
| PG01 | | docs/ux-ui/ui-agent/pg01-screen-name.md | | |

## Shared Mock Data
[Global mock data extracted from prepare-brief.md and, if present, build-brief.md.]

## Shared Navigation
[Core flow and route/transition summary from sitemap.md and the prototype brief. Include transition rules for back/cancel, resume, modal/sheet dismissal, interrupted flows, and destructive confirmations.]

## Acceptance
[Global acceptance criteria for the generated prototype.]

## Source Files
- docs/ux-ui/design.md
- docs/ux-ui/statecharts/application.md
- docs/ux-ui/statecharts/pages/
- docs/ux-ui/screen-projections/
- docs/ux-ui/screens/inventory.md
- docs/ux-ui/screens/page-state-design-links.csv
- docs/ux-ui/prepare-brief.md or docs/ux-ui/build-brief.md
```

**Per-screen file structure:**
```markdown
# [Screen ID] [Screen Name]

PRODUCT AND DESIGN CONTEXT

[Repeat the concise product and design context needed for this screen. Include platform, visual tone, color rules, typography, navigation/input model, and any global negative constraints. Keep this practical, not brand-marketing copy.]

---

SCREEN CONTEXT

[Where this screen sits in the product: entry points, exit points, upstream/downstream screens, and why it matters in the primary flow.]

---

SCREEN SPECIFICATION — [SCREEN ID] [SCREEN NAME]

Screen ID: [PGxx] | [Platform priority, e.g. Mobile: Critical / TV: Critical] | Scope: [In scope]

Primary purpose: [One sentence]

Primary job: [The user job this screen must satisfy]

User and usage context:
- Primary actor: [Who is using or affected by the screen]
- State of mind: [Only what matters for UI decisions]
- Physical/device context: [Device, posture, connectivity, interruptions, accessibility constraints]

Content priority:
- PRIMARY: [must be immediately visible]
- SECONDARY: [supporting information/actions]
- TERTIARY: [low-priority controls/status]

Do not render the Content priority wording itself. Treat this section as hierarchy guidance unless exact copy is repeated under CONTENT or COPY REQUIREMENTS. Do not promote PRIMARY, SECONDARY, or TERTIARY phrases into CONTENT.

ANTI-GOALS:
- [Visual, structural, copy, or interaction direction the UI agent must avoid]

CORE INTENT AND ACTION HIERARCHY:
- Core intent: [exactly one]
- HERO — dominant action: [one max]
- SECONDARY — direct actions: [two or three max]
- DEMOTED — behind disclosure: [action -> named disclosure surface; collapsed on first render]
- LATENT — state-triggered only: [action -> the state alias that reveals it]
- Partition treatment: [from screen projection]

VIEW SLICES TO RENDER — follow the state-to-view projection; do not create one artboard per behavioral state automatically:

VIEW SLICE 1 — [VIEW / VARIANT NAME] — states: [exact chart aliases]
[Concrete rendering instructions: active content and controls, visual treatment, state-specific data, hidden/latent actions, and what changes from the default.]

VIEW SLICE 2 — [VIEW / VARIANT NAME] — states: [exact chart aliases]
[Repeat for every distinct projected view. Several compatible states may share one slice.]

ACTIONS:
- [Trigger] -> [result / destination / state transition] — bucket: [hero / secondary / demoted / latent] — kind: [advance / pause / resume / reset / cancel / destroy / recover]

IN-FLOW CONTEXTUAL ACTIONS:
- [Moment/object] -> [user-initiated affordance] -> [result] -> [return to preserved screen/state]
- Distinguish user-initiated contextual capture from system suggestions. An anti-goal against suggestions or interruptions does not automatically forbid a quiet action that appears only after the user selects, focuses, or explicitly opens controls.

TRANSITION CONTRACT:
- Entry from: [upstream screen/state and trigger]
- Primary forward path: [trigger -> destination screen/state]
- Back / exit path: [where the user returns and what state remains]
- Resume / re-entry path: [if applicable]
- Blocked / error path: [where the user stays or recovers]
- Forbidden transitions: [screens/actions the UI agent must not create]

INTERRUPTION AND RE-ENTRY:
- Applicable boundary events: [events and treatment, or N/A reasons]
- Persisted re-entry: [current status/progress and Resume/Cancel/Restart or graph-supported alternatives]
- No-silent-reset rule: [what must remain preserved]

INTERACTION STATE CHART:
[Copy the matching compiled Mermaid state chart from docs/ux-ui/statecharts/pages/. The chart is behavioral guidance, not visible product UI.]

ACCESSIBLE STATE CHANGES:
- [Transition]: [announcement/non-visual status] — focus: [preserve/move target]

INFERENCE AND SUPERVISION:
- [Inferred value]: [evidence/confidence shown] — correction: [inline control preserving unrelated work]
- Or: N/A — no inferred state affects this screen.

DATA:
[Screen-specific data and whether it is local, cached, real-time, or user input.]

DATA RANGE AND EDGE CASES:
- Empty / zero data:
- Typical data:
- Maximum / dense data:
- Long text / overflow:
- Permission or partial data:

INTERACTION STATES:
- [Element/action]: default, focus, pressed/active, disabled, loading, success feedback, error feedback/recovery

RESPONSIVE AND HARDENING NOTES:
- Touch target / focus expectations:
- Mobile / tablet / desktop or platform-specific layout constraints:
- Safe-area, keyboard, remote, or viewport constraints:
- Offline, slow, duplicate-action, or concurrent-action handling:

VISUAL INDICATORS:
- [Indicator]: [meaning]

LAYOUT REGIONS:
- [Region]: [required content and purpose]

CONTENT:
- [Element]: [exact copy only, from a source Content/Copy section or explicit label/message]

Do not include optional body, hint, or caption copy unless exact visible copy is specified by the source artifacts. Use `None specified` or mark a gap when the source only gives intent or hierarchy guidance.

COPY REQUIREMENTS:
- Button labels:
- Error messages:
- Empty state:
- Confirmation / destructive copy:
- Offline / degraded copy:

MOCK DATA:
[Only the mock data needed for this screen, extracted from the prototype brief and screen file.]

FIDELITY:
[Lo-fi / Mid-fi / Hi-fi] — [visual completeness expectation and target tool if known.]

ACCEPTANCE CRITERIA:
- [Verifiable visual/product criterion]
```

**Compilation rules:**
- Convert the matching screen projection into explicit `VIEW SLICES TO RENDER`. Every chart alias must be accounted for, but compatible aliases may share one view and inactive error/recovery controls must remain latent. If the projection, CSV, chart, and screen disagree, mark the mismatch as a gap.
- Use the prototype brief for shared mock data, global navigation, prototype fidelity, target tool, core flow, setup flow, edge cases, and global "Do not" constraints.
- Use the screen file for purpose, job, content priority, actions, in-flow contextual actions, transition contract, data, interaction states, screen robustness, visual indicators, layout regions, copy, and acceptance criteria.
- Use `screens/sitemap.md` and flow files to verify each screen's transition contract. If a UI-agent transition differs from the sitemap or a flow step, mark the mismatch as a gap instead of inventing a new path.
- Copy the matching page chart into `INTERACTION STATE CHART` and use `statecharts/application.md` to verify cross-page exits. If the chart conflicts with a canonical screen or flow artifact, mark the conflict as a gap and preserve the canonical artifact; do not silently repair only the compiled package.
- Use `screen-projections/` for core intent, buckets, transition priority, state grouping, control visibility, partitioning, interruption/re-entry, inference, concurrency, accessible announcements, and focus behavior. Do not recalculate hierarchy from edge count.
- Render each bucket according to its contract: `hero` as the single dominant control; `secondary` as subordinate controls in the main content area; `demoted` behind the projection's named disclosure surface and collapsed on first render; `latent` only while its triggering state is active. Never promote a bucket during compilation — a bucket that looks wrong is a projection repair, not a rendering choice.
- Give `cancel`, `reset`, `pause`, and `destroy` distinct controls, labels, and confirmation postures even when they lead to the same state. Never give `destroy` equal visual weight with `advance`.
- Preserve in-flow contextual actions as lightweight branches. They should not become new global navigation, dashboards, tab bars, or required post-task steps unless the source screen explicitly says so.
- Preserve the copy boundary when compiling. Directional text in context, content priority, anti-goals, robustness, layout, and acceptance sections must not become UI copy. Do not promote content-priority phrases into CONTENT or COPY REQUIREMENTS. Move only confirmed visible labels/messages into CONTENT or COPY REQUIREMENTS; if exact source copy is missing, leave optional copy out or mark it as a gap.
- Use `design.md` for platform, visual tone, cross-screen UI decisions, color, typography, spacing, shape, navigation, input, focus, accessibility, and component constraints.
- Use `patterns.md` only for patterns that directly affect the screen type. Do not paste the whole pattern library into every screen.
- Make state instructions visually concrete. Prefer "row background changes to muted surface and Resume is the only enabled row action" over "show running state".
- Turn data ranges and robustness notes into renderable constraints. Prefer "show 12 visible rows plus clipped-safe scrolling; long names wrap to two lines" over "handle lots of data".
- If screen robustness or interaction-state details are missing, infer only from existing artifacts and mark the missing item as a gap rather than hiding it.
- Keep implementation details out unless they are explicit user-facing constraints. For example, a UI-agent screen can say "cached items remain visible" but should not mention Room, WorkManager, database IDs, or provider file IDs in user-facing copy.
- Preserve strong negative constraints from the product context and prototype brief. These are often what keep generated UI on-brief.
- Do not expose error-recovery, permission, administrative, cancel/reset, or fallback controls before their state or context is active. Do not give destructive, cancel, reset, and submit actions equal visual weight.
- Acceptance criteria must be checkable by looking at the generated screen or prototype. Do not include criteria that require backend code, real APIs, analytics, or persistence.
- Do not include lorem ipsum, placeholder bracket text, or generic examples. Use concrete mock data.

**When to rerun:**
- Rerun `proto.project` before `proto.ui` after any journey, chart, actor-context, interruption, or priority change.
- Rerun `proto.ui` after `proto.project`, `proto.screens`, `proto.prepare`, `proto.change`, or any design/prototype-brief update that changes visual direction, state coverage, navigation, mock data, or acceptance criteria.
- Run `proto.continuity` after `proto.ui` and after any generated UI feedback that suggests screens do not connect smoothly.

---

---

### proto.continuity

**Output:** `./docs/ux-ui/flow-continuity-review.md`
**Reads:** `docs/ux-ui/flows/`, `docs/ux-ui/stories/`, `docs/ux-ui/screens/inventory.md`, `docs/ux-ui/screens/sitemap.md`, `docs/ux-ui/screens/page-state-design-links.csv`, `docs/ux-ui/screens/[screen-name].md`, `docs/ux-ui/statecharts/index.md`, `docs/ux-ui/statecharts/application.md`, `docs/ux-ui/statecharts/pages/`, `docs/ux-ui/screen-projections/`, `docs/ux-ui/prepare-brief.md`
**Also reads if present:** `docs/ux-ui/ui-agent/`, `docs/ux-ui/patterns.md`, `docs/ux-ui/data/states.md`, screenshots or notes the user provides from generated UI output

No external input needed. Read the artifacts and write the review immediately. Do not edit specs during this command; produce a repair plan that can be applied with `proto.change` or direct user-requested edits.

**Purpose:**
Catch breaks that make generated screens feel disconnected: missing destinations, mismatched action labels, skipped intermediate states, undefined back/cancel behaviour, dead ends, accidental loops, modal dismissal gaps, resume/re-entry ambiguity, and UI-agent files that drift from canonical flow/screen specs.

**Checks to run:**
- Build a transition ledger from flows, `screens/sitemap.md`, screen `Actions`, screen `Transition contract`, and UI-agent `ACTIONS` / `TRANSITION CONTRACT` sections.
- Verify state-chart coverage: every in-scope screen appears in the application chart and has one page chart; every chart edge is supported by a canonical transition; every screen state and outgoing sitemap transition appears in its page chart.
- Flag chart drift separately: missing states, chart-only states, chart-only transitions, stale destinations, duplicate screen nodes, and absent recovery or exit paths.
- Verify projection coverage: every page-chart alias is mapped once; every user-visible transition is weighted; every view slice has one core intent and at most one dominant action; density exceptions and state grouping are explained.
- Flag projection drift separately: unmapped aliases, screen-only behavior, flattened states, inactive recovery controls exposed by default, conflicting primary actions, or a UI-agent contract that ignores partitioning.
- Verify the intent chain resolves end to end: every chart transition names an owning story; every story resolves to a journey row with a path type; every story records a weight and frequency; every projection bucket is reproducible from those values.
- Flag intent drift separately: a bucket promoted between projection and screen or between screen and UI-agent; a story weight that contradicts its journey path type; two `primary` stories on one screen; a hero or secondary ceiling breached without a recorded gauntlet outcome.
- Verify cancel, reset, pause, and destroy have distinct controls wherever they share a destination state.
- Verify every input has a charted failure transition, and every inferred state has a supervisory step before its consequential action.
- Verify every flow step that changes screen or state has a matching source screen, trigger, destination, and resulting state.
- Verify every screen action with a destination appears in `screens/sitemap.md` or is explicitly marked as local-only.
- Verify every sitemap transition appears in the source screen's actions and the destination screen's entry context.
- Verify labels and action names are consistent enough that a UI agent will not create separate controls for the same action.
- Verify back, cancel, close, exit, retry, resume, and destructive-confirmation paths are defined where relevant.
- Verify interruptible flows have a re-entry state and do not restart users at the wrong screen.
- Verify loading, empty, offline, error, permission, and concurrent-action branches have a recovery or exit path.
- Verify applicable interruption and restored-session branches have legible re-entry without silent reset; verify inapplicable boundary events include reasons rather than omissions.
- Verify AI inference is surfaced as an assumption with correction controls, and render-changing transitions define accessible announcement and focus behavior where applicable.
- Verify generated `ui-agent/` files do not invent screens, actions, routes, navigation elements, or tab bars that are absent from canonical artifacts.
- Verify the primary happy path can be walked end to end without relying on unstated transitions.
- Flag any transition where the destination screen's content priority or state does not match the action that led there.
- Scan for in-flow intent problems: capture, save, tag, annotate, bookmark, quote, clip, attach, or reuse actions that are only offered after the primary task, even though the target object exists earlier on a writing, reading, review, media, map, list, or editing surface.
- Verify contextual actions preserve the original context: cursor position, selected text, scroll position, draft content, playback position, focused item, or route state.
- Flag contradictions where an anti-goal correctly blocks system suggestions but accidentally blocks user-initiated contextual capture.

**Issue severity:**
- Critical: the primary path cannot be completed, a destination screen is missing, or the UI-agent handoff invents a conflicting navigation model.
- Important: a branch, return path, re-entry path, or error recovery is ambiguous enough that generated UI may feel broken.
- Minor: naming, label, or notes inconsistency that could confuse generation but does not block the path.

**Template:**
```markdown
# Flow Continuity Review

> File: docs/ux-ui/flow-continuity-review.md
> Reviewed: flows, sitemap, screen specs, prepare brief, and UI-agent handoff if present.

## Verdict

Ready / Needs fixes / Blocked

## Primary path walkthrough

| Flow | Step | Source | Trigger | Expected destination / state | Found | Issue |
|---|---|---|---|---|---|---|
| [flow file] | 1 | [screen/state] | [action] | [screen/state] | Yes/No | |

## Transition ledger

| From | Trigger | To | Resulting state | Back / exit | Sources |
|---|---|---|---|---|---|
| [screen/state] | [action/event] | [screen/state] | [state] | [path] | [flow, sitemap, screen] |

## Critical breaks
- [ ] [Issue] — source: [file] — fix: [specific change]

## Important smoothness issues
- [ ] [Issue] — source: [file] — fix: [specific change]

## State-chart drift
- [ ] [Missing/chart-only state or transition, stale destination, duplicate screen node, or absent page chart]

## State-to-view projection drift
- [ ] [Unmapped state, missing priority, multiple core intents, density violation, flattened graph, or latent control exposed by default]

## Intent chain drift
- [ ] [Transition with no owning story, story missing weight or frequency, weight contradicting journey path type, promoted bucket, or a breached ceiling with no gauntlet outcome] — source: [file] — fix: [repair the owning artifact and rerun]

## UI-agent drift
- [ ] [Generated handoff mismatch, invented action, missing transition, or contradicted navigation rule]

## In-flow intent issues
- [ ] [Secondary intent delayed or separated from the object of attention] — source: [file] — better treatment: [contextual action / inline branch / sheet / keep separate]

## Dead ends and loops
- [Screen or flow] — [why the user can get stuck or loop unexpectedly]

## Missing return / recovery paths
- [Action/state] — [missing back, cancel, retry, resume, or exit behaviour]

## Repair plan
1. [Smallest canonical artifact change needed]
2. [Regenerate with proto.ui if UI-agent files are stale]
3. [Rerun proto.continuity]

## Open questions
1.
```

---

---

### proto.verify

**Output:** `./docs/ux-ui/verification/` containing `[Model].tla`, one `MC_[Variant].tla` per variant, `verify.json` and `verification.md`
**Reads:** `docs/ux-ui/statecharts/pages/`, `docs/ux-ui/statecharts/application.md`, `docs/ux-ui/flows/`, `docs/ux-ui/data/states.md`, `docs/ux-ui/stories/`
**Also reads if present:** `docs/ux-ui/screens/sitemap.md` (cross-screen rules in notes), `docs/ux-ui/flow-continuity-review.md` (risks worth turning into properties)
**Runs with:** `scripts/run_tlc.py` in this skill, TLC from `tla2tools.jar`, and Java 11+

No external input needed. Read the artifacts, write the model, run it, and report. Do not edit charts, flows or states during this command; each failure goes in the report as a proposed repair, and repairs are applied through `proto.change` once the user confirms them.

**Purpose:**
The page charts are a state machine, so they can be checked exhaustively instead of by walking examples. This command translates the charts into TLA+ and has the TLC model checker explore every reachable state of a small, bounded configuration. Each promise the artifacts make, such as "the count never goes below 0" or "carrying on returns to the same pen", becomes a property. TLC either proves it holds for every path or prints the shortest path that breaks it.

It finds what reviews miss: a rule that lives only in notes, a guard with no case for a re-entry, two edges that disagree about where a resume lands. The structural validator checks that the charts are well formed; this checks that they do what the stories say.

**Writing the model:**
- One TLA+ action per chart edge, or per group of edges with the same effect. Above each action, cite the edge it implements as a comment: `\* PG01_B --> Exit_PG02: tap Carry on counting, pens left (US05)`.
- Write guards as literally as the chart allows, not as they were probably meant. The model tests the design as it stands. A guard that only makes sense with an unstated condition is a finding.
- Model the data the guards and properties need and nothing more. Abstract the rest and say so in the module header, for example "the animal list changes" instead of the add and remove sheets.
- Add ghost variables when a property needs history the design doesn't store, such as `recounting` or `pausedView`. Mark them as ghosts.
- Bound everything so TLC finishes in under a minute: a few items, counts up to expected plus a small margin. Choose bounds where each property could still fail.
- Variants: `MC_Literal` models the charts as written. When the run proposes repairs, add a constant (for example `Fixed`) that switches each repair on, and an `MC_Fixed` that sets it. Keep `MC_Literal` as the baseline: it is the record of the design before repair.

**Properties to write.** Draw each from a source and name the source in the report:

| Kind | Example | Usually comes from |
|---|---|---|
| `TypeOK` invariant | every variable stays in its range | model sanity, always include |
| Safety invariant | a summary only shows a complete count | flows (exit conditions), states (allowed values) |
| Action property `[][...]_vars` | the list can't change during a count; answers are cleared only through the reset check | stories (acceptance criteria), sitemap notes, states (blocked actions) |
| Resume and re-entry property | after pause and resume, the place, mode and value are restored | interruption stories, chart entry edges |
| Deadlock freedom | every state has a way forward | chart coverage notes; checked by the runner |
| Reachability | every modelled chart state can be reached | chart coverage; checked by the runner |

Liveness (for example "a started count can always be finished") needs fairness assumptions about the user and is usually not worth it at prototype fidelity. Deadlock freedom plus reachability is the practical substitute. List any liveness promise under Not covered.

**`verify.json`:**

| Key | Contents |
|---|---|
| `models` | Variant names, matching `MC_[name].tla` |
| `baseline` | Optional. The variant whose failures are the record rather than the result, usually `Literal` |
| `constants` | Constant substitutions shared by every variant, as `"Name": "MC definition"` |
| `invariants`, `properties` | Names of the invariants and action properties to check |
| `reachable` | `variable` (the variable holding the chart alias, usually `view`) and `values` (every alias the model covers) |
| `out_of_scope` | Every chart alias the model leaves out, with the reason |
| `trace` | Variables to show in counterexample traces |

**Run:** `TLA2TOOLS=/path/to/tla2tools.jar python3 [skill]/scripts/run_tlc.py docs/ux-ui`. If the jar or Java is missing, say so and give the download link (https://github.com/tlaplus/tlaplus/releases); do not download it without asking. The runner:
- fails when a page-chart state is neither in `reachable.values` nor in `out_of_scope`, when either names an unknown alias, or when an out-of-scope state has no reason
- checks each invariant and property in its own TLC run, so one failure does not hide another
- checks deadlock freedom and that every value in `reachable.values` is reached
- prints each counterexample as the actions taken and the variables each one changed
- reports baseline failures without failing the run

**`verification.md` sections:**
- Header: model file, TLC version, date, scope, and which variant matches the current artifacts
- What was checked: the bounded configuration and the variants
- Results: one row per property with the artifact that promises it and a result per variant
- Counterexamples: each failing trace as numbered steps in the user's terms, what should have happened, and the cause in the artifacts
- Repairs: one row per repair with the artifacts to change and the change. Mark each as proposed or applied
- Ambiguities found while formalising: prose that could be built two ways, the reading the model chose, and why
- Not covered: abstracted screens, liveness, bounds, and the built UI
- How to run

**Report (stdout):** the runner's summary, each failure with its trace in the user's terms and the proposed repair, the ambiguities, and what was left out of scope.

**Rerun** after `proto.change` or `proto.statecharts`. Update the model where the charts changed, rerun, and update `verification.md`. When repairs are applied, the fixed variant should match the current charts. When `proto.wireframe` runs, carry the safety properties over as its `invariants`.

---

### proto.wireframe

**Output:** `./docs/ux-ui/wireframe/wireframe.spec.json` and the built `./docs/ux-ui/wireframe/index.html`
**Reads:** `docs/ux-ui/statecharts/pages/`, `docs/ux-ui/screen-projections/`, `docs/ux-ui/screens/[screen-name].md` (States, Actions, Content)
**Also reads if present:** `docs/ux-ui/prepare-brief.md` (Mock data, States to show), `docs/ux-ui/ui-agent/` (view slices and CONTENT), `docs/ux-ui/verification/` (properties to carry over as invariants)
**Builds with:** `scripts/build_wireframe.py` and `assets/wireframe-shell.html` in this skill

No external input needed. Read the artifacts, write the spec, build it, and report. Do not edit charts, projections or screen specs during this command; anything the wireframe exposes goes in the report as a repair for `proto.change`.

**Purpose:**
A shallow, clickable, greyscale prototype that runs the page state charts as written. It answers "does this flow make sense when you click through it?" without any visual design: no colour, type scale, illustration or brand. Each action's size and weight comes only from its projection bucket. Hero is a filled button, secondary is outlined, latent is dashed, and demoted is an underlined link. A reviewer sees the hierarchy the projection decided, not one a designer drew.

The agent writes only the spec. The runtime is fixed and shared. The build refuses any spec that invents behaviour, so the wireframe can't drift from the charts the way a hand-drawn prototype does.

**Spec format (`wireframe.spec.json`):**

| Key | Contents |
|---|---|
| `title`, `start` | App name; the start state alias, usually the home screen's idle state |
| `data` | Mock data, from `prepare-brief.md` Mock data when present |
| `helpers` | Named JS arrow functions shared by expressions, as source strings. Each can call the others through `h` |
| `states` | One entry per page-chart alias. `ui` is the element tree; `seed` sets up data for the panel's jump buttons; `over` or `overExpr` renders the state as a bottom sheet over another state |
| `transitions` | One or more per chart row: `from`, `chart` (the chart's trigger text, exactly), `trigger` (short id used by buttons), and `to`, or `toExpr` with `targets`. Optional: `guard` (expression), `effect` (statements), `auto: true` (fires as soon as its guard holds, for system edges like "number passes expected"), `after: ms` (timed system edge). From `*`, the entries decide where "Restart app" lands |
| `relaunch` | Optional statements run when the reviewer taps Restart app, for example turning a count in progress into a paused count |
| `invariants` | Optional `{name, expr}` checked after every click and shown in the panel when broken. Carry over `proto.verify` / TLA+ safety properties when they exist |
| `fragments` | Reusable UI element lists |

Expressions see `d` (data), `h` (helpers), `s` (current state), `it` and `i` (the current item inside `each`), and `a` (a button's `arg`). Effects run before `toExpr` is evaluated. Do not clear in an effect anything that `toExpr` reads.

UI elements (`t`): `h1`, `h2`, `h3`, `p`, `small`, `big` (a giant number), `img` (a labelled grey box, never a picture), `spacer`, `card`, `stack`, `row`, `list`, `tiles`, `top` (`left` / `center` / `right`), `frag`, `input` (changes data without a transition, such as a picker or stepper), and `btn`. A `btn` has `label`, `bucket`, and `on` (trigger ids, tried in order, first passing guard wins), plus optional `arg` and `style` (`compact`, `round`). Any element may take `when`. `list`, `tiles` and `stack` take `each` (an array expression) and render their `children` once per item; on an `each` element, `when` filters items. Text uses `{{expression}}`.

**Rules for writing the spec:**
- Copy wording from screen Content, or UI-agent CONTENT when present. Where neither defines the text a state needs, write the nearest plain wording and mark it `[copy gap: reason]`. The build counts the gaps. Never invent copy silently.
- Keep state aliases, chart trigger text and buckets exactly as the chart and projection give them. Labels, screen names, kinds and stories are copied in by the build; do not restate them.
- Render a button for every user transition and nothing else. A control whose triggers have no passing transition in the current state renders disabled, so shared fragments are safe.
- Validation responses (a system edge fired by a user tap, such as "Add with no animal picked") go on the same button as the success path, guarded apart.
- Write guards as the chart states them, not as they were probably meant. When a guard is unclear, choose one reading, apply it, and list it under Ambiguities in the report.
- One `seed` per state that is not reachable from `start` with default data, so the jump panel can show every state.

**Build and checks:** run `python3 [skill]/scripts/build_wireframe.py docs/ux-ui`. It fails when:
- a spec state is not a chart alias, or a chart alias has no spec state
- a spec transition cites a chart trigger the `from` state doesn't have, or lands on a screen the chart doesn't exit to
- a chart transition has no spec transition
- a non-system transition has no button in its state
- a button's bucket differs from the projection bucket of the transition it fires
- a button names an unknown trigger

With Node available, a smoke test then loads the built page in a minimal DOM. It renders every state from its seed and clicks at random through hundreds of walks. It fails on any exception, a state never reached, a dead end, two transitions on one trigger passing at once, or a broken invariant. It warns on any transition the walks never fired.

**Report (stdout):**
- Build result and the smoke summary line
- Copy gaps: each one, with the screen spec to fix it in
- Behaviour found while building or clicking that the charts do not handle: a state you can't leave, a missing cancel, a resume landing in the wrong place
- Hierarchy mismatches: places where the UI-agent contract or screen spec styles an action differently from its projection bucket, for example a demoted action drawn as a filled button
- Ambiguities: guards that needed a reading
- How to open it: `docs/ux-ui/wireframe/index.html` in a browser; `#pg02-b` (or `#PG02_B`) deep-links to a state

**Review panel:** the built page shows the current state, Undo, Reset, Restart app, jump buttons for every state, the system events available now, a trace of every transition with its kind and story, and an annotation toggle that tags each button with its bucket, kind and story.

**Rerun** after `proto.change`, `proto.statecharts` or `proto.project`. Update the spec, rebuild, and read the report. A build failure after a chart change is the point: it lists exactly what the wireframe no longer matches.

---

### proto.reduce

**Output:** `./docs/ux-ui/reduction-review.md`, and updates `./docs/ux-ui/cut-ledger.md`
**Reads:** `docs/ux-ui/stories/`, `docs/ux-ui/flows/`, `docs/ux-ui/screens/inventory.md`, `docs/ux-ui/screens/[screen-name].md`, `docs/ux-ui/screen-projections/`, `docs/ux-ui/cut-ledger.md`
**Also reads if present:** `docs/ux-ui/app-outline.md`, `docs/ux-ui/value-proposition.md` (non-goals), `docs/ux-ui/screens/page-state-design-links.csv`

No external input needed. Read the artifacts and write the review immediately.

**Purpose:**
The generation chain only ever adds. This command is the counterweight: it runs the subtraction gauntlet from `SKILL.md` (cut → defer → absorb → default away → demote → split last) over the whole artifact set and produces concrete removals, not just observations. A good reduction review makes the prototype smaller or simpler; a review that only proposes new screens has failed its purpose.

**Checks to run, in this order:**
1. **Cut candidates** — for every story, flow branch, screen, action, and decision: what breaks if it doesn't exist for this prototype's core value (per brief and non-goals)? Flag anything whose justification is speculative.
2. **Defer candidates** — real needs that don't have to be proven in this pass.
3. **Absorb candidates** — screens/flows/actions duplicating a job an existing artifact already covers; near-duplicate screens from `proto.map` that should be one.
4. **Default-away candidates** — user decisions that could become system defaults with an escape hatch, listing everything each removal takes with it (control, state, error path, screen space).
5. **Demote candidates** — actions or content in primary flows that could move to overflow menus, settings, or secondary surfaces.
6. **Projection density** — view slices with more than one core intent, more than one dominant action, more than three competing secondary intents, or inactive edge controls visible by default. Apply cut/defer/absorb/default/demote before splitting.
7. **Split candidates (last)** — only for what survives 1–6: flows implementing more than one story's primary outcome; screens with more than one primary job, more than three medium/high-stakes decisions, or critical variants that are different tasks.
8. Check `cut-ledger.md` — flag any previously cut item that has crept back in.

Every finding names its destination: cut (with reason), deferred (with revisit trigger), absorbed into [artifact], defaulted to [value] with [escape hatch], demoted to [surface], or split to [new screen/flow]. No finding may be just "this does too much".

**Template:**
```markdown
# Reduction Review

> File: docs/ux-ui/reduction-review.md
> Gauntlet order: cut → defer → absorb → default away → demote → split. Split is last resort.

## Verdict

Lean / Reducible items found / Bloated (primary path obscured by secondary concerns)

## Summary of proposed subtractions

| # | Item | Type | Gauntlet outcome | Destination / reason |
|---|---|---|---|---|
| 1 | [screen / flow / action / decision / story] | Cut | [what breaks: nothing — speculative] |
| 2 | | Defer | [revisit trigger] |
| 3 | | Absorb | [existing artifact that covers it] |
| 4 | | Default away | [default value + escape hatch] |
| 5 | | Demote | [overflow menu / settings / secondary surface] |
| 6 | | Split | [new screen ID or variant flow — only if 1–5 all failed] |

## Ledger violations

- [Previously cut item that has been reintroduced, and by which artifact]

## What the prototype looks like after applying this review

[2–4 sentences: how many screens/flows/decisions removed or simplified, and what the primary path feels like now.]

## Apply this review

1. Confirm or adjust the proposed subtractions above.
2. Record confirmed cuts/deferrals in `docs/ux-ui/cut-ledger.md`.
3. Apply removals with `proto.change`, then rerun affected `proto.screens` and `proto.continuity`.

## Open questions
1.
```

After the user confirms outcomes, append confirmed items to `docs/ux-ui/cut-ledger.md` (create it if missing) using its standard table: Item, Decision, Reason, Date, Revisit trigger.

---

---

### proto.generate

**Output:** stdout only — no file is written to disk
**Usage:** `proto.generate [screen-name]` e.g. `proto.generate map-workspace`
**Reads:** `docs/ux-ui/design.md`, `docs/ux-ui/statecharts/pages/[screen-id]-[screen-name].md`, `docs/ux-ui/screen-projections/[screen-id]-[screen-name].md`, `docs/ux-ui/screens/[screen-name].md`, `docs/ux-ui/prepare-brief.md`, and `references/state-first-ui.md`
**Also reads if present:** `docs/ux-ui/screens/sitemap.md`, `docs/ux-ui/patterns.md`

Packages the context from three or four files into a single ready-to-paste generation prompt for a named screen. The output is formatted to paste directly into Claude Design, Google Stitch, v0, Lovable, Bolt, or any other UI generation tool.

**Behaviour:**
- Does not follow the standard step pattern — no input question, no assumptions, no stop phrase
- Reads the named screen file and the supporting files, then immediately produces the prompt
- If the screen file does not exist, list the available screens from `docs/ux-ui/screens/inventory.md` and ask which one to generate
- If `docs/ux-ui/prepare-brief.md` does not exist, generate the prompt without it and note that mock data is unavailable
- If `docs/ux-ui/screens/sitemap.md` does not exist, generate the prompt without navigation context
- If the matching chart or projection is missing, stop and instruct the user to run `proto.statecharts` and `proto.project`; do not generate from the screen file alone

**Output format:**

Print the prompt directly — no preamble, no explanation. Just the prompt, ready to copy.

The prompt has four sections assembled from the source files:

**Section 1 — Product and design context** (from design.md, and patterns.md if present)
A short paragraph covering: what the product is, who uses it, the visual tone, platform and environment, and the key interaction and accessibility requirements. Keep it to 3–5 sentences. If patterns.md exists, append a short "Patterns to follow" paragraph with the relevant patterns and anti-patterns for this screen type — omit patterns that don't apply.

**Section 2 — Screen context** (from sitemap.md if present)
One or two sentences covering where this screen sits: what leads to it and where it goes. Derived from the Screen connections list in sitemap.md. Omit if sitemap.md is not present.

**Section 3 — Behavioral hierarchy and screen specification** (from the page chart, screen projection, and [screen-name].md)
Include the full page statechart, then the projection's core intent, action hierarchy, view slices, latent controls, partitioning, interruption/re-entry, accessibility, inference, and concurrency decisions. Follow with the screen's design intent, actions, data, variants, layout regions, and content. Do not turn each state into a separate route or expose latent controls. The generation prompt section from the screen file becomes the closing instruction paragraph.

**Section 4 — Mock data** (from prepare-brief.md)
The relevant mock data object(s) for this screen. Extract only the data that applies to this screen — do not include the full brief. One or two sentences on fidelity target and target tool if specified.

**Separator between sections:** `---`

**After the prompt**, on a new line, print:
```
--- copied prompt ends here ---
Generating: [screen-name] | Tool: [target tool or "not specified"] | Files used: design.md, [screen-name].md[, prepare-brief.md][, sitemap.md]
```

This trailer is for the user's reference and should not be included when pasting into the generation tool.

---
