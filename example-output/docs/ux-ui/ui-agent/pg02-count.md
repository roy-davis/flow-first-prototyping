# PG02 Count

PRODUCT AND DESIGN CONTEXT

E-I-E-I-Count is a phone app that walks Old MacDonald, a 78-year-old farmer with failing eyesight and low tech confidence, through his evening animal head count, one pen at a time. Mobile web prototype at 390×844 portrait. Visual tone: warm, plain and steady, like a farmhouse kitchen. Cream background #FFF8E7, text #1C1A17, barn-red #9E1B14 hero buttons with white text, white cards with 3px #6B6357 borders, green #1D5A2C for "all home" and "kept safe", brown-amber #7A4100 for "missing", blue #1F4E79 for "more than usual". Font: Atkinson Hyperlegible; body 22px, headings 34px, nothing under 20px. Hero buttons full width, 72pt tall; secondary 64pt with border; demoted actions are large underlined links. Touch through gloves: 64×64pt minimum targets with 16pt gaps; no swipes, long-presses or gestures. AAA contrast. Status is always words plus a symbol (✓, !, +), never colour alone. No tab bar, menu, drawer, settings or history. Never use the words sync, session, settings, delete, submit, error or OK.

---

SCREEN CONTEXT

Count is the heart of the app. Mac stands at each pen and answers one question: are they all in? It opens from Home (start, carry on, count again) or from Summary to recount one pen. After the last pen it opens Summary; Stop for now returns Home with everything kept.

---

SCREEN SPECIFICATION — PG02 COUNT

Screen ID: PG02 | Mobile: Critical | Scope: In scope

Primary purpose: Get one number for one animal group.

Primary job: Confirm the pen is full, or count the animals one by one.

User and usage context:
- Primary actor: Mac the Meadow Minder (Old MacDonald).
- State of mind: Eyes on the animals; glances at the phone; wants one tap per pen.
- Physical/device context: Standing at a pen at dusk, gloves on, phone at arm's length, low sun.

Content priority:
- PRIMARY: Animal picture, name and the question with the expected number, or the running number while counting.
- SECONDARY: Pen progress and the way out.
- TERTIARY: None.

Do not render the Content priority wording itself. Treat this section as hierarchy guidance unless exact copy is repeated under CONTENT or COPY REQUIREMENTS. Do not promote PRIMARY, SECONDARY, or TERTIARY phrases into CONTENT.

ANTI-GOALS:
- No list of all pens, no keyboard or number field, no small steppers.
- No swiping between pens.
- No animation he has to wait for between pens.

CORE INTENT AND ACTION HIERARCHY:
- Core intent: Get a number for this pen.
- HERO — dominant action: Yes, all 12 are here (Checking a pen); + (Counting one by one).
- SECONDARY — direct actions: No, let me count them, Back to the pigs, Stop for now (Checking); −, Done counting, Stop for now (Counting).
- DEMOTED — behind disclosure: None.
- LATENT — state-triggered only: Yes, keep 13 and Take one off -> PG02_C.
- Partition treatment: Mode switch within one screen; only the active mode's controls are mounted. More than usual is an inline card.

VIEW SLICES TO RENDER — follow the state-to-view projection; do not create one artboard per behavioral state automatically:

VIEW SLICE 1 — CHECKING A PEN — states: PG02_A
Top bar: labelled "Back to the pigs" at left (hidden on pen 1 and during a recount), labelled "Stop for now" at right, and "Pen 3 of 6" centred beneath (during a recount from Summary: "Counting the ducks again"). Upper half: a 160px friendly duck illustration and the heading "Ducks". The question "Are all 12 ducks in?" at 28px bold. Bottom half: a full-width 72pt barn-red "Yes, all 12 are here", and below it a 64pt bordered "No, let me count them".

VIEW SLICE 2 — COUNTING ONE BY ONE — states: PG02_B
Same top bar and animal heading. The question is replaced by a giant 120px running number ("10") with "of 12 ducks" beneath (or "None counted yet" at 0). Bottom half: a 160pt round barn-red "+" in the thumb zone, a 72pt bordered "−" to its left with clear space between them, and a full-width bordered "Done counting" below. "−" is disabled at 0.

VIEW SLICE 3 — MORE THAN USUAL — states: PG02_C
Within Counting one by one, an inline card with a blue border and "+" symbol appears directly under the running number: "That's 13 ducks." / "You usually have 12. Is there a new one?" with two 64pt buttons, "Yes, keep 13" and "Take one off". The "+" stays visible but the card takes focus.

ACTIONS:
- Yes, all 12 are here -> record 12; next pen, or Summary after the last pen or during a recount — bucket: hero — kind: advance
- No, let me count them -> Counting one by one — bucket: secondary — kind: advance
- Back to the pigs -> previous pen, Checking a pen; not shown during a recount — bucket: secondary — kind: advance
- Stop for now -> Home, Count paused — bucket: secondary — kind: pause
- + -> running number +1 — bucket: hero — kind: advance
- − -> running number −1 — bucket: secondary — kind: advance
- Done counting -> record the running number; next pen, or Summary after the last pen or during a recount — bucket: secondary — kind: advance
- Yes, keep 13 -> close card, keep counting — bucket: latent — kind: recover
- Take one off -> running number −1, close card — bucket: latent — kind: recover

IN-FLOW CONTEXTUAL ACTIONS:
- None. Adding a newcomer from the over-count card is deferred (cut-ledger).

