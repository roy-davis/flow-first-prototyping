# PG03 Summary

PRODUCT AND DESIGN CONTEXT

E-I-E-I-Count is a phone app that walks Old MacDonald, a 78-year-old farmer with failing eyesight and low tech confidence, through his evening animal head count, one pen at a time. Mobile web prototype at 390×844 portrait. Visual tone: warm, plain and steady, like a farmhouse kitchen. Cream background #FFF8E7, text #1C1A17, barn-red #9E1B14 hero buttons with white text, white cards with 3px #6B6357 borders, green #1D5A2C for "all home" and "kept safe", brown-amber #7A4100 for "missing", blue #1F4E79 for "more than usual". Font: Atkinson Hyperlegible; body 22px, headings 34px, nothing under 20px. Hero buttons full width, 72pt tall; secondary 64pt with border; demoted actions are large underlined links. Touch through gloves: 64×64pt minimum targets with 16pt gaps; no swipes, long-presses or gestures. AAA contrast. Status is always words plus a symbol (✓, !, +), never colour alone. No tab bar, menu, drawer, settings or history. Never use the words sync, session, settings, delete, submit, error or OK.

---

SCREEN CONTEXT

Summary gives the verdict after the last pen and saves the count. It opens from Count (last pen answered) or Home (carry on after every pen was answered). It leads back to Count for a single-pen recount, and to Home after Done.

---

SCREEN SPECIFICATION — PG03 SUMMARY

Screen ID: PG03 | Mobile: Critical | Scope: In scope

Primary purpose: Give the verdict in one sentence and save the count.

Primary job: Know whether everyone is home, and keep tonight's count.

User and usage context:
- Primary actor: Mac the Meadow Minder (Old MacDonald).
- State of mind: Wants to go in; worried if something is missing.
- Physical/device context: In the yard at dusk, maybe no signal.

Content priority:
- PRIMARY: Verdict sentence and the save button.
- SECONDARY: Group list with short groups first, and recount buttons.
- TERTIARY: Backup line after saving.

Do not render the Content priority wording itself. Treat this section as hierarchy guidance unless exact copy is repeated under CONTENT or COPY REQUIREMENTS. Do not promote PRIMARY, SECONDARY, or TERTIARY phrases into CONTENT.

ANTI-GOALS:
- No charts, percentages or tables of numbers to compare.
- No alarm red for missing animals.
- "Waiting for signal" must never look like an error.

CORE INTENT AND ACTION HIERARCHY:
- Core intent: Save tonight's count, knowing the verdict.
- HERO — dominant action: Save tonight's count / Save — 2 ducks missing; Done (Saved).
- SECONDARY — direct actions: Count the ducks again (Some missing); Count again row links (All home).
- DEMOTED — behind disclosure: None.
- LATENT — state-triggered only: None.
- Partition treatment: None; Saved is the same page with a confirmation.

VIEW SLICES TO RENDER — follow the state-to-view projection; do not create one artboard per behavioral state automatically:

VIEW SLICE 1 — ALL HOME — states: PG03_A
Heading "Tonight's count". A green-bordered verdict card: "All 49 animals are home ✓". Below it, six 88pt rows (picture, "Cows — 6 of 6"), each with a quiet underlined "Count again" at the right. Bottom: barn-red "Save tonight's count".

VIEW SLICE 2 — SOME MISSING — states: PG03_B
Same layout. A brown-amber-bordered verdict card with "!": "2 ducks are missing", containing a 64pt bordered "Count the ducks again". The Ducks row comes first: "Ducks — 10 of 12 — Missing" in brown-amber bold with "!". Other rows follow without row links. Bottom: barn-red "Save — 2 ducks missing". When the verdict is an extra animal ("1 more sheep than usual", blue border with "+"), the button reads "Save — 1 extra sheep"; with both, "Save — 2 ducks missing, 1 extra sheep".

VIEW SLICE 3 — SAVED — states: PG03_C, PG03_D
The verdict card collapses to one line above a green-bordered confirmation card: "Tonight's count is saved". The backup line under it reads "Saved on your phone. A copy will be kept safe when you have signal." (PG03_C), then changes in place to "Kept safe ✓" (PG03_D). The group list is hidden. Bottom: barn-red "Done".

ACTIONS:
- Save tonight's count -> Saved — bucket: hero — kind: advance
- Save — 2 ducks missing -> Saved — bucket: hero — kind: advance
- Count the ducks again -> Count, ducks pen only, then back to Summary — bucket: secondary — kind: advance
- Count again (row) -> Count, that pen only, then back to Summary — bucket: secondary — kind: advance
- Done -> Home, Counted tonight — bucket: hero — kind: advance

IN-FLOW CONTEXTUAL ACTIONS:
- None. Calling family about missing animals is deferred (cut-ledger).

