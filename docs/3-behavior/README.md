# Lab 3 — Behavior

## Sequence diagram: UC2 Reserve Table

<!-- Replace the title with the number and the name of YOUR main use case — the one you specified in Lab 1. -->

```mermaid
sequenceDiagram
    actor Guest
    participant Web as Web App
    participant API
    participant DB as Database
    participant SMS as SMS Service

    Note over Guest,Web: Available tables displayed (steps 1–2)
    Guest->>Web: reserve(table, time, guests, note)
    Web->>API: POST /reservations
    API->>DB: read the table, its active reservations around the slot and the guest's active reservations
    DB-->>API: rows
    alt the guest has an active reservation at the same time (4a)
        API-->>Web: 409 Conflict, with the existing reservation
        Web-->>Guest: shows the existing reservation
    else the table is taken for the slot (4b)
        API-->>Web: 409 Conflict, with the reason
        Web-->>Guest: shows the reason and the free tables
    else the reservation is allowed
        API->>DB: insert the reservation (Requested) and the SMS for the guest
        DB-->>API: saved
        API-->>Web: 201 Created, with the reservation
        Web-->>Guest: shows the reservation and its status
    end
    Note over API,SMS: later, outside this request
    API-)SMS: send "Request received" to the guest
```

How it follows the use case:

| Use case | In the diagram |
|---|---|
| steps 1–2: the guest enters the date, time and number of guests, the system shows the free tables (and extensions 1a, 2a) | not drawn: the note at the top says where the diagram starts. The free tables are loaded with a separate request (UC1 Check Table Availability) |
| steps 3–4: the guest submits, the system checks | `reserve`, `POST /reservations`, the read from the database |
| extension 4a: the guest already has an active reservation at the same time | the first branch of `alt`: 409 Conflict, with the existing reservation |
| extension 4b: the table has been taken in the meantime | the second branch: 409 Conflict, with the reason |
| steps 5 and 7: store, show | the third branch: insert, 201 Created |
| step 6 and extension 6a: send the SMS, even when it cannot be sent now | the SMS is **stored** with the reservation and **sent later** (the open arrowhead `-)` is an asynchronous message) |

## State machine: Reservation

<!-- Replace SecondClass with the name of YOUR entity with a life cycle. -->

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Requested : reserve / SMS to guest
    Requested --> Confirmed : confirm / SMS to guest
    Requested --> Declined : decline / SMS to guest
    Requested --> Declined : at(startsAt) / SMS to guest
    Requested --> Cancelled : cancel / SMS to guest
    Confirmed --> Cancelled : cancel [before startsAt] / SMS to guest
    Confirmed --> Seated : seat
    Confirmed --> NoShow : at(startsAt + 15 min)
    Seated --> Completed : at(startsAt + 2 h)
    Declined --> [*]
    Cancelled --> [*]
    NoShow --> [*]
    Completed --> [*]
```

The states are the values of the enumeration in the [class diagram](../2-structure/README.md).
A transition reads `trigger [guard] / effect`: a confirmed reservation can be cancelled only before its start time, and the effect is an SMS to the guest. The time events `at(...)` count from the start time of the reservation, not from the moment it entered the state (BR-4 and the 2-hour slot of BR-1).

The first arrow has no guard, on purpose. The checks of the use case (step 4) happen *before* a reservation exists: if they fail, no reservation is created, so there is no state to leave.

A no-show frees the table without any effect: only *Requested*, *Confirmed* and *Seated* are active reservations, so a table with a *NoShow* reservation counts as free again.

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the user gets an error, nothing changes), **ignore** (the same event arrives a second time — a double tap or a retry: nothing changes, no error) or **n/a** (the event cannot occur in this state). 
No cell stays empty.

| State \ Event | confirm | decline | cancel | seat | at(startsAt) | at(startsAt + 15 min) | at(startsAt + 2 h) |
|---|---|---|---|---|---|---|---|
| **Requested** | → Confirmed | → Declined | → Cancelled | reject | → Declined **(F1)** | n/a | n/a |
| **Confirmed** | ignore | reject | → Cancelled, if before the start time; else reject | → Seated | n/a | → NoShow | n/a |
| **Seated** | reject | reject | reject | ignore | n/a | n/a | → Completed |
| **Declined** | reject **(F2)** | ignore | reject | reject | n/a | n/a | n/a |
| **Cancelled** | reject | reject | ignore | reject | n/a | n/a | n/a |
| **NoShow** | reject | reject | reject | reject **(F3)** | n/a | n/a | n/a |
| **Completed** | reject | reject | reject | reject | n/a | n/a | n/a |

*n/a:* each timer runs in one state only: `at(startsAt)` while the reservation is *Requested*, `at(startsAt + 15 min)` while it is *Confirmed*, `at(startsAt + 2 h)` while it is *Seated*.

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | Requested × at(startsAt) | The first diagram had no arrow here. A request that the host never decides would stay *Requested* forever, even after the evening it was for, and the guest would never learn that nothing was arranged. | New transition **Requested → Declined : at(startsAt) / SMS to guest**. A request that is not decided before its start time is declined automatically. |
| **F2** | Declined × confirm | The host may look at a list that is a few minutes old and confirm a request that the timeout has just declined. | **Reject**, with the message "'confirm' is not allowed when the reservation is Declined". The code must check the current state at the moment of the change, not the state the host saw. |
| **F3** | NoShow × seat | A guest comes 20 minutes late. The reservation is already *NoShow*, and the table may belong to somebody else by now. | **Reject.** The host makes a new reservation for the guest. A late guest is never seated from a *NoShow* reservation. |

## Tests that follow from the model (optional now — you automate at least one in Lab 5)

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | reserve, confirm, seat, time passes to the end of the slot | Completed | the main path |
| TC2 | reserve, confirm, cancel before the start time | Cancelled; the table is free again | a transition with a guard |
| TC3 | reserve, confirm, the start time has passed, cancel | the cancel is rejected; the reservation stays Confirmed | the guard `[before startsAt]` |
| TC4 | reserve, the start time passes without an answer | Declined | F1 |
| TC5 | reserve, the start time passes, confirm | the confirm is rejected; the reservation stays Declined | F2 |
| TC6 | reserve, confirm, start + 15 min passes, seat | the seat is rejected; the reservation stays NoShow | F3 |
