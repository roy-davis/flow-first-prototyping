# Change and Pattern Workflows

Detailed behavior for ingesting changes and maintaining the reusable pattern library.

---

### proto.change

**Output:** updates affected files in place — no new files created
**Usage:** `proto.change [description of change or new feature]`
**Reads:** all existing files in `./docs/ux-ui/`

Ingests a change description or new feature request, analyses which existing artifacts are affected, confirms the impact list with the user, then updates only the affected files in dependency order.

This command does not follow the standard step pattern. It has its own four-step process.

---

#### Step 1 — Accept the change description

The change description comes inline with the command:

```
proto.change add offline support for the mob movement screen
proto.change new actor: farm owner who reviews weekly reports
proto.change new non-human actor: sync worker that indexes files overnight
proto.change the source connection flow needs a QR code scan option
proto.change rename "paddock" to "block" throughout
```

If the user runs `proto.change` with no description, ask:
> What is changing? Describe the feature, fix, or addition — or paste a requirements document, ticket, or notes.

Wait for a response before proceeding.

---

#### Step 2 — Impact analysis

Read all files in `./docs/ux-ui/` and determine which artifacts are affected by the change. Reason through the dependency chain — a change to an actor may affect journeys, flows, and screens. A new flow may affect the sitemap, inventory, and screen files.

Before listing additions, run the change through the subtraction gauntlet from `SKILL.md` (cut → defer → absorb → default away → demote → split last):
- Can an existing screen, flow, pattern, or state absorb this instead of new surface being created?
- Can any part become a system default instead of a user decision?
- Does this new information make anything *existing* removable? A change that adds capability often obsoletes an older workaround — look for it.
- Check `docs/ux-ui/cut-ledger.md`: if the change reintroduces something previously cut, flag it explicitly rather than silently reviving it.

For each affected file, identify specifically what needs to change and why.

Print the impact analysis in this format — do not update any files yet:

```
─────────────────────────────────────────────
  proto.change impact analysis
─────────────────────────────────────────────
  Change: [description]

  Gauntlet result: [absorbed into existing X / new surface justified because Y]

  Files to update:
  ✎ docs/ux-ui/[file]        [what changes and why]
  ✎ docs/ux-ui/[file]        [what changes and why]

  Removals enabled by this change:
  − docs/ux-ui/[file]        [what can now be cut/simplified and why — write "none found" only after actually looking]

  Files not affected:
  ✓ docs/ux-ui/[file]

  New files to create:
  + docs/ux-ui/[file]        [what it is]

─────────────────────────────────────────────
  [N] files to update, [N] to create, [N] removals

  Reply "yes" to proceed, adjust the list, or "cancel".
─────────────────────────────────────────────
```

Stop and wait for the user's response before writing anything.

---

#### Step 3 — Apply updates

If the user replies "yes" or "proceed", update files in dependency order:

1. Brief and value proposition (if affected)
2. Actors (if affected)
3. Journeys, stories, and app outline (if affected)
4. Flows (if affected)
5. Domain states (if affected)
6. Design (if affected)
7. Screen inventory and sitemap (if affected)
7a. Traceability spine `index.md` (regenerate whenever any artifact was added, removed, or re-linked)
8. State-chart package — application chart, affected page charts, then coverage index (if it already exists, or if the user explicitly asks to generate it)
9. Screen projections — affected projections, then projection index (if they already exist, or if the user explicitly asks to generate them)
10. Individual screen specs and page-state links (if affected)
11. Prepare brief (if affected)
12. UI-agent handoff package (only if it already exists, or if the user explicitly asks to update it)

If the user adjusts the list (removes or adds files), honour their changes before proceeding.

For each file updated, add a change log entry as the first line of the file, immediately after any existing provisional notice:

```
> 📝 Changed: [brief description of what changed] — proto.change "[original input]"
```

If a file already has change log entries, prepend the new one so the most recent is always first.

Do not regenerate files from scratch. Make targeted edits — preserve all existing content that is not affected by the change.

Print progress as each file is updated:

```
✎ docs/ux-ui/flows/aroha-moves-mob.md       updated — offline branch added
✎ docs/ux-ui/screens/mob-movement.md        updated — offline variant and queued state added
+ docs/ux-ui/screens/mob-movement-offline.md created
✓ docs/ux-ui/screens/sitemap.md             updated — new screen connection added
```