TRANSITION CONTRACT:
- Entry from: Count (last pen) or Home (Carry on counting with every pen answered).
- Primary forward path: Save -> Saved -> Done -> PG01 Home.
- Back / exit path: No back button; OS back does nothing before saving.
- Resume / re-entry path: Leaving before saving -> Home, Count paused; Carry on returns here.
- Blocked / error path: None. Backup waiting is information only.
- Forbidden transitions: No link to My Animals; no discard or cancel.

INTERRUPTION AND RE-ENTRY:
- Applicable boundary events: CONNECTION_LOST -> save still succeeds with the waiting line; CONNECTION_RESTORED -> line changes to Kept safe; APP_BACKGROUNDED before saving -> return via Home.
- Persisted re-entry: The answered count is kept until saved.
- No-silent-reset rule: Never discard answers on leaving.

INTERACTION STATE CHART:
```mermaid
stateDiagram-v2
    state "All home" as PG03_A
    state "Some missing" as PG03_B
    state "Saved, waiting for signal" as PG03_C
    state "Saved and kept safe" as PG03_D
    state "Exit → PG02 Count" as Exit_PG02
    state "Exit → PG01 Home" as Exit_PG01

    [*] --> PG03_A: every group matches
    [*] --> PG03_B: a group is short or over
    PG03_A --> PG03_C: tap Save tonight's count
    PG03_B --> PG03_C: tap Save with missing animals
    PG03_A --> Exit_PG02: tap Count again on a group row
    PG03_B --> Exit_PG02: tap Count the ducks again
    PG03_C --> PG03_D: copy kept safe
    PG03_C --> Exit_PG01: tap Done
    PG03_D --> Exit_PG01: tap Done
    Exit_PG02 --> [*]
    Exit_PG01 --> [*]
```

ACCESSIBLE STATE CHANGES:
- Arrival: announce the verdict sentence — focus: verdict heading.
- Save: announce "Tonight's count is saved." — focus: confirmation heading.
- Kept safe: polite announcement "Kept safe" — focus: unchanged.

INFERENCE AND SUPERVISION:
- N/A — no inferred state affects this screen.

DATA:
- Expected and counted number per group (local); backup status (Tally Sync).

DATA RANGE AND EDGE CASES:
- Empty / zero data: Not reachable (Count needs at least one group).
- Typical data: 6 rows.
- Maximum / dense data: 7 rows; two short groups named in the verdict, all listed.
- Long text / overflow: "2 ducks and 1 sheep are missing" wraps to two lines.
- Permission or partial data: N/A.

INTERACTION STATES:
- Save: default, focus, pressed, disabled after the first tap (label unchanged).
- Count the ducks again / Count again: default, focus, pressed.
- Done: default, focus, pressed.

RESPONSIVE AND HARDENING NOTES:
- Touch target / focus expectations: Row links have 64pt-tall hit areas.
- Mobile / tablet / desktop or platform-specific layout constraints: Phone portrait; the list scrolls, the hero stays pinned at the bottom.
- Safe-area, keyboard, remote, or viewport constraints: Bottom safe area under the pinned button.
- Offline, slow, duplicate-action, or concurrent-action handling: Save works offline; duplicate taps ignored.

VISUAL INDICATORS:
- ✓ green: all home, kept safe.
- ! brown-amber: missing.
- + blue: more than usual.

LAYOUT REGIONS:
- Verdict: heading card.
- Group list: rows.
- Action zone: pinned hero.
- Backup line: after saving.

CONTENT:
- Page title: Tonight's count
- All home verdict: All 49 animals are home ✓
- Missing verdict: 2 ducks are missing
- Two-group verdict: 2 ducks and 1 sheep are missing
- Extra verdict: 1 more sheep than usual
- Row: Ducks — 12 of 12
- Missing row: Ducks — 10 of 12 — Missing
- Extra row: Sheep — 19, usually 18 — More than usual
- Row link: Count again
- Recount button: Count the ducks again
- Save button: Save tonight's count
- Save button (missing): Save — 2 ducks missing
- Save button (extra): Save — 1 extra sheep
- Save button (missing and extra): Save — 2 ducks missing, 1 extra sheep
- Saved heading: Tonight's count is saved
- Backup line (waiting): Saved on your phone. A copy will be kept safe when you have signal.
- Backup line (done): Kept safe ✓
- Done button: Done

COPY REQUIREMENTS:
- Button labels: As in CONTENT.
- Error messages: None.
- Empty state: N/A.
- Confirmation / destructive copy: None.
- Offline / degraded copy: Saved on your phone. A copy will be kept safe when you have signal.

MOCK DATA:
- Cows 6/6, Pigs 4/4, Ducks 10/12, Sheep 18/18, Chickens 8/8, Horses 1/1. All-home variant: Ducks 12/12 (49 animals).

FIDELITY:
Mid-fi — real type, colour and layout; Claude Design unless told otherwise.

ACCEPTANCE CRITERIA:
- The verdict is the largest text on the page and reads without glasses.
- Missing is shown with a word and a symbol, not colour alone, and never in red.
- One barn-red button per slice.
- The waiting line uses body styling, not warning or error styling.
