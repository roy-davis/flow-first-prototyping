# Flow-First Prototyping

Flow-First Prototyping is an agent skill that turns an idea, a PRD or existing UX notes into a prototype specification: who uses the product, what they do, how every screen behaves, and what a UI-generation tool should draw. It works in Claude Code and Codex through `proto.*` commands, and writes everything to `./docs/ux-ui/`.

The skill starts from behaviour and derives screens last. It models people, journeys, small stories, flows and object states first, compiles them into state charts, and only then decides what each screen shows. Each screen spec traces back to a story, and the build checks those links.

The repository's `example-output/` folder is a complete run for E-I-E-I-Count, a head-count app for an elderly farmer with low tech skills and aging eyesight. It includes the source idea, every artifact, a formal verification, a clickable wireframe, and the hi-fi Figma file (`Old Macdonald.fig`).

## Install

**Claude Code:** copy the `flow-first-prototyping/` folder to `~/.claude/skills/flow-first-prototyping/`. Claude loads it when you type a `proto.*` command or ask for prototyping work.

**Codex:** copy the folder to `~/.codex/skills/flow-first-prototyping/`, then add an `AGENTS.md` to your project:

```md
# Agents

Use the skill at ~/.codex/skills/flow-first-prototyping/SKILL.md

All proto.* commands are available. Read from and write to ./docs/ux-ui/
```

The structural validator and the wireframe build use Python 3, and the wireframe's click-through test uses Node. `proto.verify` needs Java 11+ and `tla2tools.jar` from the [TLA+ releases](https://github.com/tlaplus/tlaplus/releases).

## Start a prototype

Choose a starting command by how much control you want over each stage. Every route writes the same artifacts.

**One pass.** `proto.oneshot use prd.md` runs the whole chain from a single input. Use it to see a first version quickly. Assumptions are marked provisional, so review the output before treating it as settled.

**Grouped checkpoints.** `proto.sprint` runs the chain in five groups: foundation, user understanding, structure, design, then charts, screens and handoff. It pauses for review after each group, which suits workshops and early product shaping.

**One command at a time.** Run each command in order and review each artifact before the next. This is the slowest route and gives the most control, which pays off when the problem is complex or high risk:

```text
proto.brief -> proto.actors -> proto.journeys -> proto.stories -> [proto.explore]
-> proto.outline -> proto.flows -> proto.states -> proto.design -> proto.map
-> proto.statecharts -> [proto.verify] -> proto.project -> proto.screens
-> [proto.wireframe] -> proto.reduce -> proto.prepare -> proto.ui -> proto.continuity
```

Commands in brackets are optional.

Every route accepts any source material. Paste notes into the conversation, point to a file (`proto.oneshot use prd.md`), or include an existing `docs/ux-ui/` folder (`proto.oneshot use prd.md and existing docs/ux-ui artifacts`). With no input, the skill infers from what already exists and marks its assumptions.

## How the skill builds a prototype

Each stage reads the artifacts before it and adds one layer.

| Stage | Command | What it decides |
|---|---|---|
| Brief | `proto.brief` | The idea, target users, scope, goals and assumptions |
| Actors | `proto.actors` | Who and what acts on the product. People get realistic context; systems, devices and services get operational descriptions |
| Journeys | `proto.journeys` | The real-world situation before, during and after app use, and the **primary path**: the shortest route to the outcome. Everything off it is Alternate or Edge |
| Stories | `proto.stories` | Small units with one actor, one trigger and one outcome, each with a **weight** (how prominent on screen) and a **frequency** |
| Concepts | `proto.explore` | 2–4 different app shapes to choose from before the outline fixes one, always including the most minimal |
| Outline | `proto.outline` | Likely surfaces, navigation and feature boundaries |
| Flows | `proto.flows` | The exact steps of each story: decisions, branches, errors, exits and screen changes |
| States | `proto.states` | Each object's lifecycle, with the actions allowed, blocked or hidden in each state |
| Design | `proto.design` | Platform, visual language, navigation model, copy rules and accessibility |
| Screens | `proto.map` | The screen inventory and sitemap |
| State charts | `proto.statecharts` | One application chart for navigation and one chart per page for its local states, recovery and exits |
| Projections | `proto.project` | How each page's states group into views, and how prominent each action is |
| Screen specs | `proto.screens` | One spec per screen, rendering the hierarchy the projection gives it |
| Build brief | `proto.prepare` | A self-contained brief for a visual prototyping tool |
| UI-agent files | `proto.ui` | One file per screen for a UI-generation agent: states, transitions, literal copy, mock data and acceptance criteria |

Weight and scope priority are separate. A must-have setting can still be a tertiary story: it ships, and it stays quiet on screen.

## How priority reaches the screen

A UI agent handed every transition in a state chart, with nothing to rank them, puts them all on screen. The skill prevents this by deciding priority once, early, and carrying it forward:

```text
journey      decides the primary path        -> path_type
story        records weight and frequency    -> story_weight, frequency
statechart   names the story owning an edge  -> mapped_story, kind
projection   derives the visual bucket       -> hero | secondary | demoted | latent
screen       renders the bucket it is given  -> surface, visible when
```

Each field has one owner. A command reads any field but writes only its own. When it can't resolve a field it needs, it records a gap and points to the owning artifact instead of guessing. The projection turns each transition's story weight, frequency, consequence and reversibility into a bucket, with at most one hero action and three secondary actions per view. A screen spec renders those buckets and cannot promote one.

Every artifact carries a stable ID (`JN01`, `US01`, `FL01`, `PG01`) in YAML frontmatter, so links survive renames and can be checked by script. `flow-first-prototyping/ONTOLOGY.md` defines every entity, key and constraint. Read it before changing a template.

