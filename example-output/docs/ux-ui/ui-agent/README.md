# UI Agent Handoff

> File: docs/ux-ui/ui-agent/README.md
> Generated from docs/ux-ui/design.md, docs/ux-ui/screens/*.md, and docs/ux-ui/prepare-brief.md.

## Product and Design Context

E-I-E-I-Count helps Old MacDonald, a 78-year-old farmer with failing eyesight and low tech confidence, count his animals back in every evening. It asks about one pen at a time ("Are all 12 ducks in?"), tells him plainly whether everyone is home, and saves the count. Target: a phone-portrait mobile web prototype at 390×844.

Visual tone is warm, plain and steady, like a farmhouse kitchen. Cream #FFF8E7 background, #1C1A17 text, barn-red #9E1B14 hero buttons, white cards with 3px #6B6357 borders. Status colours always come with a word and a symbol: green #1D5A2C ✓ (all home, kept safe), brown-amber #7A4100 ! (missing), blue #1F4E79 + (more than usual). Typeface Atkinson Hyperlegible: body 22px, headings 34px, count number 120px, nothing under 20px. AAA contrast.

Cross-screen decisions: a linear path (Home → Count → Summary → Home) plus one side trip (Home → My Animals → Home). Labelled back buttons, no tab bar, menu, drawer, settings or history. One barn-red hero per view slice, 72pt tall; secondary buttons 64pt with a border; demoted actions as large underlined links. Touch through gloves: 64×64pt targets, 16pt gaps, 300ms debounce, no gestures. Every tap is saved; interruptions never reset a count. Offline is normal, and backup status is one reassuring line.

## Generation Rules
- Follow docs/ux-ui/design.md for colour, type, spacing and controls. Do not use a component library's default sizes.
- One column, actions in the bottom half, works at 200% OS text size.
- Never use the words sync, session, settings, delete, submit, error or OK.
- Never use red for missing animals or destructive confirmations. Never show colour without a word and a symbol.
- No spinners, toasts that vanish, swipes, long-presses, keyboards or icon-only buttons.
- Treat statecharts as behavioral possibility and screen projections as visual hierarchy. Never render the full graph, expose inactive recovery controls, or create one screen per state by default.
- Keep exactly one core intent and at most one dominant action in each view slice. Apply the projection's progressive disclosure, partitioning, guarded action, and density decisions.
- Do not render instruction fields as visible UI text. `User and usage context`, `Content priority`, `ANTI-GOALS`, data ranges, hardening notes, layout regions, and acceptance criteria are guidance. Quotation marks inside guidance do not make text visible copy. Literal visible text comes only from `CONTENT`, `COPY REQUIREMENTS`, explicit button/label/message entries, or copy labelled as title/body/button/label/message inside a state description.

## Screens

| ID | Screen | UI-agent file | View slices to render | Notes |
|---|---|---|---|---|
| PG01 | Home | docs/ux-ui/ui-agent/pg01-home.md | Ready to count; Count paused; Counted tonight; No animals yet; Start again check | Entry screen |
| PG02 | Count | docs/ux-ui/ui-agent/pg02-count.md | Checking a pen; Counting one by one; More than usual | Mode switch on one screen |
| PG03 | Summary | docs/ux-ui/ui-agent/pg03-summary.md | All home; Some missing; Saved | Saved covers waiting and kept safe |
| PG04 | My Animals | docs/ux-ui/ui-agent/pg04-my-animals.md | Animal list; No animals yet; Adding animals; One fewer check | Sheets, not screens |

State coverage tracker: docs/ux-ui/screens/page-state-design-links.csv

## Shared Mock Data

- Today: Thursday 11 December. Count saved at 7:42pm.
- Animal list in walking order: Cows 6, Pigs 4, Ducks 12, Sheep 18, Chickens 8, Horses 1 (49 animals).
- Missing scenario: Ducks 10 of 12, all others full.
- Paused scenario: on Sheep (pen 4 of 6), 3 pens done, 11 counted so far.
- New arrival: 1 cow → Cows: now 7.

## Shared Navigation

- Home → Count: Start tonight's count, Carry on counting, Count again.
- Home → Summary: Carry on counting when every pen was already answered.
- Home → My Animals: My animals, or Add my animals when the list is empty. Hidden while a count is paused.
- Count → Summary: answering the last pen. Count → Home: Stop for now or OS back (pause; nothing lost, never confirmed).
- Summary → Count: Count the ducks again, or Count again on a row (that pen only, then back to Summary). Summary → Home: Done, after saving.
- My Animals → Home: Back.
- Sheets (Start again check, Adding animals, One fewer check) close only by their labelled buttons; tapping the scrim does nothing.
- Destructive or reset confirmations put the safe choice first and filled (Keep my count, Keep them), with the change outlined second.

## Acceptance

- All four screens and every listed view slice render with the shared mock data.
- The evening count completes end to end: Home → six pens → Summary → Save → Done → Home showing tonight's result.
- No view slice shows more than one barn-red button.
- No text under 20px; every tap target at least 64×64pt.
- No tab bar, menu, settings, history or swipe affordance appears anywhere.

## Source Files
- docs/ux-ui/design.md
- docs/ux-ui/statecharts/application.md
- docs/ux-ui/statecharts/pages/
- docs/ux-ui/screen-projections/
- docs/ux-ui/screens/inventory.md
- docs/ux-ui/screens/page-state-design-links.csv
- docs/ux-ui/prepare-brief.md
