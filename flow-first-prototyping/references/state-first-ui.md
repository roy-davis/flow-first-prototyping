# State-First UI Projection

Use this reference for `proto.statecharts`, `proto.project`, `proto.screens`, `proto.ui`, `proto.generate`, and reviews of generated UI. It defines the translation from behavioral possibility to focused visual hierarchy.

## Contents

1. State-first sequence
2. Behavioral coverage
3. State-to-view projection
4. Transition priority
   - 4.1 Where centrality and frequency come from
   - 4.2 Bucket derivation
5. Density and partitioning
6. Errors, interruption, and re-entry
7. AI inference, accessibility, and concurrency
8. Generation constraints
9. Validation gate

## 1. State-first sequence

Execute these phases in order:

1. **Flow analysis** — extract the primary path, alternate branches, triggers, guards, input modalities, system events, and exits.
2. **Statechart construction** — map application navigation and page behavior before synthesizing a screen specification or UI.
3. **State-to-view projection** — weight transitions, group compatible states into view variants, and partition overloaded interaction surfaces.
4. **Screen synthesis** — specify focused views from the approved projection.
5. **UI handoff or code generation** — render only the controls and variants active in each projected view.

Do not generate a screen directly from a journey or a large raw graph. Do not let a screen specification silently add behavioral states or transitions. Repair the flow, state model, inventory, or sitemap; regenerate charts and projections; then continue.

## 2. Behavioral coverage

Map the complete graph before layout work. Name every node, trigger, guard, transition, recovery, exit, and real terminal boundary.

For each consequential process or action, evaluate these state families. The question column is what the chart must actually answer — a family named without answering it is not covered.

| State family | Meaning | The question it must answer |
|---|---|---|
| Idle | Stable arrival, cached, pre-filled, or empty condition | What is visible on arrival — a pre-filled value, the last-used value, a default, or an empty state? |
| Active / in progress | User editing or system work is underway | How does the state update while running — tick rate, progressive updates, indeterminate, or silent? |
| Paused / interrupted | Work is explicitly paused or externally interrupted | What is preserved, what resumes it, and does it differ from cancelled work? |
| Complete / elapsed | Success is held, acknowledged, reset, or exited | What ends it — held until dismissed, auto-reset after a period, or exited to another screen? |
| Error / degraded | Invalid input, unavailable dependency, lost permission, or partial operation | What condition triggered it, and which explicit transition leads out? |

Do not create all five mechanically. Mark a family `N/A` with a reason when the underlying process cannot meaningfully enter it. Apply the families to consequential processes, not every static component or decorative element.

### Transition semantics

A transition's target node does not tell you what it means. Cancel, reset, and pause are different operational intents that frequently share a destination, and collapsing them produces UI that offers the wrong control or the wrong confirmation.

Every transition carries a `Kind` from this closed set:

| Kind | Meaning | Typical UI consequence |
|---|---|---|
| `advance` | Moves the actor toward the primary outcome | Dominant or subordinate control |
| `pause` | Temporarily holds work, preserving all state | Reversible toggle; never confirmed |
| `resume` | Returns held work to its active state | Reversible toggle; never confirmed |
| `reset` | Returns to a clean starting condition in preparation for reuse | Warns only if unsaved work is lost |
| `cancel` | Abandons the current attempt and returns to the prior context | Confirmed when work is lost |
| `destroy` | Removes persisted data or an object | Always confirmed; never equal weight with `advance` |
| `recover` | Exits an error or degraded condition — retry, fallback, or dismiss | Visible only while its error state is active |
| `system` | Not user-initiated — timer, sync, inference, OS event | No control; may still change the render |

Two transitions with different kinds may share a destination state, but they may not share a control. Where `cancel`, `reset`, and `pause` all reach the same node, each needs its own labelled edge and its own kind.

### Boundary events

Use these canonical event names on chart edges so boundary behavior is consistent and checkable across pages: `APP_BACKGROUNDED`, `APP_FOREGROUNDED`, `SESSION_RESTORED`, `DEVICE_REBOOT`, `CONNECTION_LOST`, `CONNECTION_RESTORED`, `PERMISSION_REVOKED`, `DATA_STALE`, `DUPLICATE_ACTION`, `CONCURRENT_UPDATE`.

Every applicable boundary event needs a re-entry resolution rule: what the UI reconstructs on return, and from what. An event that cannot occur on the target platform is marked `N/A` with a reason rather than omitted.

Evaluate boundary events when the platform and task make them possible:

- background and foreground
- reload, reboot, crash, or restored session
- connection loss and recovery
- permission revoked while open
- stale or superseded data
- duplicate or concurrent action
- multiple simultaneous instances

Do not invent mobile operating-system behavior for a non-interruptible static web page. Record the applicability decision instead.

## 3. State-to-view projection

Treat statecharts as possibility and UI as hierarchy. Every behavioral state needs a render contract, but it does not need a separate page, frame, or simultaneously visible control.