---

#### Step 4 — Summary and stop

After all updates are complete, print:

```
─────────────────────────────────────────────
  proto.change complete
─────────────────────────────────────────────
  [N] files updated, [N] files created

  Changed files:
  - docs/ux-ui/[file]
  - docs/ux-ui/[file]

  Run proto.generate [screen-name] to produce a
  generation prompt for any updated screens.
  Run proto.statecharts to rebuild application and page behavior maps.
  Run proto.project to rebuild state-to-view hierarchy.
  Run proto.ui to rebuild the UI-agent handoff package.
  Run proto.review to check overall readiness.
─────────────────────────────────────────────
```

---

#### Edge cases

**Rename or terminology change** — if the change is a rename (e.g. "paddock" → "block"), perform a targeted find-and-replace across all affected files. List every file touched in the impact analysis. Confirm before executing — renames touch many files.

**Conflicting changes** — if the requested change contradicts something in an existing artifact, flag the conflict in the impact analysis rather than silently overwriting. Example: "This change adds an offline queue state to mob-movement, but docs/ux-ui/data/states.md currently defines mob-movement as having no offline states. Updating states.md will change the allowed actions table — confirm this is intended."

**New actor** — if the change adds a human actor, run the full human actor generation flow unless the user asks for light actors. If the change adds a system, service, integration, model, scheduled worker, or automation, use the non-human actor template. Then identify which existing flows and screens the new actor participates in or affects and update those.

**New screen** — if the change requires a new screen, add it to the inventory, update the sitemap, generate its page chart and screen projection, then generate the screen spec. Do not generate a screen spec for screens that are out of scope unless the change explicitly brings them into scope.

**Change affects the prepare brief** — always check whether mock data, the core flow, or the screen list in prepare-brief.md needs updating. This is easy to miss but important for generation quality.

**Change affects the UI-agent handoff** — if `docs/ux-ui/ui-agent/` exists, flag that it must be regenerated or updated after changes to design, state charts, screen projections, screens, page-state links, sitemap, mock data, build brief, or prepare brief. Prefer rerunning `proto.ui` over hand-editing UI-agent files, because they are compiled from canonical artifacts.

**Change affects state charts** — if `docs/ux-ui/statecharts/` exists, flag it whenever flows, domain states, the inventory, sitemap, page-state links, screen states, actions, or transition contracts change. Prefer rerunning `proto.statecharts` over hand-editing compiled charts. Regenerate `application.md` when navigation changes, regenerate only affected page charts when page behavior changes, and always refresh `index.md` coverage. If a screen-spec change introduces new behavior, repair its upstream flow/state/sitemap evidence before regenerating rather than making the screen the sole source.

**Change affects screen projections** — if `docs/ux-ui/screen-projections/` exists, flag it whenever journeys, stories, actors, page charts, state grouping, transition priority, interruption assumptions, inference behavior, accessibility behavior, or density decisions change. Rerun `proto.project` after `proto.statecharts` and before regenerating screens or UI-agent files.

**Change introduces a new interaction pattern** — if the change adds a new interaction type, flag in the impact analysis whether patterns.md exists and whether it needs a new entry. Do not create patterns.md if it doesn't exist — suggest the user run proto.patterns instead.

**Change affects the intent chain** — if the change alters what matters to the actor rather than only how it works, it touches the ontology. Adding a story, changing which stages sit on a journey's primary path, or changing how often something happens all change downstream visual hierarchy. Update the owning artifact and let the change flow: journey `path_type` → story `story_weight` and `frequency` → chart `Mapped story` → projection `Bucket` → screen `Surface`. Never patch a bucket directly in a screen spec to get the layout you want — that breaks the chain silently and the next `proto.project` run will overwrite it.

---

---

### Intent ontology migration

Artifact sets created before the intent ontology have no IDs and no frontmatter. `scripts/validate_statecharts.py` reports these as `Intent ontology: not migrated` and warns rather than failing, so an existing prototype keeps working untouched. Migrate when the project next needs `proto.project` to derive hierarchy rather than infer it.

**Usage:** `proto.change migrate to intent ontology`

Run it as a normal `proto.change` — impact analysis first, confirmation, then writes.

**Migration steps, in order:**

