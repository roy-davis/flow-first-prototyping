# Ontology: Entity-Relationship Model

The data model behind the `proto.*` pipeline. Every entity here is extracted from a template in `references/templates/` — this is a description of what the skill already produces, not a proposal.

Read it when changing a template, adding a command, or extending `scripts/validate_statecharts.py`. If an edit would break a relationship on this page, it will break traceability at runtime.

---

## 1. The whole model

Three spines — intent, behaviour, projection — joined at two points.

```mermaid
erDiagram
    ACTOR ||--o{ JOURNEY : "acts in"
    ACTOR ||--o{ STORY : "acts in"
    ACTOR ||--o{ FLOW : "acts in"
    ACTOR ||--o{ PERMISSION : "granted"

    JOURNEY ||--|{ JOURNEY_STAGE : "sequences"
    JOURNEY_STAGE ||--o{ STORY_OPPORTUNITY : "yields"
    STORY_OPPORTUNITY |o--o| STORY : "becomes"
    JOURNEY ||--o{ STORY : "scopes"
    STORY ||--|{ FLOW : "implemented by"
    FLOW ||--|{ FLOW_STEP : "sequences"

    DOMAIN_OBJECT ||--|{ DOMAIN_STATE : "has"
    DOMAIN_OBJECT ||--|{ DOMAIN_TRANSITION : "has"
    DOMAIN_STATE ||--o{ DOMAIN_TRANSITION : "source of"
    FLOW }o--o{ DOMAIN_OBJECT : "moves"

    STORY }o--o{ SCREEN : "served by"
    SCREEN ||--o{ SITEMAP_CONNECTION : "navigates from"
    SCREEN ||--o{ SITEMAP_CONNECTION : "navigated to"

    SCREEN ||--|| PAGE_CHART : "charted by"
    PAGE_CHART ||--|{ CHART_STATE : "declares"
    PAGE_CHART ||--|{ CHART_TRANSITION : "declares"
    CHART_STATE ||--o{ CHART_TRANSITION : "source of"
    CHART_STATE ||--o{ CHART_TRANSITION : "target of"
    STORY ||--o{ CHART_TRANSITION : "owns"

    PAGE_CHART ||--|| PROJECTION : "filtered into"
    SCREEN ||--|| PROJECTION : "projected by"
    PROJECTION ||--|{ VIEW_SLICE : "partitions into"
    VIEW_SLICE }|--|{ CHART_STATE : "groups"
    PROJECTION ||--|{ TRANSITION_PRIORITY : "weights"
    CHART_TRANSITION ||--|| TRANSITION_PRIORITY : "weighted as"

    SCREEN ||--|| SCREEN_SPEC : "specified by"
    SCREEN_SPEC ||--|{ SCREEN_ACTION : "declares"
    TRANSITION_PRIORITY |o--o| SCREEN_ACTION : "renders as"
    SCREEN_SPEC ||--o| UI_AGENT_CONTRACT : "compiled into"
    SCREEN_SPEC ||--|{ PAGE_STATE_LINK : "tracked by"
    CHART_STATE ||--o| PAGE_STATE_LINK : "traced by"

    CUT_LEDGER_ENTRY }o--o| STORY : "records removal of"
    CUT_LEDGER_ENTRY }o--o| SCREEN : "records removal of"
```

### The two joins that matter

**`STORY ||--o{ CHART_TRANSITION`** is the bridge added in the intent-ontology change. Before it, the intent spine and the behaviour spine were two disconnected graphs joined only by prose, which is exactly why `proto.project` had to guess at weighting. Every user-initiated edge now names its owning story, so centrality and frequency resolve by lookup.

**`CHART_TRANSITION ||--|| TRANSITION_PRIORITY`** is where possibility becomes hierarchy. One row per transition, carrying the derived bucket. Everything downstream reads this and adds nothing.

Cut either join and the model reverts to a screen generator that has to invent its own priorities.

---

## 2. Intent layer

```mermaid
erDiagram
    ACTOR {
        string id PK "AC01"
        string actor_type "human, non_human"
        string name
    }
    JOURNEY {
        string id PK "JN01"
        string actor FK
        list primary_path "shortest stage sequence to the end state"
        string real_world_trigger
        string starting_context
        string resolved_end_state
    }
    JOURNEY_STAGE {
        string name PK
        string journey FK
        string path_type "derived: Primary, Alternate, Edge"
        text prose
        text data_needed
        text friction_risk
    }
    STORY_OPPORTUNITY {
        string stage FK
        string candidate
        string path_type
        text why_it_matters
    }
    STORY {
        string id PK "US01"
        string actor FK
        string journey FK
        string journey_stage FK
        string path_type "copied from journey; never decided here"
        string story_weight "primary, secondary, tertiary"
        string frequency "high, medium, low, unknown"
        string priority "scope axis: Must, Should, Nice"
        string primary_outcome_state FK "backfilled by proto.statecharts"
        list flows FK
    }
    FLOW {
        string id PK "FL01"
        string actor FK
        string story FK
        string journey FK
        string trigger
        string entry_point
        text abandon_and_reset_behavior
        list exit_states
    }
    FLOW_STEP {
        int ordinal PK
        string flow FK
        string action
        string journey_stage FK
    }

    ACTOR ||--o{ JOURNEY : acts-in
    JOURNEY ||--|{ JOURNEY_STAGE : sequences
    JOURNEY_STAGE ||--o{ STORY_OPPORTUNITY : yields
    STORY_OPPORTUNITY |o--o| STORY : becomes
    STORY ||--|{ FLOW : implemented-by
    FLOW ||--|{ FLOW_STEP : sequences
```