- Group states into one view variant when they share the same primary intent and differ only in status, feedback, availability, or recoverable condition.
- Split states into separate views or subflows when they require a different primary intent, materially different information, extended decision-making, high-risk confirmation, or more inputs than can be handled clearly in one step.
- Keep error, permission, confirmation, and recovery controls latent until their state is active.
- Preserve one stable page identity when a drawer, sheet, dialog, source panel, or inline branch can maintain cursor, scroll, selection, draft, or object focus.
- Never map state nodes one-to-one to top-level screens by default.

For every page, write a projection table with:

| Behavioral state(s) | View slice / variant | Entry condition | Primary action | Secondary actions | Latent / tertiary actions | Exit or recovery | Accessibility event |
|---|---|---|---|---|---|---|---|

Use exact state aliases from the page chart so coverage can be checked deterministically.

## 4. Transition priority

Weight each user-visible transition before deciding control prominence:

| Factor | Values | Source | Purpose |
|---|---|---|---|
| Journey centrality | Primary / Supporting / Edge | Looked up — owning story's `path_type` | Whether it advances the actor's main outcome |
| Frequency | High / Medium / Low | Looked up — owning story's `frequency` | How often it occurs in the evidenced journey |
| Consequence | High / Medium / Low | Decided here | Harm or commitment if performed incorrectly |
| Reversibility | Easy / Costly / Irreversible | Decided here | Strength of guard or confirmation needed |

Apply these rules:

- Make the primary journey transition the dominant action when it is currently available.
- Use lightweight direct controls for frequent, low-consequence actions.
- Keep high-consequence actions visible when needed but guard them; frequency never overrides safety.
- Put low-frequency, high-consequence actions in a contextual confirmation or dedicated decision surface.
- Demote low-frequency, low-consequence actions to overflow, a secondary panel, or settings.
- Do not infer frequency from the number of statechart edges.

### 4.1 Where centrality and frequency come from

Centrality and frequency are **read, not decided**. Deciding them at projection time is guessing dressed as analysis, and the guess then looks like evidence in a weighting table.

| Value | Owner | Recorded in |
|---|---|---|
| Centrality | The journey | `path_type` on the journey's primary-path and story-opportunity rows, copied onto the story |
| Frequency | The story | `frequency` in the story's frontmatter |
| Owning story | The page chart | `Mapped story` in the chart's Transitions table |

Resolve a transition's weight by following that chain: transition → mapped story → its `path_type` and `frequency`.

A transition whose mapped story is missing, or whose story does not record `path_type` and `frequency`, is a **source gap**. Record it and repair the upstream artifact. Do not substitute a judgement. In explore mode, `frequency: unknown` is legal and is treated as `medium` with the assumption recorded in the projection.

### 4.2 Bucket derivation

Every user-visible transition resolves to exactly one bucket. Apply these rules in order; first match wins. A bucket assigned by judgement rather than derivation is the same guess in a new costume.

| # | Condition | Bucket |
|---|---|---|
| 1 | `Kind` is `system` — not user-initiated | `system` |
| 2 | Only reachable from an error, degraded, or permission-loss state (`Kind` is `recover`) | `latent` |
| 3 | `story_weight: primary` **and** centrality `Primary` **and** it is this view slice's core intent | `hero` |
| 4 | `story_weight` is `primary` or `secondary` **and** frequency is `high` or `medium` | `secondary` |
| 5 | Everything else — `tertiary` weight, `low` frequency, or `Edge` centrality | `demoted` |

Bucket names map onto the vocabulary used elsewhere in this file: `hero` is the dominant action, `secondary` is a direct secondary action intent, `demoted` is progressive disclosure or overflow, `latent` is state-triggered only.

Ceilings, enforced after derivation:

- **At most one `hero` per view slice.** Two heroes means two core intents, which is a split trigger.
- **At most three `secondary` per view slice.** Overflow runs the subtraction gauntlet; survivors drop to `demoted`.
- If `demoted` cannot absorb the overflow, the split trigger fires and the projection names the destination screen.

Consequence and reversibility modify treatment within a bucket; they do not change the bucket. A `destroy` transition in the `secondary` bucket stays secondary but gains a confirmation and loses equal visual weight with `advance`.

## 5. Density and partitioning

Give every view slice exactly one core intent.

- Allow one visually dominant primary action.
- Keep directly visible secondary action intents to two or three.
- Treat five action controls in the main content area as the default ceiling. Form fields, pagination, table-row affordances, and accessibility controls are not automatically counted as competing action intents; explain any dense exception.
- If more than three user-initiated transitions compete in one state, do not expose them as equal buttons. Group, sequence, demote, or split them.
- Do not place destructive, cancel, reset, and submit actions at equal visual weight.

Choose a partitioning pattern from the behavior:

- **Wizard / stepped flow** — use when setup requires more than three independent decisions or parameters that can be sequenced.
- **Progressive disclosure** — use for optional parameters, expert controls, or uncommon detail with a safe default.
- **Contextual drawer / sheet / dialog** — use for reversible secondary work that must preserve the original object and position.
- **Mode switch** — use only when modes are mutually exclusive, memorable, and genuinely different; mount controls for the active mode only.
- **Dedicated screen** — use for extended, high-risk, permission-heavy, or independently resumable work.
- **Overflow / settings** — use for low-frequency administrative actions that do not belong in the main task area.

