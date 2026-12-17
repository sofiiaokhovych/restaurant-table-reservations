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

    Note over Guest,Web: the free tables for the chosen date, time and number of guests are on the screen (steps 1–2)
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

## State machine: SecondClass

<!-- Replace SecondClass with the name of YOUR entity with a life cycle. -->

```mermaid
stateDiagram-v2
    direction LR
    [*] --> StateOne : create
    StateOne --> StateTwo : eventOne [guard] / effect
    StateOne --> StateFour : eventTwo
    StateTwo --> StateThree : eventThree
    StateThree --> [*]
    StateFour --> [*]
```

The states are the values of the enumeration in the [class diagram](../2-structure/README.md).

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the user gets an
error, nothing changes), **ignore** (nothing changes, no error) or **n/a** (the event cannot occur in this state).
No cell stays empty.

| State \ Event | eventOne | eventTwo | eventThree |
|---|---|---|---|
| **StateOne** | → StateTwo, if the guard holds; else reject | → StateFour | _TODO_ |
| **StateTwo** | _TODO_ | _TODO_ | → StateThree |
| **StateThree** | _TODO_ | _TODO_ | _TODO_ |
| **StateFour** | _TODO_ | _TODO_ | _TODO_ |

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | _TODO: State × event_ | _TODO: what you had not thought about_ | _TODO: what you decided, and what you changed in the diagram_ |

## Tests that follow from the model (optional now — you automate at least one in Lab 5)

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | _TODO_ | _TODO_ | the main path |
| TC2 | _TODO_ | _TODO_ | a "reject" cell |