`STORY.path_type` is a denormalised copy of `JOURNEY_STAGE.path_type`. That redundancy is deliberate — it keeps a story readable standalone — and it is exactly what the validator checks for coherence. It is the one place in the model where the same value legitimately lives twice.

---

## 3. Behaviour and projection layers

```mermaid
erDiagram
    SCREEN {
        string id PK "PG01"
        string name
        string screen_type "List, Detail, Form, Dashboard, etc"
        string priority "Must, Should, Nice"
        string scope "In, Out"
        string route
        list access_roles
        list stories FK
    }
    PAGE_CHART {
        string id PK "ST-PG01"
        string screen FK
    }
    CHART_STATE {
        string alias PK "PG01_A"
        string chart FK
        string label
        bool is_exit_boundary
    }
    CHART_TRANSITION {
        string chart FK
        string from_state FK
        string trigger
        string to_state FK
        string kind "advance, pause, resume, reset, cancel, destroy, recover, system"
        string mapped_story FK "null only for system transitions"
        string source_evidence
        bool inferred
    }
    PROJECTION {
        string id PK "PJ-PG01"
        string screen FK
        string chart FK
        string core_intent "exactly one"
        string partition_treatment
        string ceiling_check "Pass, Gauntlet applied, Split triggered"
    }
    VIEW_SLICE {
        string name PK
        string projection FK
        string entry_condition
        list state_aliases FK
    }
    TRANSITION_PRIORITY {
        string transition FK
        string projection FK
        string centrality "looked up from story.path_type"
        string frequency "looked up from story.frequency"
        string consequence "decided here"
        string reversibility "decided here"
        string bucket "derived: hero, secondary, demoted, latent, system"
        string ui_treatment
        string visibility_condition
    }
    SCREEN_SPEC {
        string id PK "same value as SCREEN.id"
        string mode "explore, commit"
        string chart FK
        string projection FK
        list stories FK
    }
    SCREEN_ACTION {
        string action PK
        string screen_spec FK
        string precondition
        string kind "from chart"
        string bucket "from projection; may not be promoted"
        string surface
        string visible_when
    }
    UI_AGENT_CONTRACT {
        string screen FK
    }
    PAGE_STATE_LINK {
        string design_id PK "PG01.A"
        string page_state_name
        string item_type "Page, Sub-state"
        string state_type
        string figma_link
    }

    SCREEN ||--|| PAGE_CHART : charted-by
    PAGE_CHART ||--|{ CHART_STATE : declares
    PAGE_CHART ||--|{ CHART_TRANSITION : declares
    CHART_STATE ||--o{ CHART_TRANSITION : endpoint-of
    SCREEN ||--|| PROJECTION : projected-by
    PROJECTION ||--|{ VIEW_SLICE : partitions-into
    PROJECTION ||--|{ TRANSITION_PRIORITY : weights
    CHART_TRANSITION ||--|| TRANSITION_PRIORITY : weighted-as
    SCREEN ||--|| SCREEN_SPEC : specified-by
    SCREEN_SPEC ||--|{ SCREEN_ACTION : declares
    SCREEN_SPEC ||--o| UI_AGENT_CONTRACT : compiled-into
    SCREEN_SPEC ||--|{ PAGE_STATE_LINK : tracked-by
```

---

## 4. Entity catalogue

`Canonical` entities are authored and may be edited. `Derived` entities are compiled from canonical ones and must be regenerated rather than hand-edited — an edit to a derived entity is silently discarded on the next run.

