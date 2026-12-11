# Formal Verification — Evening Count

> File: docs/ux-ui/verification/verification.md
> Model: CountSummary.tla (TLA+), checked with TLC 2.0 (2024-08-08) on 2026-12-11.
> Scope: Home (PG01), Count (PG02), Summary (PG03); My Animals (PG04) abstracted to "the animal list changed".
> Command: `proto.verify`. Config: `verify.json`. Runner: the skill's `scripts/run_tlc.py`.
> Repairs R1–R3 were applied to the flows, domain states, sitemap and charts on 2026-12-11. `MC_Fixed` models the current charts; `MC_Literal` is kept as the record of the charts before repair.

## What was checked

The page charts were translated into a TLA+ state machine. Each TLA+ action is named after, and cites, the chart edge it implements. The charts write guards as prose ("more pens", "last pen", "all pens answered"). The model writes them down as literally as the source allows rather than as they were probably meant, so the checker tests the design as it actually stands.

TLC explored every reachable state of a 3-pen farm (cows 2, pigs 1, ducks 2), with counts allowed up to expected + 2. Two variants were checked:

- **Literal** — the charts as first generated, before repair.
- **Fixed** — the charts with repairs R1–R3 applied. This now matches the current artifacts.

## Results

| Property | Promised by | Literal (before repair) | Fixed (current) |
|---|---|---|---|
| TypeOK — every variable stays in range | Model sanity | Pass | Pass |
| RunningNeverNegative — count never below 0 | count.md (minus disabled at 0) | Pass | Pass |
| SummaryOnlyWhenComplete — Summary only shows a complete count | FL02 step 9, FL03 | Pass | Pass |
| **RecountStaysOnOnePen** — a recount from Summary counts one pen, then returns | FL03, sitemap notes | **Fail** | Pass |
| ListFrozenDuringCount — the animal list can't change mid-count | Sitemap notes, US07 | Pass | Pass |
| NoSilentReset — answers are only cleared through the Start again check | US05, FL05, design.md | Pass | Pass |
| **ResumeRestoresPlace** — Carry on returns to the same pen, mode and number | US05 acceptance criteria | **Fail** | Pass |
| NoDeadlock — every state has a way forward | ST-PG01–03 coverage notes | Pass | Pass |
| AllStatesReachable — every modelled chart state can be reached | Chart coverage | Pass (226,264 states) | Pass (66,064 states) |

## Counterexamples (Literal)

### 1. Recount carries on to the next pen

```
1. Initial            Home, Ready to count
2. HomeStart          Count, pen 1 (cows)
3. CountYesAllHere    pen 2 (pigs)
4. CountYesAllHere    pen 3 (ducks)
5. CountYesAllHere    Summary, All home
6. SummaryRecount     Count, pen 1 (recounting cows)
7. CountYesAllHere    pen 2 (pigs)        ← should have returned to Summary
```

Mac taps "Count again" on the cows, confirms them, and the app moves on to the pigs instead of returning to Summary. **Cause:** ST-PG02's guard is "more pens" vs "last pen", with no condition for a recount. The return-to-Summary rule exists only in sitemap notes and chart Notes, which a generator or developer can miss. The continuity review flagged this as a risk; the model checker confirms it with a concrete path.

### 2. Carrying on loses the one-by-one count

```
1. Initial            Home, Ready to count
2. HomeStart          Count, pen 1, Checking a pen
3. CountOneByOne      Counting one by one
4. CountStop          Home, Count paused (was counting one by one)
5. HomeCarryOn        Count, Checking a pen   ← should be Counting one by one, same number
```

Mac is counting the sheep one by one, the phone rings, and he taps Stop for now. When he carries on, Count opens on the "Are all 18 sheep in?" question, not his running number. If he taps "No, let me count them", FL02 step 3 restarts the count at 0. This breaks US05 ("Count opens at the same pen with the same running number") and a moment that matters in JN01. **Cause:** ST-PG02 has a single entry edge, `[*] --> PG02_A`, so the chart can't re-enter at PG02_B. **This was not caught by the structural validator or the continuity review.**

## Repairs (applied — the Fixed variant)

| # | Artifact | Change |
|---|---|---|
| R1 | flows/mac-sees-whats-missing.md, statecharts/pages/pg02-count.md | Add a recount guard. "Yes all here" and "Done counting" go to Summary when the pen is the last one **or the count is a single-pen recount**. Hide "Back to previous pen" during a recount. Consider a distinct `Recounting one pen` state (PG02_D) so the rule is visible in the chart, not only in Notes. |
| R2 | flows/mac-picks-up-a-paused-count.md, statecharts/pages/pg02-count.md | Add a second entry edge, `[*] --> PG02_B: Count resumed while counting one by one`. Resuming must restore the pen, the mode and the running number. |
| R3 | statecharts/pages/pg01-home.md | Change the "Carry on counting, all pens answered" guard to "paused on Summary". Pausing mid-recount leaves every pen answered, so the current guard sends Mac to Summary instead of back to the pen he was recounting. TLC confirms this with R1 and R2 applied but not R3: Start → 3 × Yes all here → Summary → recount cows → Stop for now → Carry on counting → Summary (should be Count, cows). |

Applied on 2026-12-11. R1 was done with recount guards on the existing PG02 edges rather than a new PG02_D state, so the state list and design-links CSV did not change. Charts, projections, screen specs and UI-agent contracts were updated, and the structural validator and this check were rerun.

## Ambiguities found while formalising

Writing the model forced decisions the artifacts leave open. None of these is a counterexample, but each could be built two ways:

- **"Running number passes expected"** (ST-PG02) can mean "crosses once" or "is above". Read as "is above", the More than usual card would reappear on every "+" after "Yes, keep 13". The model uses "crosses once".
- **Count again after saving** (data/states.md C5 → C2) starts a fresh count tonight. Nothing says whether the saved count is replaced, or kept alongside the new one.
- **Back to previous pen during a recount** is not specified. The fix hides it.

## Not covered

- **Liveness** (for example "a started count can always be finished"). It needs a fairness assumption about Mac not dithering forever, such as tapping Back and Yes in a loop. Deadlock freedom plus reachability is the practical substitute used here.
- **Empty-list states** (PG01_D, PG04_B) and the detail of My Animals' sheets.
- **Unbounded farms.** The checked model has 3 pens and counts up to expected + 2. The properties don't depend on the numbers, so a larger farm is unlikely to change the results, but this is not a proof for every farm size.
- **The built UI.** This checks the design model, not generated screens. Model-based tests generated from the same model would cover that.

## How to run

```bash
# One-off: download tla2tools.jar from https://github.com/tlaplus/tlaplus/releases (needs Java 11+)
export TLA2TOOLS=/path/to/tla2tools.jar
python3 [skill]/scripts/run_tlc.py docs/ux-ui                   # both models
python3 [skill]/scripts/run_tlc.py docs/ux-ui --model Fixed     # one model
```

The runner first checks coverage: every page-chart state must be modelled or listed in `out_of_scope` with a reason. It then checks each property in its own TLC run, so one failure doesn't hide the others, and prints a counterexample trace for each failure. `Literal` is the baseline, so its failures are reported as the record and don't fail the run. A full run takes about 30 seconds.

Files: `CountSummary.tla` (the model and properties), `MC_Literal.tla` and `MC_Fixed.tla` (the 3-pen configurations), `verify.json` (models, properties, modelled and out-of-scope states).
