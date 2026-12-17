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

## Lab 2 — TODO: 17.12.2026

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | After committing my initial version of Lab 2 for the restaurant table reservation system, I provided Gemini with my *UC2 Reserve Table* specification and the full contents of `docs/2-structure/README.md` with the review prompt from Step 6 of the lab page. |
| **What I accepted** | Gemini found no problems in the classes, the associations, the compositions and the ERD. I accepted one point of its finding about the nouns of the use case: `date` and `time` are not separate attributes, so I added one sentence to "How to read it" saying that `startsAt` holds both.|
| **What I rejected, and why** | (1) Adding a class `SmsMessage` or `Notification`, because `sms_outbox` is in the ERD only: the lab page says that a technical table belongs to the ERD and not to the domain model, and an external system is not a class of the domain; my page already says this in one sentence. The use cases never ask for a notification as a thing the customer talks about. (2) Treating `slot` as a missing class or attribute: it is already expressed by `startsAt` and the derived `/endsAt`, and the page explains it. |

## Lab 3 — TODO: date

| | |
|---|---|
| **Tool** | _TODO: e.g. Claude, ChatGPT, Gemini, Copilot_ |
| **What I asked** | _TODO: which files you gave it, and the prompt or a summary of it. Your own version was committed first._ |
| **What I accepted** | _TODO: which findings, and how you checked them — e.g. against the checklist of the lab, or by rendering the diagram again_ |
| **What I rejected, and why** | _TODO: at least one thing — an answer of an AI is a suggestion, not a fact_ |
<!-- Copy the block above for Lab 2, Lab 3, Lab 4 and Lab 5. -->
