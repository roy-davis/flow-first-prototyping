# PG01 Home

PRODUCT AND DESIGN CONTEXT

E-I-E-I-Count is a phone app that walks Old MacDonald, a 78-year-old farmer with failing eyesight and low tech confidence, through his evening animal head count, one pen at a time. Mobile web prototype at 390×844 portrait. Visual tone: warm, plain and steady, like a farmhouse kitchen. Cream background #FFF8E7, text #1C1A17, barn-red #9E1B14 hero buttons with white text, white cards with 3px #6B6357 borders, green #1D5A2C for "all home" and "kept safe", brown-amber #7A4100 for "missing", blue #1F4E79 for "more than usual". Font: Atkinson Hyperlegible; body 22px, headings 34px, nothing under 20px. Hero buttons full width, 72pt tall; secondary 64pt with border; demoted actions are large underlined links. Touch through gloves: 64×64pt minimum targets with 16pt gaps; no swipes, long-presses or gestures. AAA contrast. Status is always words plus a symbol (✓, !, +), never colour alone. No tab bar, menu, drawer, settings or history. Never use the words sync, session, settings, delete, submit, error or OK.

---

SCREEN CONTEXT

Home is where the app always opens. It shows the one thing to do tonight: start the count, carry on a paused one, see tonight's result, or add animals if the list is empty. It leads to Count (start, carry on, count again), Summary (carry on after the last pen was answered) and My Animals.

---

SCREEN SPECIFICATION — PG01 HOME

Screen ID: PG01 | Mobile: Critical | Scope: In scope

Primary purpose: Show the one thing to do tonight.

Primary job: Start tonight's count, or carry on with one that was paused.

User and usage context:
- Primary actor: Mac the Meadow Minder (Old MacDonald), 78, farm owner.
- State of mind: The light is going; he wants to get on with it and distrusts anything fiddly.
- Physical/device context: Outdoors at dusk, phone at arm's length, no reading glasses, gloves, low sun glare.

Content priority:
- PRIMARY: The sentence about tonight and the one button that acts on it.
- SECONDARY: The paused-count card or tonight's result card.
- TERTIARY: The My animals link.

Do not render the Content priority wording itself. Treat this section as hierarchy guidance unless exact copy is repeated under CONTENT or COPY REQUIREMENTS. Do not promote PRIMARY, SECONDARY, or TERTIARY phrases into CONTENT.

ANTI-GOALS:
- No dashboard tiles, statistics, charts or history.
- No tab bar, menu, settings or icon-only buttons.
- No more than two visible actions besides the My animals link.

CORE INTENT AND ACTION HIERARCHY:
- Core intent: Get Mac into tonight's count.
- HERO — dominant action: Start tonight's count (Ready to count); Add my animals (No animals yet).
- SECONDARY — direct actions: Carry on counting, Start again (Count paused); Count again (Counted tonight); Keep my count, Yes, start again (Start again check sheet).
- DEMOTED — behind disclosure: My animals -> underlined link at the bottom of Ready to count and Counted tonight.
- LATENT — state-triggered only: Start again check sheet -> PG01_E.
- Partition treatment: Start again check is a bottom sheet over Count paused.

VIEW SLICES TO RENDER — follow the state-to-view projection; do not create one artboard per behavioral state automatically:

VIEW SLICE 1 — READY TO COUNT — states: PG01_A
Header with "E-I-E-I-Count" and "Thursday 11 December". A large sentence, "Time to count the animals in." A friendly illustration of a farmyard gate at dusk in the upper half. Bottom half: one full-width barn-red "Start tonight's count". Below it, an underlined "My animals" link.

VIEW SLICE 2 — COUNT PAUSED — states: PG01_B
Same header. A white card with a thick border and a sheep picture: "You were counting the sheep. 3 of 6 pens done." Under the card, "Carry on counting" as a full-width 64pt bordered button (the largest control on the page, but not barn red), and below it an underlined "Start again". No My animals link in this slice.

