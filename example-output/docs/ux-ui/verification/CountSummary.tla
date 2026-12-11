---------------------------- MODULE CountSummary ----------------------------
(***************************************************************************)
(* E-I-E-I-Count: the evening count as a formal state machine.             *)
(*                                                                         *)
(* Covers Home (PG01), Count (PG02) and Summary (PG03). My Animals (PG04)   *)
(* is abstracted to "the animal list changed". Each action names the       *)
(* page-chart edge it implements (docs/ux-ui/statecharts/pages/).          *)
(*                                                                         *)
(* The charts write guards as prose ("more pens", "last pen", "all pens    *)
(* answered"). Here they are made explicit, as literally as the source     *)
(* allows. Fixed = FALSE models the charts as written; Fixed = TRUE        *)
(* applies the repairs proposed in verification.md.                        *)
(*                                                                         *)
(* Abstractions: the animal list is never empty (PG01_D and PG04_B are     *)
(* out of scope); backup is a single "kept safe" step; counts are bounded  *)
(* at expected + 2 per pen.                                                *)
(***************************************************************************)
EXTENDS Integers, Sequences

CONSTANTS Expected,   \* expected number per pen, in walking order
          Fixed       \* TRUE = apply proposed chart repairs

N           == Len(Expected)
Pens        == 1..N
NotAnswered == -1
Top         == CHOOSE m \in {Expected[p] : p \in Pens} : \A q \in Pens : Expected[q] <= m
MaxRun(p)   == Expected[p] + 2
Fresh       == [p \in Pens |-> NotAnswered]

HomeViews    == {"PG01_A", "PG01_B", "PG01_C", "PG01_E"}
CountViews   == {"PG02_A", "PG02_B", "PG02_C"}
SummaryViews == {"PG03_A", "PG03_B", "PG03_C", "PG03_D"}
AnimalViews  == {"PG04_A"}
Views        == HomeViews \cup CountViews \cup SummaryViews \cup AnimalViews

VARIABLES
  screen,      \* "Home" | "Count" | "Summary" | "Animals"
  view,        \* page-chart state alias
  status,      \* Evening count object (data/states.md): NotStarted, InProgress, Paused, AllAnswered, Saved
  pen,         \* current pen on Count
  running,     \* running number while counting one by one
  answers,     \* recorded number per pen, NotAnswered if none
  recounting,  \* ghost: Count was entered from Summary to recount one pen
  recountPen,  \* ghost: which pen
  pausedView,  \* where Mac was when the count was paused: a Count alias or "Summary"
  listVersion  \* bumps when the animal list changes

vars == <<screen, view, status, pen, running, answers, recounting, recountPen, pausedView, listVersion>>

AllAnswered(a) == \A p \in Pens : a[p] # NotAnswered
Matches(a)     == \A p \in Pens : a[p] = Expected[p]
Verdict(a)     == IF Matches(a) THEN "PG03_A" ELSE "PG03_B"

TypeOK ==
  /\ screen \in {"Home", "Count", "Summary", "Animals"}
  /\ view \in Views
  /\ status \in {"NotStarted", "InProgress", "Paused", "AllAnswered", "Saved"}
  /\ pen \in Pens
  /\ running \in 0..(Top + 2)
  /\ answers \in [Pens -> {NotAnswered} \cup 0..(Top + 2)]
  /\ recounting \in BOOLEAN
  /\ recountPen \in 0..N
  /\ pausedView \in {"none", "Summary"} \cup CountViews
  /\ listVersion \in 0..1

Init ==
  /\ screen = "Home" /\ view = "PG01_A" /\ status = "NotStarted"
  /\ pen = 1 /\ running = 0 /\ answers = Fresh
  /\ recounting = FALSE /\ recountPen = 0 /\ pausedView = "none" /\ listVersion = 0

\* After a pen's number is recorded: next pen, or Summary.
\* Chart guard: "more pens" vs "last pen" (ST-PG02). The chart has no recount guard.
Advance(a) ==
  IF pen = N \/ (Fixed /\ recounting)
  THEN /\ screen' = "Summary" /\ view' = Verdict(a) /\ status' = "AllAnswered"
       /\ recounting' = FALSE /\ pen' = pen
  ELSE /\ screen' = "Count" /\ view' = "PG02_A" /\ pen' = pen + 1
       /\ UNCHANGED <<status, recounting>>

---------------------------------------------------------------------------
\* PG01 Home

\* PG01_A --> Exit_PG02: tap Start tonight's count (US01)
HomeStart ==
  /\ view = "PG01_A"
  /\ screen' = "Count" /\ view' = "PG02_A" /\ status' = "InProgress"
  /\ pen' = 1 /\ running' = 0 /\ answers' = Fresh /\ recounting' = FALSE
  /\ UNCHANGED <<recountPen, pausedView, listVersion>>

\* PG01_C --> Exit_PG02: tap Count again (US01)
HomeCountAgain ==
  /\ view = "PG01_C"
  /\ screen' = "Count" /\ view' = "PG02_A" /\ status' = "InProgress"
  /\ pen' = 1 /\ running' = 0 /\ answers' = Fresh /\ recounting' = FALSE
  /\ UNCHANGED <<recountPen, pausedView, listVersion>>

\* PG01_A / PG01_C --> Exit_PG04: tap My animals (US06)
HomeMyAnimals ==
  /\ view \in {"PG01_A", "PG01_C"}
  /\ screen' = "Animals" /\ view' = "PG04_A"
  /\ UNCHANGED <<status, pen, running, answers, recounting, recountPen, pausedView, listVersion>>

\* PG04: add or take off animals (US06, US07), abstracted
AnimalsEdit ==
  /\ view = "PG04_A"
  /\ listVersion' = 1 - listVersion
  /\ UNCHANGED <<screen, view, status, pen, running, answers, recounting, recountPen, pausedView>>

\* PG04_A --> Exit_PG01: tap Back (US06)
AnimalsBack ==
  /\ view = "PG04_A"
  /\ screen' = "Home" /\ view' = IF status = "Saved" THEN "PG01_C" ELSE "PG01_A"
  /\ UNCHANGED <<status, pen, running, answers, recounting, recountPen, pausedView, listVersion>>

\* PG01_B --> Exit_PG02 "tap Carry on counting, pens left"
\* PG01_B --> Exit_PG03 "tap Carry on counting, all pens answered"   (US05)
\* As charted: the guard reads the answers, and Count is always entered at PG02_A
\* ("[*] --> PG02_A: Count opened at a pen").
HomeCarryOn ==
  /\ view = "PG01_B"
  /\ LET toSummary == IF Fixed THEN pausedView = "Summary" ELSE AllAnswered(answers)
     IN IF toSummary
        THEN /\ screen' = "Summary" /\ view' = Verdict(answers) /\ status' = "AllAnswered"
        ELSE /\ screen' = "Count" /\ status' = "InProgress"
             /\ view' = IF Fixed THEN pausedView ELSE "PG02_A"
  /\ UNCHANGED <<pen, running, answers, recounting, recountPen, pausedView, listVersion>>

\* PG01_B --> PG01_E: tap Start again (US05, reset)
HomeStartAgain ==
  /\ view = "PG01_B"
  /\ view' = "PG01_E"
  /\ UNCHANGED <<screen, status, pen, running, answers, recounting, recountPen, pausedView, listVersion>>

\* PG01_E --> PG01_A: tap Yes, start again (US05, reset)
StartAgainYes ==
  /\ view = "PG01_E"
  /\ view' = "PG01_A" /\ status' = "NotStarted"
  /\ pen' = 1 /\ running' = 0 /\ answers' = Fresh /\ recounting' = FALSE /\ pausedView' = "none"
  /\ UNCHANGED <<screen, recountPen, listVersion>>

\* PG01_E --> PG01_B: tap Keep my count (US05, cancel)
StartAgainKeep ==
  /\ view = "PG01_E"
  /\ view' = "PG01_B"
  /\ UNCHANGED <<screen, status, pen, running, answers, recounting, recountPen, pausedView, listVersion>>

---------------------------------------------------------------------------
\* PG02 Count

\* PG02_A --> PG02_A / Exit_PG03: tap Yes all here, more pens / last pen (US02)
CountYesAllHere ==
  /\ view = "PG02_A"
  /\ LET a == [answers EXCEPT ![pen] = Expected[pen]]
     IN /\ answers' = a /\ running' = 0 /\ Advance(a)
  /\ UNCHANGED <<recountPen, pausedView, listVersion>>

\* PG02_A --> PG02_B: tap No, let me count them (US02). FL02 step 3: starts at 0.
CountOneByOne ==
  /\ view = "PG02_A"
  /\ view' = "PG02_B" /\ running' = 0
  /\ UNCHANGED <<screen, status, pen, answers, recounting, recountPen, pausedView, listVersion>>

\* PG02_A --> PG02_A: tap Back to previous pen (US02). Hidden on pen 1.
CountBack ==
  /\ view = "PG02_A" /\ pen > 1
  /\ Fixed => ~recounting
  /\ pen' = pen - 1
  /\ UNCHANGED <<screen, view, status, running, answers, recounting, recountPen, pausedView, listVersion>>

\* PG02_A / PG02_B --> Exit_PG01: tap Stop for now (US05, pause)
CountStop ==
  /\ view \in {"PG02_A", "PG02_B"}
  /\ screen' = "Home" /\ view' = "PG01_B" /\ status' = "Paused" /\ pausedView' = view
  /\ UNCHANGED <<pen, running, answers, recounting, recountPen, listVersion>>

\* Boundary: APP_BACKGROUNDED then SESSION_RESTORED lands on PG01_B (ST-PG01)
CountAppLeft ==
  /\ view \in CountViews
  /\ screen' = "Home" /\ view' = "PG01_B" /\ status' = "Paused"
  /\ pausedView' = IF view = "PG02_C" THEN "PG02_B" ELSE view
  /\ UNCHANGED <<pen, running, answers, recounting, recountPen, listVersion>>

\* PG02_B --> PG02_B: tap plus (US02), folded with
\* PG02_B --> PG02_C: running number passes expected (system), read as "crosses"
CountPlus ==
  /\ view = "PG02_B" /\ running < MaxRun(pen)
  /\ running' = running + 1
  /\ view' = IF running + 1 = Expected[pen] + 1 THEN "PG02_C" ELSE "PG02_B"
  /\ UNCHANGED <<screen, status, pen, answers, recounting, recountPen, pausedView, listVersion>>

\* PG02_B --> PG02_B: tap minus (US02). Disabled at 0.
CountMinus ==
  /\ view = "PG02_B" /\ running > 0
  /\ running' = running - 1
  /\ UNCHANGED <<screen, view, status, pen, answers, recounting, recountPen, pausedView, listVersion>>

\* PG02_C --> PG02_B: tap Yes, keep the number (US02, recover)
CountKeep ==
  /\ view = "PG02_C"
  /\ view' = "PG02_B"
  /\ UNCHANGED <<screen, status, pen, running, answers, recounting, recountPen, pausedView, listVersion>>

\* PG02_C --> PG02_B: tap Take one off (US02, recover)
CountTakeOneOff ==
  /\ view = "PG02_C"
  /\ view' = "PG02_B" /\ running' = running - 1
  /\ UNCHANGED <<screen, status, pen, answers, recounting, recountPen, pausedView, listVersion>>

\* PG02_B --> PG02_A / Exit_PG03: tap Done counting, more pens / last pen (US02)
CountDone ==
  /\ view = "PG02_B"
  /\ LET a == [answers EXCEPT ![pen] = running]
     IN /\ answers' = a /\ running' = 0 /\ Advance(a)
  /\ UNCHANGED <<recountPen, pausedView, listVersion>>

---------------------------------------------------------------------------
\* PG03 Summary

\* PG03_A / PG03_B --> PG03_C: tap Save (US04)
SummarySave ==
  /\ view \in {"PG03_A", "PG03_B"}
  /\ view' = "PG03_C" /\ status' = "Saved"
  /\ UNCHANGED <<screen, pen, running, answers, recounting, recountPen, pausedView, listVersion>>

\* PG03_B --> Exit_PG02: tap Count the ducks again (US03)
\* PG03_A --> Exit_PG02: tap Count again on a group row (US03)
SummaryRecount ==
  /\ view \in {"PG03_A", "PG03_B"}
  /\ \E p \in Pens :
       /\ view = "PG03_A" \/ answers[p] # Expected[p]
       /\ screen' = "Count" /\ view' = "PG02_A" /\ status' = "InProgress"
       /\ pen' = p /\ running' = 0 /\ recounting' = TRUE /\ recountPen' = p
  /\ UNCHANGED <<answers, pausedView, listVersion>>

\* PG03_C --> PG03_D: copy kept safe (system, Tally Sync)
SummaryKeptSafe ==
  /\ view = "PG03_C"
  /\ view' = "PG03_D"
  /\ UNCHANGED <<screen, status, pen, running, answers, recounting, recountPen, pausedView, listVersion>>

\* PG03_C / PG03_D --> Exit_PG01: tap Done (US04)
SummaryDone ==
  /\ view \in {"PG03_C", "PG03_D"}
  /\ screen' = "Home" /\ view' = "PG01_C"
  /\ UNCHANGED <<status, pen, running, answers, recounting, recountPen, pausedView, listVersion>>

\* Boundary: APP_BACKGROUNDED before saving; re-entry via PG01_B (ST-PG03 coverage notes)
SummaryAppLeft ==
  /\ view \in {"PG03_A", "PG03_B"}
  /\ screen' = "Home" /\ view' = "PG01_B" /\ status' = "Paused" /\ pausedView' = "Summary"
  /\ UNCHANGED <<pen, running, answers, recounting, recountPen, listVersion>>

---------------------------------------------------------------------------

Next ==
  \/ HomeStart \/ HomeCountAgain \/ HomeMyAnimals \/ AnimalsEdit \/ AnimalsBack
  \/ HomeCarryOn \/ HomeStartAgain \/ StartAgainYes \/ StartAgainKeep
  \/ CountYesAllHere \/ CountOneByOne \/ CountBack \/ CountStop \/ CountAppLeft
  \/ CountPlus \/ CountMinus \/ CountKeep \/ CountTakeOneOff \/ CountDone
  \/ SummarySave \/ SummaryRecount \/ SummaryKeptSafe \/ SummaryDone \/ SummaryAppLeft

Spec == Init /\ [][Next]_vars

---------------------------------------------------------------------------
\* Properties, each traced to the artifact that promises it.

\* Count design (count.md): minus is disabled at 0.
RunningNeverNegative == running >= 0

\* FL02 step 9 / FL03: Summary only ever shows a complete count.
SummaryOnlyWhenComplete == screen = "Summary" => AllAnswered(answers)

\* FL03 and sitemap notes: a recount from Summary counts that one pen, then returns.
RecountStaysOnOnePen == (recounting /\ screen = "Count") => pen = recountPen

\* Sitemap notes and US07: the animal list cannot change mid-count.
ListFrozenDuringCount ==
  [][listVersion' # listVersion => status \in {"NotStarted", "Saved"}]_vars

\* US05, FL05 and design.md: tonight's answers are only cleared through the Start again check.
NoSilentReset ==
  [][(status \in {"InProgress", "Paused", "AllAnswered"} /\ answers # Fresh /\ answers' = Fresh)
       => view = "PG01_E"]_vars

\* US05 acceptance criteria: carrying on returns to the same pen, mode and running number.
ResumeRestoresPlace ==
  [][(view = "PG01_B" /\ screen' # "Home")
       => IF pausedView = "Summary"
          THEN screen' = "Summary"
          ELSE /\ view' = pausedView /\ pen' = pen /\ running' = running]_vars
=============================================================================