TRANSITION CONTRACT:
- Entry from: Home (Start tonight's count, Carry on counting, Count again) or Summary (Count the ducks again, Count again on a row).
- Primary forward path: Yes, all N are here on each pen -> PG03 Summary after the last pen.
- Back / exit path: Stop for now or OS back -> PG01 Home, Count paused.
- Resume / re-entry path: Carry on counting reopens the same pen in the same mode: Checking a pen, or Counting one by one with the same running number.
- Blocked / error path: More than usual card; − disabled at 0.
- Forbidden transitions: No Cancel or Start again on this screen; no jump to My Animals; in single-pen recount, answering returns to Summary, not the next pen.

INTERRUPTION AND RE-ENTRY:
- Applicable boundary events: APP_BACKGROUNDED and APP_FOREGROUNDED -> same pen, same number. SESSION_RESTORED -> Home, Count paused.
- Persisted re-entry: Every tap is saved; re-entry shows the same pen, mode and number.
- No-silent-reset rule: The running number and answered pens are never reset by leaving.

INTERACTION STATE CHART:
```mermaid
stateDiagram-v2
    state "Checking a pen" as PG02_A
    state "Counting one by one" as PG02_B
    state "More than usual" as PG02_C
    state "Exit → PG03 Summary" as Exit_PG03
    state "Exit → PG01 Home" as Exit_PG01

    [*] --> PG02_A: Count opened at a pen
    [*] --> PG02_B: Count resumed while counting one by one
    PG02_A --> PG02_A: tap Yes all here, more pens, not recounting
    PG02_A --> Exit_PG03: tap Yes all here, last pen or recounting
    PG02_A --> PG02_B: tap No, let me count them
    PG02_A --> PG02_A: tap Back to previous pen, not recounting
    PG02_A --> Exit_PG01: tap Stop for now
    PG02_B --> PG02_B: tap plus
    PG02_B --> PG02_B: tap minus
    PG02_B --> PG02_C: running number passes expected
    PG02_C --> PG02_B: tap Yes, keep the number
    PG02_C --> PG02_B: tap Take one off
    PG02_B --> PG02_A: tap Done counting, more pens, not recounting
    PG02_B --> Exit_PG03: tap Done counting, last pen or recounting
    PG02_B --> Exit_PG01: tap Stop for now
    Exit_PG03 --> [*]
    Exit_PG01 --> [*]
```

ACCESSIBLE STATE CHANGES:
- New pen: announce "Pen 3 of 6. Ducks. Are all 12 ducks in?" — focus: question heading.
- + or −: announce the new number politely — focus: stays on the button tapped.
- More than usual: announce "That's 13 ducks. You usually have 12." — focus: card heading; returns to + after a choice.
- Stop for now: Home announces its paused card ("You were counting the ducks. 2 of 6 pens done.") — focus: Carry on counting.

INFERENCE AND SUPERVISION:
- N/A — no inferred state affects this screen.

DATA:
- Animal list with expected numbers (local); tonight's answers and running number (local, saved on every tap).

DATA RANGE AND EDGE CASES:
- Empty / zero data: Running number 0 shows "None counted yet".
- Typical data: 1–18 per group.
- Maximum / dense data: 199 chickens — number stays on one line.
- Long text / overflow: "Back to the chickens" wraps inside its button, never truncates.
- Permission or partial data: N/A.

INTERACTION STATES:
- Yes, all 12 are here: default, focus, pressed, briefly disabled for 300ms after tap.
- +: default, focus, pressed (darker red, number updates instantly), 300ms debounce.
- −: default, focus, pressed, disabled at 0.
- Done counting, Stop for now, Back: default, focus, pressed.

RESPONSIVE AND HARDENING NOTES:
- Touch target / focus expectations: + is 160pt; others at least 64×64pt with 24pt between + and −.
- Mobile / tablet / desktop or platform-specific layout constraints: Phone portrait; question and number in the top half, controls in the bottom half.
- Safe-area, keyboard, remote, or viewport constraints: No keyboard ever appears.
- Offline, slow, duplicate-action, or concurrent-action handling: Fully offline; debounce protects against glove double taps.

VISUAL INDICATORS:
- + in a blue-bordered card: more than usual.

LAYOUT REGIONS:
- Top bar: Back to [previous animal], Stop for now, Pen n of N.
- Animal: picture and heading.
- Question or counter: question sentence, or running number with caption.
- Action zone: hero and secondary buttons.

CONTENT:
- Progress: Pen 3 of 6
- Progress (recount): Counting the ducks again
- Animal heading: Ducks
- Question: Are all 12 ducks in?
- Hero button: Yes, all 12 are here
- Count button: No, let me count them
- Back button: Back to the pigs
- Pause button: Stop for now
- Counter caption: of 12 ducks
- Zero caption: None counted yet
- Done button: Done counting
- Card heading: That's 13 ducks.
- Card body: You usually have 12. Is there a new one?
- Card buttons: Yes, keep 13 / Take one off

COPY REQUIREMENTS:
- Button labels: Always include the number and animal on the hero.
- Error messages: None; over-count is a question, not an error.
- Empty state: None counted yet.
- Confirmation / destructive copy: None on this screen.
- Offline / degraded copy: None needed.

MOCK DATA:
- Pen 3 of 6: Ducks, expected 12; previous pen Pigs (4); running number 10 in Counting one by one; over-count example 13.

FIDELITY:
Mid-fi — real type, colour and layout; Claude Design unless told otherwise.

ACCEPTANCE CRITERIA:
- The question and the hero button are readable at arm's length (question at least 28px, number 120px).
- Only one mode's controls are visible at a time.
- + is the largest control in Counting one by one; − is clearly separated from it.
- The More than usual card appears only when the number passes the expected number.
- No list, keyboard, slider or swipe affordance appears.