| Entity | Kind | Physical home | Written by |
|---|---|---|---|
| `ACTOR` | Canonical | `actors/[name].md` | `proto.actors` |
| `PERMISSION` | Canonical | `actors/permissions.md` | `proto.actors` |
| `JOURNEY` | Canonical | `journeys/[actor]-[scenario].md` | `proto.journeys` |
| `JOURNEY_STAGE` | Canonical | embedded in the journey file | `proto.journeys` |
| `STORY_OPPORTUNITY` | Canonical | Story opportunities table in the journey | `proto.journeys` |
| `STORY` | Canonical | `stories/[actor]-[story].md` | `proto.stories` |
| `FLOW`, `FLOW_STEP` | Canonical | `flows/[actor]-[scenario].md` | `proto.flows` |
| `DOMAIN_OBJECT`, `DOMAIN_STATE`, `DOMAIN_TRANSITION` | Canonical | `data/states.md` | `proto.states` |
| `SCREEN` | Canonical | `screens/inventory.md` | `proto.map` |
| `SITEMAP_CONNECTION` | Canonical | `screens/sitemap.md` | `proto.map` |
| `PAGE_CHART`, `CHART_STATE`, `CHART_TRANSITION` | **Derived** | `statecharts/pages/*.md` | `proto.statecharts` |
| `PROJECTION`, `VIEW_SLICE`, `TRANSITION_PRIORITY` | **Derived** | `screen-projections/*.md` | `proto.project` |
| `SCREEN_SPEC`, `SCREEN_ACTION` | Canonical | `screens/[screen-name].md` | `proto.screens` |
| `PAGE_STATE_LINK` | **Derived** | `screens/page-state-design-links.csv` | `proto.screens` |
| `UI_AGENT_CONTRACT` | **Derived** | `ui-agent/*.md` | `proto.ui` |
| `CUT_LEDGER_ENTRY` | Canonical | `cut-ledger.md` | `proto.reduce` |
| Spine row | **Derived** | `index.md` | `proto.status` |

`SCREEN_SPEC` is canonical despite sitting late in the chain: it carries copy, layout regions, and robustness decisions that exist nowhere upstream. It is the only late-chain entity a human should edit — and even then it may not change a bucket.

---

## 5. Constraints the model enforces

Referential integrity, checked by `scripts/validate_statecharts.py`:

| Constraint | Failure mode it prevents |
|---|---|
| `STORY.journey` resolves to a `JOURNEY` | Orphan stories that no journey justifies |
| `CHART_TRANSITION.mapped_story` resolves to a `STORY`, unless `kind = system` | An edge nobody asked for reaching the UI |
| `CHART_TRANSITION` ↔ Mermaid edge is a bijection | A table and a diagram disagreeing about behaviour |
| `STORY.path_type` matches its journey's stage row | Priority quietly rewritten downstream of the journey |
| Every `JOURNEY` with stories has at least one `Primary` story | A journey whose core outcome nothing implements |
| `id` is unique across all entities | Cross-references resolving to the wrong artifact |

Domain constraints:

| Constraint | Where |
|---|---|
| `story_weight ∈ {primary, secondary, tertiary}` | validator |
| `frequency ∈ {high, medium, low, unknown}` | validator |
| `path_type ∈ {Primary, Alternate, Edge}` | validator |
| `kind ∈ {advance, pause, resume, reset, cancel, destroy, recover, system}` | validator |
| `bucket ∈ {hero, secondary, demoted, latent, system}` | validator |
| At most one `bucket = hero` per `VIEW_SLICE` | validator |
| At most three `bucket = secondary` per `VIEW_SLICE` | `proto.project`, `proto.continuity` |
| At most one `STORY` with `story_weight = primary` per `SCREEN` | `proto.stories`, split trigger |
| Every failure `CHART_STATE` has an outgoing transition | validator |
| `SCREEN_ACTION.bucket` equals its `TRANSITION_PRIORITY.bucket` | `proto.continuity` |

The last one is semantic rather than structural — matching an action name to a transition is fuzzy, so the validator only checks the hero ceiling and leaves promotion detection to `proto.continuity`.

---

## 6. What this model makes possible

Now that the entities and keys are explicit, several things become mechanical rather than exploratory:

- **A machine-readable export.** `CHART_STATE` plus `CHART_TRANSITION` is already an XState machine in all but syntax. A `proto.export` command could emit XState JSON, SCXML, or a Graphviz render as a *generated* artifact — the correct shape for that, rather than authoring charts in JSON and duplicating the Mermaid source.
- **Impact queries.** "Which screens does `US04` touch?" is a join across three tables, which is what `proto.change` currently does by reading everything.
- **Obsidian Dataview.** Every entity has typed frontmatter, so the vault can render the spine, unresolved fields, and per-actor story lists as live queries without any new tooling.
- **Coverage metrics.** Stories with no flow, chart states in no view slice, journeys with no primary story — all countable rather than reviewed by eye.

## 7. What this model is not

This is the ERD of the **design process**, not of the product being designed. The product's own entities live in `data/states.md` (`DOMAIN_OBJECT`) and `data/requirements.md`, and are deliberately thin here — the skill models object lifecycles and action availability, not attributes, keys, or cardinality.

If a product ERD is wanted, that is a different extraction: read `data/states.md`, `data/requirements.md`, and the screen `Data required` tables, and infer entities and relationships from them. That would be a new command rather than an extension of this model.