VIEW SLICE 3 — COUNTED TONIGHT — states: PG01_C
Same header. A result card: "2 ducks were missing" with "!" (or "All 49 animals are home ✓"), "Counted at 7:42pm" and the backup line. Below it, a bordered "Count again" button and an underlined "My animals" link. No barn-red button in this slice.

VIEW SLICE 4 — NO ANIMALS YET — states: PG01_D
Same header. An empty-field illustration, heading "No animals yet", body "Tell me which animals you have, and I'll help you count them in." and a barn-red "Add my animals".

VIEW SLICE 5 — START AGAIN CHECK — states: PG01_E
A bottom sheet over Count paused with a 60% scrim. Heading "Start the count again?", body "The 3 pens you've done tonight will be cleared." A filled barn-red "Keep my count" first, then a dark-outlined "Yes, start again". Tapping the scrim does nothing.

ACTIONS:
- Start tonight's count -> Count, pen 1 — bucket: hero — kind: advance
- Add my animals -> My Animals, No animals yet — bucket: hero — kind: advance
- Carry on counting -> Count at the same pen, mode and running number, or Summary if he paused there — bucket: secondary — kind: resume
- Start again -> Start again check sheet — bucket: secondary — kind: reset
- Keep my count -> Count paused — bucket: secondary — kind: cancel
- Yes, start again -> Ready to count — bucket: secondary — kind: reset
- Count again -> Count, pen 1 — bucket: secondary — kind: advance
- My animals -> My Animals — bucket: demoted — kind: advance

IN-FLOW CONTEXTUAL ACTIONS:
- None on this screen.

TRANSITION CONTRACT:
- Entry from: App launch; Done on Summary; Stop for now on Count; Back on My Animals.
- Primary forward path: Start tonight's count -> PG02 Count, pen 1.
- Back / exit path: OS back closes the app.
- Resume / re-entry path: Restored session with a paused count opens Count paused.
- Blocked / error path: None.
- Forbidden transitions: No direct link to Summary except via Carry on counting; no My animals while a count is paused.

INTERRUPTION AND RE-ENTRY:
- Applicable boundary events: SESSION_RESTORED and DEVICE_REBOOT -> Count paused, rebuilt from the saved count. CONNECTION_RESTORED -> backup line changes in Counted tonight.
- Persisted re-entry: Paused card shows the animal and pens done; Carry on counting returns to exactly where he paused (a recount stays a recount); Start again.
- No-silent-reset rule: A paused count is never cleared without the Start again check.

INTERACTION STATE CHART:
```mermaid
stateDiagram-v2
    state "Ready to count" as PG01_A
    state "Count paused" as PG01_B
    state "Counted tonight" as PG01_C
    state "No animals yet" as PG01_D
    state "Start again check" as PG01_E
    state "Exit → PG02 Count" as Exit_PG02
    state "Exit → PG03 Summary" as Exit_PG03
    state "Exit → PG04 My Animals" as Exit_PG04

    [*] --> PG01_A: app opened, no count tonight
    [*] --> PG01_B: SESSION_RESTORED with a paused count
    [*] --> PG01_C: app opened, count saved tonight
    [*] --> PG01_D: app opened, animal list empty
    PG01_A --> Exit_PG02: tap Start tonight's count
    PG01_A --> Exit_PG04: tap My animals
    PG01_B --> Exit_PG02: tap Carry on counting, paused on Count
    PG01_B --> Exit_PG03: tap Carry on counting, paused on Summary
    PG01_B --> PG01_E: tap Start again
    PG01_E --> PG01_A: tap Yes, start again
    PG01_E --> PG01_B: tap Keep my count
    PG01_C --> Exit_PG02: tap Count again
    PG01_C --> Exit_PG04: tap My animals
    PG01_C --> PG01_C: CONNECTION_RESTORED, copy kept safe
    PG01_D --> Exit_PG04: tap Add my animals
    Exit_PG02 --> [*]
    Exit_PG03 --> [*]
    Exit_PG04 --> [*]
```

