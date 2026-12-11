# Screen Projection Index

> File: docs/ux-ui/screen-projections/index.md
> Generated from page state charts and journey evidence. Regenerate; do not hand-edit.

| Screen ID | Screen | Page chart | Projection | Chart states mapped | Hero | Secondary | Ceiling | Density result | Gaps |
|---|---|---|---|---:|---:|---:|---|---|---|
| PG01 | Home | ST-PG01 | PJ-PG01 | 5 | 1 per slice max | 2 max | Pass | Exception: no hero on Count paused and Counted tonight | None |
| PG02 | Count | ST-PG02 | PJ-PG02 | 3 | 1 per slice | 3 max | Pass | Pass | None |
| PG03 | Summary | ST-PG03 | PJ-PG03 | 4 | 1 per slice | 2 max | Pass | Pass | None |
| PG04 | My Animals | ST-PG04 | PJ-PG04 | 5 | 1 per slice max | 0 | Pass | Exception: no hero on One fewer check | None |

## Validation

- [x] Every in-scope page chart has exactly one projection.
- [x] Every page-chart state alias appears in one state-to-view row.
- [x] Every user-visible transition resolves to an owning story, and through it to centrality and frequency.
- [x] Every user-visible transition has a derived bucket and a UI treatment.
- [x] Each view slice has at most one hero and at most three secondary, or a recorded exception.
- [x] Every view slice has one core intent and at most one dominant action.
- [x] Cancel, reset, pause, and destroy transitions have distinct treatments where they share a destination.
- [x] Error, interruption, inference, accessibility, and concurrency rules are resolved or marked N/A with evidence.