Run the subtraction gauntlet before adding a new view. Partitioning is not permission to preserve unnecessary functionality.

## 6. Errors, interruption, and re-entry

Make non-happy-path states real render variants, not notes for later polish.

- Name the condition, explain what happened, state what was preserved or changed, and offer at least one valid exit.
- Provide retry, fallback/manual action, dismiss/return, or safe contact/support according to the actual transition graph.
- Never display error-recovery UI before the error state is active.
- Preserve user input and stable context unless the flow explicitly discards it.
- Treat mid-process re-entry as an entry path when work persists. Show current state, progress or elapsed/remaining information when relevant, and Resume, Cancel, Restart, or another graph-supported recovery action.
- Never silently reset an interrupted process to Idle.

For ambiguous input, low-confidence recognition, unavailable presets, or permission loss, define a specific state and a transition that lets the user clarify, correct, choose a fallback, or exit safely.

## 7. AI inference, accessibility, and concurrency

When AI, heuristics, or natural-language interpretation affects state, the system's understanding and the user's understanding have diverged, and the UI is the only place that divergence can be caught.

Mark the state itself. In the page chart's Transitions table, a transition whose target is produced by inference is tagged `inferred` in the Notes column, and the target state's label carries the same tag. A tagged state is a supervisory node and carries extra obligations:

- Present inferred values as assumptions, not facts.
- Show the evidence, confidence, or parameters needed to supervise the inference.
- Provide a supervisory step where the user can inspect or override the inferred parameters **before** the consequential action executes.
- Let the user correct the inference inline without discarding unrelated work.
- Frame the interaction as confirmation and correction of proposed work, not passive acceptance of an opaque result.

Input modalities fail differently, and each failure is a real transition rather than an exception. For every input in the flow, chart the failure edge for its modality: ambiguity for numeric entry (`0300` may mean three minutes or three hours), misrecognition for voice, silent mismatch for presets, out-of-range for scroll or slider input. An input with no charted failure transition is a source gap.

For every render-changing transition:

- Define the non-visual announcement or equivalent accessible status message.
- Preserve or deliberately move focus; never let a background update steal focus without cause.
- Ensure state is not communicated by color alone.

Audio and screen-reader output is linear and interruptive where a visual display is spatial and simultaneous. A transition that reads cleanly on screen can produce a stream of interruptions non-visually, so define the announcement per transition rather than per state, and say which transitions are silent.

When multiple instances of a flow can run concurrently — several timers, several uploads, several rows mid-action — a single-view assumption breaks. Define:

- **Ordering:** is the list sorted by creation, by time remaining, by completion, or by last touched?
- **Identity:** how the actor tells two running instances apart at a glance.
- **Simultaneous completion:** what happens when two instances complete in the same moment — queue, group, collapse, or coalesce the alerts.
- **Focus after action:** which instance holds focus once an action on one of them completes.

## 8. Generation constraints

- Do not render the full statechart as one screen.
- Do not expose inactive error, recovery, permission, or administrative controls.
- Do not turn every state into a route or top-level frame.
- Do not stack mutually exclusive modes.
- Do not add a dashboard, tab, modal, or screen that the projection does not justify.
- Do not hide a charted state; map it to an active, latent, or shared view variant.
- Do not promote edge transitions because they are numerous in the graph.
- Do not promote a bucket during screen synthesis or UI compilation. Repair the upstream story weight or path type and rerun the projection.
- Do not give `cancel`, `reset`, `pause`, and `destroy` the same control when they share a destination state.
- Do not use generic error messages or dead ends.

## 9. Validation gate

Do not proceed from `proto.project` to `proto.screens`, or from `proto.ui` to generation, until all applicable checks pass:

- Every page-chart state alias appears in exactly one projection row, allowing a documented shared variant.
- Every user-visible transition resolves to an owning story, and through it to a centrality and frequency.
- Every user-visible transition has consequence, reversibility, a derived bucket, and a UI treatment.
- Every transition carries a `Kind`, and no two kinds share a control.
- Each view slice has at most one `hero` and at most three `secondary` transitions, or a recorded exception.
- Every view slice has one core intent and one dominant action at most.
- Error and degraded states have a graph-supported recovery or exit.
- Persisted interrupted work has a re-entry contract.
- Boundary events are handled or marked `N/A` with evidence, and applicable ones have a re-entry resolution rule.
- Every input has a charted failure transition for its modality.
- Inferred states are tagged and expose assumptions, confidence, and a supervisory step before consequential execution.
- Render-changing transitions define announcement and focus behavior.
- Concurrent instances define ordering, identity, simultaneous completion, and post-action focus, or are marked single-instance.
- Density exceptions and view splits include a reason.
- Screen specs and UI-agent contracts preserve the projection rather than flattening the graph.