When a screen gives an action the wrong prominence, fix the story weight or the journey's path type and rerun `proto.project`. A bucket edited by hand in a screen spec is replaced the next time `proto.screens` runs.

## Check the design

These checks find behaviour problems before visual design starts. Each one reports a problem as a repair to the artifact that owns it, and you apply repairs through `proto.change`.

**Structural validation.** `scripts/validate_statecharts.py docs/ux-ui` runs after `proto.statecharts` and `proto.project`. It checks that IDs resolve, every user-initiated chart edge has an owning story, every sitemap exit appears in a chart, and every projection respects the hero ceiling. It checks structure only; whether the behaviour makes sense is left to the checks below.

**Formal verification (`proto.verify`).** The page charts are a state machine, so they can be checked exhaustively. The agent translates them into TLA+ and writes each promise from the flows, states and stories as a property, such as "the count never goes below 0" or "carrying on returns to the same pen". The TLC model checker then explores every reachable state of a small configuration. It either proves each property for every path or prints the shortest sequence of taps that breaks it. In the example, it confirmed a recount bug the continuity review had flagged as a risk, and found one that both the validator and the review missed: resuming a paused count reopened the pen's question and lost the farmer's running number. Run it after `proto.statecharts`, before projections and screens are built on top.

**Clickable wireframe (`proto.wireframe`).** The agent writes a small spec and `scripts/build_wireframe.py` builds a greyscale HTML prototype that runs the page charts as written. Button weight comes only from projection buckets. A review panel jumps to any state, fires system events, restarts the app and traces each transition to its story. The build fails if the wireframe invents or misses chart behaviour, then clicks through hundreds of random walks to find dead ends and broken invariants. Open `docs/ux-ui/wireframe/index.html` in a browser to try it.

**Continuity review (`proto.continuity`).** Checks that journeys, stories, flows, sitemap, screens and UI-agent files agree: every action has a destination, every interruption has a way back, and labels match across files. Run it before generating visuals and after generation feedback.

**Reduction (`proto.reduce`).** Every other command adds to the design. This one removes: it tries to cut, defer, absorb or demote each element, and proposes a split only for what survives. Confirmed cuts go in `cut-ledger.md`, and later commands are blocked from bringing them back.

**Readiness review (`proto.review`).** A final check across the prototype and engineering artifacts before committing to a build.

## Change a prototype

`proto.change [what changed]` updates an existing artifact set. It analyses the impact first, lists the files it will change, and waits for your confirmation before writing. After a change that affects behaviour, rerun the derived layers:

```text
proto.change [feedback or requirement change]
proto.statecharts
proto.verify          if you use it
proto.project
proto.screens
proto.ui
proto.continuity
```

Rerun `proto.statecharts` whenever navigation, screen states, actions or transitions change. Rerun `proto.project` whenever charts, journey priority or density decisions change, and before regenerating screens.

Prototypes made before stable IDs existed still work. Run `proto.change migrate to intent ontology` to add frontmatter and get derived hierarchy instead of inferred.

## Generate screens

`proto.ui` compiles the screen specs into `docs/ux-ui/ui-agent/`, one file per screen, for a UI-generation agent or visual prototyping tool. `proto.generate PG08` prints one screen's prompt without writing files. `proto.prepare` writes a single build brief covering the whole product.

After the first generated screens, `proto.patterns` records recurring interaction decisions and anti-patterns in `patterns.md`.

## Hand off to engineering

Once the prototype is stable, these commands add implementation detail:

| Command | Writes |
|---|---|
| `proto.contracts` | Page contracts in `screens/contracts.md` |
| `proto.data` | Data requirements, including loading, missing-data and offline behaviour, in `data/requirements.md` |
| `proto.actions` | One spec per action: preconditions, permissions, validation, result, state change, feedback, undo and analytics, in `actions.md` |
| `proto.review` | A readiness review in `readiness-review.md` |

## Other commands

| Command | What it does |
|---|---|
| `proto.help` | Prints the command table, recommended flows and output folder |
| `proto.status` | Reports which artifacts exist and writes `index.md`: one row per story, traced from journey to UI-agent file, with gaps |
| `proto.value` | Writes a stakeholder-facing value proposition in `value-proposition.md` |

## Output folder

```text
docs/ux-ui/
  index.md                       traceability: one row per story
  brief.md
  value-proposition.md           proto.value
  concepts.md                    proto.explore
  app-outline.md
  design.md
  prepare-brief.md
  actions.md
  patterns.md
  cut-ledger.md
  reduction-review.md
  flow-continuity-review.md
  readiness-review.md
  actors/                        one file per actor, permissions.md
  journeys/                      one file per journey, overview.md, journey-map.xlsx
  stories/                       one file per story, overview.md
  flows/                         one file per flow
  data/                          states.md, requirements.md
  screens/                       inventory.md, sitemap.md, contracts.md, one spec per screen,
                                 page-state-design-links.csv (one row per chart state, for design tracking)
  statecharts/                   application.md, pages/ (one chart per screen)
  screen-projections/            one projection per screen
  verification/                  TLA+ model, verify.json, verification.md
  wireframe/                     wireframe.spec.json, index.html
  ui-agent/                      README.md, one file per screen
```

`statecharts/` and `screen-projections/` are compiled from the other artifacts. Regenerate them instead of editing them by hand.

## Working tips

- Keep journeys broad and stories small. Split a story that needs more than one screen transition.
- Decide each journey's primary path deliberately. Every later command uses it to rank actions.
- Treat one-pass output as a draft. Read the assumptions sections and correct them before building on the result.
- Use `proto.change` for targeted updates. Regenerating everything discards decisions recorded in earlier artifacts.
