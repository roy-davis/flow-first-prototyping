# PG04 My Animals

PRODUCT AND DESIGN CONTEXT

E-I-E-I-Count is a phone app that walks Old MacDonald, a 78-year-old farmer with failing eyesight and low tech confidence, through his evening animal head count, one pen at a time. Mobile web prototype at 390×844 portrait. Visual tone: warm, plain and steady, like a farmhouse kitchen. Cream background #FFF8E7, text #1C1A17, barn-red #9E1B14 hero buttons with white text, white cards with 3px #6B6357 borders, green #1D5A2C for "all home" and "kept safe", brown-amber #7A4100 for "missing", blue #1F4E79 for "more than usual". Font: Atkinson Hyperlegible; body 22px, headings 34px, nothing under 20px. Hero buttons full width, 72pt tall; secondary 64pt with border; demoted actions are large underlined links. Touch through gloves: 64×64pt minimum targets with 16pt gaps; no swipes, long-presses or gestures. AAA contrast. Status is always words plus a symbol (✓, !, +), never colour alone. No tab bar, menu, drawer, settings or history. Never use the words sync, session, settings, delete, submit, error or OK.

---

SCREEN CONTEXT

My Animals keeps the expected numbers matching the yard. It is reached from Home ("My animals", or "Add my animals" when the list is empty) and returns to Home with Back. It is not offered while a count is paused.

---

SCREEN SPECIFICATION — PG04 MY ANIMALS

Screen ID: PG04 | Mobile: Critical | Scope: In scope

Primary purpose: Keep the expected numbers matching the yard.

Primary job: Add a new arrival; occasionally take one off.

User and usage context:
- Primary actor: Mac the Meadow Minder (Old MacDonald), sometimes with his granddaughter the first time.
- State of mind: Pleased (new calf) or sad (an animal has died); either way, wants it done simply.
- Physical/device context: Kitchen or barn, daylight, may have his glasses on.

Content priority:
- PRIMARY: The list of groups and numbers, and Add animals.
- SECONDARY: Confirmation line after a change.
- TERTIARY: One fewer links, Back.

Do not render the Content priority wording itself. Treat this section as hierarchy guidance unless exact copy is repeated under CONTENT or COPY REQUIREMENTS. Do not promote PRIMARY, SECONDARY, or TERTIARY phrases into CONTENT.

ANTI-GOALS:
- No typing, swipe-to-delete, edit mode or reorder handles.
- No red delete buttons or the word "delete".
- No animal types beyond the seven presets.

CORE INTENT AND ACTION HIERARCHY:
- Core intent: Make the list match the yard by adding animals.
- HERO — dominant action: Add animals (list); Add your first animals (empty); Add 1 cow (sheet).
- SECONDARY — direct actions: None.
- DEMOTED — behind disclosure: One fewer -> underlined link on each row; Back -> labelled top-left button; Not now -> underlined link in the add sheet; Keep them and Yes, 1 fewer cow -> inside the One fewer check sheet.
- LATENT — state-triggered only: "Pick an animal first" prompt -> PG04_D.
- Partition treatment: Bottom sheets for adding and for one fewer.

VIEW SLICES TO RENDER — follow the state-to-view projection; do not create one artboard per behavioral state automatically:

VIEW SLICE 1 — ANIMAL LIST — states: PG04_A
Labelled "Back" top left. Heading "My animals" with "49 animals" beneath. Six 88pt rows in walking order: 96px picture, "Cows — 6" at 24px bold, and a quiet underlined "One fewer" at the right. After a change, a green-bordered line under the heading: "Cows: now 7 ✓". Full-width barn-red "Add animals" below the list.

VIEW SLICE 2 — NO ANIMALS YET — states: PG04_B
"Back" top left. Empty-field illustration, heading "No animals yet", body "Tell me which animals you have, and I'll help you count them in.", barn-red "Add your first animals".

VIEW SLICE 3 — ADDING ANIMALS — states: PG04_C, PG04_D
Bottom sheet, 80% height. Heading "Which animal?". A two-column grid of seven 140pt picture tiles with names (Cows, Pigs, Ducks, Sheep, Chickens, Horses, Goats); the chosen tile gets a 4px barn-red border and a ✓. "How many more?" with a 72pt "−", the number at 48px, and a 72pt "+". The barn-red button spells out the result: "Add 1 cow". Underlined "Not now" below. In PG04_D, a plain prompt with "!" appears above the tiles: "Pick an animal first"; the chosen number is kept.

VIEW SLICE 4 — ONE FEWER CHECK — states: PG04_E
Bottom sheet over the list. Cow picture, heading "Take 1 cow off your list?", body "You'll have 5 cows." A filled barn-red "Keep them" first, then a dark-outlined "Yes, 1 fewer cow". For the last animal of a group: "Take the last horse off your list?" / "Horses won't be counted any more."

ACTIONS:
- Add animals -> Adding animals sheet — bucket: hero — kind: advance
- Add your first animals -> Adding animals sheet — bucket: hero — kind: advance
- Add 1 cow -> list updated, "Cows: now 7" — bucket: hero — kind: advance
- Pick an animal tile (from the prompt) -> Adding animals — bucket: latent — kind: recover
- Not now -> close sheet, no change — bucket: demoted — kind: cancel
- One fewer -> One fewer check — bucket: demoted — kind: destroy
- Yes, 1 fewer cow -> list updated, "Cows: now 5" — bucket: demoted — kind: destroy
- Keep them -> close sheet, no change — bucket: demoted — kind: cancel
- Back -> Home — bucket: demoted — kind: advance