ACCESSIBLE STATE CHANGES:
- Arrival on Ready to count: focus on the heading; read "Time to count the animals in."
- Arrival on Count paused: announce "You were counting the sheep. 3 of 6 pens done." — focus: Carry on counting.
- Start again check opens: focus moves to the sheet heading; Keep my count returns focus to Start again.
- Backup line changes: polite announcement "Kept safe" — focus: unchanged.

INFERENCE AND SUPERVISION:
- N/A — no inferred state affects this screen.

DATA:
- Today's date (device), animal list (local), tonight's count status and result (local), backup status (Tally Sync).

DATA RANGE AND EDGE CASES:
- Empty / zero data: No animals yet slice.
- Typical data: 6 groups, 49 animals.
- Maximum / dense data: Verdict naming two groups wraps to two lines.
- Long text / overflow: Paused card wraps; never truncated.
- Permission or partial data: N/A.

INTERACTION STATES:
- Start tonight's count / Add my animals: default, focus ring 4px, pressed (darker red), disabled only while opening (label unchanged).
- Carry on counting: default, focus, pressed.
- Start again link: default, focus, pressed.

RESPONSIVE AND HARDENING NOTES:
- Touch target / focus expectations: 64×64pt minimum, 16pt apart, visible 4px focus ring.
- Mobile / tablet / desktop or platform-specific layout constraints: Phone portrait only; centre a 390px frame on larger screens.
- Safe-area, keyboard, remote, or viewport constraints: Respect top and bottom safe areas; actions in the bottom half.
- Offline, slow, duplicate-action, or concurrent-action handling: Works offline; 300ms debounce on all buttons.

VISUAL INDICATORS:
- ✓ green: everyone home, kept safe.
- ! brown-amber: something missing.

LAYOUT REGIONS:
- Header: app name and date.
- Status: sentence and card.
- Action zone: hero or largest button, bottom half.
- Footer: My animals link.

CONTENT:
- Page title: E-I-E-I-Count
- Date line: Thursday 11 December
- Ready sentence: Time to count the animals in.
- Start button: Start tonight's count
- Paused card: You were counting the sheep. 3 of 6 pens done.
- Carry on button: Carry on counting
- Start again link: Start again
- Sheet heading: Start the count again?
- Sheet body: The 3 pens you've done tonight will be cleared.
- Sheet buttons: Keep my count / Yes, start again
- Result heading: 2 ducks were missing
- Result time: Counted at 7:42pm
- Backup line: Saved on your phone. A copy will be kept safe when you have signal. / Kept safe ✓
- Count again button: Count again
- My animals link: My animals
- Empty heading: No animals yet
- Empty body: Tell me which animals you have, and I'll help you count them in.
- Empty button: Add my animals

COPY REQUIREMENTS:
- Button labels: As in CONTENT.
- Error messages: None.
- Empty state: As in CONTENT.
- Confirmation / destructive copy: Start the count again? The 3 pens you've done tonight will be cleared.
- Offline / degraded copy: Saved on your phone. A copy will be kept safe when you have signal.

MOCK DATA:
- Thursday 11 December; paused at Sheep, 3 of 6 pens done; saved result 2 ducks missing at 7:42pm.

FIDELITY:
Mid-fi — real type, colour and layout; Claude Design unless told otherwise.

ACCEPTANCE CRITERIA:
- Each slice shows at most one barn-red button.
- Ready to count reads clearly at arm's length: sentence at least 28px, button at least 72pt tall.
- Count paused shows the animal and pens done, and Carry on counting is the largest control.
- Start again opens a sheet; Keep my count is first and filled.
- No tab bar, menu or settings icon anywhere.