1. **Assign IDs.** Walk `actors/`, `journeys/`, `stories/`, `flows/` in filename order and assign `AC01`, `JN01`, `US01`, `FL01` upward. Never reuse an ID. Screens keep the IDs they already have in `screens/inventory.md`.
2. **Add frontmatter** to every journey, story, flow, page chart, projection, and screen spec, using the templates in `references/templates/`. Keep the existing `> File:` header line.
3. **Declare each journey's primary path.** Read the journey's stages and resolved end state, and name the shortest stage sequence that reaches it. This is a judgement call and should be confirmed with the user rather than assumed — it decides everything downstream.
4. **Derive `path_type`** for each story from its journey stage's position relative to that primary path.
5. **Leave `story_weight` and `frequency` blank.** These cannot be inferred from existing artifacts without inventing evidence. List them in the migration report as unresolved fields for the user to fill, and record them in `index.md` under Unresolved fields.
6. **Add the Transitions table** to each page chart, one row per existing Mermaid edge. Infer `Kind` from the trigger label where it is unambiguous (`retry` → `recover`, `back`/`cancel` → `cancel`); leave ambiguous ones marked for review rather than guessing. Map each user-initiated transition to a story via the screen's `Story` column in the inventory.
7. **Do not backfill buckets.** Rerun `proto.project` once weights and frequencies are filled in; the buckets derive themselves.

**Migration report:** list IDs assigned, primary paths declared, transitions mapped, and every unresolved field with its owning artifact. State plainly that `proto.project` will not derive buckets until `story_weight` and `frequency` are filled in — a half-migrated project produces gaps, not silent guesses, which is the intended behavior.

---

---

### proto.patterns

**Output:** `./docs/ux-ui/patterns.md`
**Reads:** `docs/ux-ui/design.md`, `docs/ux-ui/screens/*.md`, user input
**Optional:** yes — skippable. Run after generating screens when you have real feedback, not speculatively upfront.

`docs/ux-ui/patterns.md` is a behavioural pattern library — named, reusable design decisions and constraints that apply across the product. It is not a component catalogue. It describes intent and constraints, not implementation. Generation tools use it to make consistent decisions across screens.

**When to run:**
- After generating the first few screens, when you can see what worked and what did not
- When a recurring interaction has been decided and should be applied consistently
- When proto.change flags a new interaction type that needs a pattern defining
- Not before generating screens — patterns written speculatively before seeing real output tend to be generic

**Three modes:**

**Mode 1 — Start from scratch** (default when no patterns.md exists)
Ask: Do you have generation feedback, screen outputs, or interaction decisions to capture? Paste them, or say "nothing" to create an empty patterns file with instructions for when to return.
If feedback provided: extract patterns from it.
If "nothing": create a minimal patterns.md with structure in place and a note to return after first screens.

**Mode 2 — Add a pattern**
Usage: `proto.patterns add [description]`
Adds one new entry to patterns.md. Prompts for: name, when to use, when not to use, what it must achieve, anti-pattern statement.

**Mode 3 — Review and refine**
Usage: `proto.patterns review`
Reads patterns.md and all screen specs. Checks for: patterns no longer reflected in screen specs, recurring screen spec decisions not yet captured as patterns, contextual in-flow actions that should be standardized, contradictions between patterns. Produces a short review with suggestions.

**Required fields per pattern:**
- Pattern name
- What it is — one sentence
- When to use — specific conditions
- When not to use — explicit exclusions
- What it must achieve — the behavioural outcome
- Anti-pattern — what to avoid and why

For contextual-action patterns, always define what context must be preserved when the action completes: selection, cursor, scroll position, draft text, focused item, route, playback position, or object state.

**Template:**
```markdown
# Pattern Library

> File: docs/ux-ui/patterns.md
> Behavioural patterns — intent and constraints, not implementation.
> Grows from real generation feedback. Add patterns when you see recurring decisions, not speculatively.

## Patterns

### [Pattern name]
**What it is:** [One sentence]
**When to use:** [Specific conditions]
**When not to use:** [Explicit exclusions]
**Must achieve:** [Behavioural outcome — what the user must be able to do or understand]
**Anti-pattern:** [What to avoid and why]

---

[Repeat for each pattern]

## Anti-patterns

Things this product must never do, regardless of context.

- [Anti-pattern]: [Why]

## Open questions

Recurring decisions not yet resolved into a pattern.

- [Decision]: [What is unresolved and why it matters]
```

---