IN-FLOW CONTEXTUAL ACTIONS:
- None.

TRANSITION CONTRACT:
- Entry from: Home (My animals, or Add my animals).
- Primary forward path: Add animals -> pick -> Add 1 cow -> list with confirmation.
- Back / exit path: Back -> PG01 Home.
- Resume / re-entry path: N/A — an unsaved sheet is discarded on leaving.
- Blocked / error path: Pick an animal first prompt.
- Forbidden transitions: No route to Count or Summary.

INTERRUPTION AND RE-ENTRY:
- Applicable boundary events: APP_BACKGROUNDED with a sheet open -> sheet discarded, list unchanged.
- Persisted re-entry: N/A.
- No-silent-reset rule: Saved list changes are never undone by leaving.

INTERACTION STATE CHART:
```mermaid
stateDiagram-v2
    state "Animal list" as PG04_A
    state "No animals yet" as PG04_B
    state "Adding animals" as PG04_C
    state "Pick an animal first" as PG04_D
    state "One fewer check" as PG04_E
    state "Exit → PG01 Home" as Exit_PG01

    [*] --> PG04_A: opened, list has animals
    [*] --> PG04_B: opened, list empty
    PG04_A --> PG04_C: tap Add animals
    PG04_B --> PG04_C: tap Add your first animals
    PG04_C --> PG04_A: tap Add 1 cow
    PG04_C --> PG04_D: tap Add with no animal picked
    PG04_D --> PG04_C: tap an animal picture
    PG04_C --> PG04_A: tap Not now, list has animals
    PG04_C --> PG04_B: tap Not now, list empty
    PG04_A --> PG04_E: tap One fewer on a row
    PG04_E --> PG04_A: tap Yes, 1 fewer cow
    PG04_E --> PG04_A: tap Keep them
    PG04_E --> PG04_B: tap Yes, last animal of last group
    PG04_A --> Exit_PG01: tap Back
    PG04_B --> Exit_PG01: tap Back
    Exit_PG01 --> [*]
```

ACCESSIBLE STATE CHANGES:
- Sheet opens: focus moves to the sheet heading.
- Pick an animal first: announce the prompt — focus: first tile.
- Change saved: announce "Cows: now 7" — focus: the changed row.
- One fewer check closes: focus returns to the row's One fewer link.

INFERENCE AND SUPERVISION:
- N/A — no inferred state affects this screen.

DATA:
- Animal list in walking order (local); seven preset animal types with pictures.

DATA RANGE AND EDGE CASES:
- Empty / zero data: No animals yet slice.
- Typical data: 6 groups.
- Maximum / dense data: 7 groups (all presets); 199 in one group.
- Long text / overflow: "Chickens — 199" stays on one line; names wrap if text size is 200%.
- Permission or partial data: N/A.

INTERACTION STATES:
- Tiles: default, focus, selected (4px border and ✓), pressed.
- Number − and +: default, focus, pressed, disabled at 1 and 199.
- Add 1 cow: default, focus, pressed, disabled after tap.
- One fewer, Not now, Back: default, focus, pressed.

RESPONSIVE AND HARDENING NOTES:
- Touch target / focus expectations: Tiles 140pt; row links 64pt hit area.
- Mobile / tablet / desktop or platform-specific layout constraints: Phone portrait; sheets slide from the bottom without required animation.
- Safe-area, keyboard, remote, or viewport constraints: No keyboard.
- Offline, slow, duplicate-action, or concurrent-action handling: Local; duplicate add taps ignored.

VISUAL INDICATORS:
- ✓ on a tile: chosen.
- ✓ green line: change saved.
- ! prompt: pick an animal first.

LAYOUT REGIONS:
- Top bar: Back.
- Heading: title and total.
- Confirmation line.
- List.
- Action zone: Add animals.

CONTENT:
- Page title: My animals
- Total: 49 animals
- Row: Cows — 6
- Row link: One fewer
- Add button: Add animals
- Sheet heading: Which animal?
- Tiles: Cows, Pigs, Ducks, Sheep, Chickens, Horses, Goats
- Number label: How many more?
- Sheet button: Add 1 cow
- Prompt: Pick an animal first
- Sheet link: Not now
- Confirmation: Cows: now 7 ✓
- Check heading: Take 1 cow off your list?
- Check body: You'll have 5 cows.
- Last-animal heading: Take the last horse off your list?
- Last-animal body: Horses won't be counted any more.
- Check buttons: Keep them / Yes, 1 fewer cow
- Empty heading: No animals yet
- Empty body: Tell me which animals you have, and I'll help you count them in.
- Empty button: Add your first animals
- Back: Back

COPY REQUIREMENTS:
- Button labels: The add button always names the number and animal.
- Error messages: Pick an animal first
- Empty state: As in CONTENT.
- Confirmation / destructive copy: Take 1 cow off your list? You'll have 5 cows.
- Offline / degraded copy: None needed.

MOCK DATA:
- Cows 6, Pigs 4, Ducks 12, Sheep 18, Chickens 8, Horses 1 (49). Adding 1 cow -> 7.

FIDELITY:
Mid-fi — real type, colour and layout; Claude Design unless told otherwise.

ACCEPTANCE CRITERIA:
- One barn-red button visible per slice.
- One fewer is visibly quieter than Add animals and never red.
- The add button label changes as the animal and number change.
- No text field appears anywhere on the screen.
