# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — 16.12.2026

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** |After committing my initial version of Lab 1 for the restaurant table reservation system, I provided Gemini with my `use-case-diagram.puml` and the specification for UC2 Reserve Table, using the review prompt from Step 6. |
| **What I accepted** | (1) Gemini finding 5: the specification had no extension for wrong input — I added 1a (date in the past, or the restaurant is closed), and left out the capacity case because 2a already covers it. (2) Gemini finding 6: step 6 now names the SMS Service, so the link `UC2 -- SMS` of the diagram is visible in the specification. I checked both against the checklist: 1a has a step number, a condition and an ending. |
| **What I rejected, and why** | (1) Removing "Check Table Availability": a guest can check the free tables and leave, so it passes the test "would the actor be happy to stop after it?"; the lecturer's example has the similar "Browse Topics". (2) Extension 3a "guest cancels before submitting": nothing is stored yet, so it is not a state of the system, and it could be confused with the use case "Cancel Reservation". (3) The note on step 6 ("sends" vs "stored"): the example uses the same wording, and the success guarantee says the SMS is stored and will be sent. |

## Lab 2 — 17.12.2026

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | After committing my initial version of Lab 2 for the restaurant table reservation system, I provided Gemini with my *UC2 Reserve Table* specification and the full contents of `docs/2-structure/README.md` with the review prompt from Step 6 of the lab page. |
| **What I accepted** | Gemini found no problems in the classes, the associations, the compositions and the ERD. I accepted one point of its finding about the nouns of the use case: `date` and `time` are not separate attributes, so I added one sentence to "How to read it" saying that `startsAt` holds both.|
| **What I rejected, and why** | (1) Adding a class `SmsMessage` or `Notification`, because `sms_outbox` is in the ERD only: the lab page says that a technical table belongs to the ERD and not to the domain model, and an external system is not a class of the domain; my page already says this in one sentence. The use cases never ask for a notification as a thing the customer talks about. (2) Treating `slot` as a missing class or attribute: it is already expressed by `startsAt` and the derived `/endsAt`, and the page explains it. |

## Lab 3 — 17.12.2026

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | After committing my initial version of Lab 3 for the restaurant table reservation system, I provided Gemini my use case specification, my class diagram and the page `docs/3-behavior/README.md` with the review prompt from Step 9 of the lab page. |
| **What I accepted** | (1) The parameter `note` of `reserve(...)` was in the diagram and in the class diagram but not in the use case: I added "adds an optional note" to step 3 of UC2 in Lab 1. (2) The event names in the state-event table (`at(start)`) differed from the diagram (`at(startsAt)`): I renamed the three column headers, the note under the table and the cell of F1. |
| **What I rejected, and why** | (1) Drawing steps 1–2 and extension 2a in the sequence diagram: a note says where the diagram starts and the table "How it follows the use case" says that they belong to UC1; the lecturer's example does the same. (2) Adding the SMS effects to the cells of the table: the cells say where the state goes, and the effects are on the arrows of the diagram. (3) Three "dangerous combinations" as new findings: `Declined × confirm` and `NoShow × seat` are my F2 and F3, and `Confirmed × cancel` against `Confirmed × seat` is already covered by the cells `Seated × cancel` and `Cancelled × seat` (both reject) and by the rule of F2 that the code checks the current state at the moment of the change. |

## Lab 4 — 18.12.2026

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | After committing my initial version of Lab 4 for the restaurant table reservation system, I gave Gemini my `workspace.dsl`, the decision record, the use case diagram and the sequence diagram with the review prompt from Step 7 of the lab page.  |
| **What I accepted** | Gemini found no problems with the containers, with the names of the persons and of the external system, or with the participants and messages of the sequence diagram. I accepted one point about the decision record: an obvious alternative was missing, a lock inside the Python process (a mutex). I added one sentence to "Alternatives that were rejected": it works only while exactly one API process runs. |
| **What I rejected, and why** | (1) Adding a framework to `Python` in the API: I have not chosen one yet, and the lecturer's example also says only `Python`. (2) Rewriting the labels of the relationships (`Calls`, `... with`, `... through`): they read as sentences and each has its technology, as in the example. (3) Marking `api -> smsService` as async: the sequence diagram (open arrowhead and a note) and the table of containers already say that the messages are stored and sent later, and a changed label would mean exporting both pictures again. (4) Optimistic locking with a `version` column: before the insert there is no row whose version could be checked.  |

## Lab 5 — 18.12.2026

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Asked Gemini for help writing and structuring the Python + SQLite code for UC2 Reserve Table (`src/db.py`, `src/reservations.py`, `src/api.py`), along with the tests (UC2 and TC1–TC6). After running the tests and `curl` commands and committing my changes, then I gave Gemini all my pages, `workspace.dsl`, `src/`, and `tests/` with the Step 9 review prompt to check consistency across the code and models. |
| **What I accepted** | (1) The tests called guest 1 `ANA` and the demo data called her `Maria Hrytsenko`: I renamed the constant to `MARIA` and ran the 22 tests again. (2) Row 7 of my comparison table said "five more operations" but listed six, and the summary said "one more operation": I counted the routes in `api.py` myself, found six, and corrected both places. |
| **What I rejected, and why** | (1) The SMS Service and the Web App as new findings: both are already rows 10 and 11 of my table, with decisions. (2) The missing scheduler in the C4 model: the half about the code is row 9, and Lab 4 gives the time events to the API container on purpose, so there is no difference in the models. |

<!-- Copy the block above for Lab 2, Lab 3, Lab 4 and Lab 5. -->
