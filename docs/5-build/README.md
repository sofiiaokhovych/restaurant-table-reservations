# Lab 5 — Build and check

## What was built

One vertical slice — the main use case **UC2 Reserve Table**, from an API call down to the database — plus the life cycle of a reservation (confirm, decline, cancel, seat and the three time events).

| File | What it is | Model it follows |
|---|---|---|
| [src/api.py](../../src/api.py) | the **API** container: `GET /free-tables`, `POST /reservations`, `GET /reservations/{id}`, `POST /reservations/{id}/confirm`, `/decline`, `/cancel`, `/seat` | `POST /reservations` is the message of the sequence diagram; `confirm`, `decline`, `cancel` and `seat` are the events of the state machine |
| [src/reservations.py](../../src/reservations.py) | the business rules and the state machine — **one table of transitions** | the state machine and its table from lab 3 |
| [src/db.py](../../src/db.py) | the **Database** container: the tables | the ERD from lab 2 |
| [tests/](../../tests/) | 22 automated tests | the use case and its extensions, the state machine, the tests TC1–TC6 of Lab 3, ADR-001 |

Python 3.10 or newer; nothing to install.

## How to run it

First, create venv and activate it:

```bash
python python -m venv venv
```
```bash
venv\Scripts\Activate.ps1
```

Start the API (it creates `restaurant.db` with three tables, three guests and one host as demo data):

```bash
python src/api.py
```

In a second terminal, play through the use case (the time must be in the future):

```bash
curl "http://localhost:8000/free-tables?startsAt=2036-12-15T19:00&guests=2"
```
Output:

```json
[
  {
    "id": 1,
    "label": "T1",
    "seats": 2,
    "section": "Main hall"
  },
  {
    "id": 2,
    "label": "T2",
    "seats": 4,
    "section": "Main hall"
  },
  {
    "id": 3,
    "label": "T3",
    "seats": 6,
    "section": "Terrace"
  }
]
```

```bash
curl -X POST http://localhost:8000/reservations -H "Content-Type: application/json" -d '{"guestId": 1, "tableId": 2, "startsAt": "2026-12-20T19:00", "partySize": 2, "note": "A birthday."}'
```

Output:

```json
{
  "id": 2,
  "guestId": 1,
  "tableId": 2,
  "hostId": null,
  "startsAt": "2026-12-20T19:00",
  "partySize": 2,
  "note": "A birthday.",
  "createdAt": "2026-12-18T18:21:50.598158",
  "status": "Requested",
  "endsAt": "2026-12-20T21:00"
}
```

```bash
curl -X POST http://localhost:8000/reservations -H "Content-Type: application/json" -d '{"guestId": 1, "tableId": 3, "startsAt": "2026-12-20T20:00", "partySize": 2}'
```

Output:

```json
{
  "error": "the guest already has an active reservation at that time",
  "existing": {
    "id": 2,
    "guestId": 1,
    "tableId": 2,
    "hostId": null,
    "startsAt": "2026-12-20T19:00",
    "partySize": 2,
    "note": "A birthday.",
    "createdAt": "2026-12-18T18:21:50.598158",
    "status": "Requested",
    "endsAt": "2026-12-20T21:00"
  }
}
```

The first `POST` returns **201** with the reservation in the status `Requested`. The second `POST` returns **409**: `"the guest already has an active reservation at that time"`, together with that reservation — extension 4a of the
use case. Nothing is stored in that case.

The commands are written for Windows, use **Git Bash** (it comes with Git). You can also write `python` or `py`.

The text messages that wait to be sent can be read in the table `sms_outbox`:

```bash
python -c "import sqlite3; print(sqlite3.connect('restaurant.db').execute('select recipient, body from sms_outbox').fetchall())"
```
Output:

```python
[('+380000000001', 'Your request for table T2 on 2026-12-20 19:00 was received.')]
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

```text
Ran 22 tests in 0.394s

OK

## The state machine in the code

The whole life cycle is decided in one place — `TRANSITIONS` in `src/reservations.py`, a table with the same eightarrows between states as the diagram, and four lines for the "ignore" cells:

```python
TRANSITIONS = {
    ("Requested", "confirm"):   "Confirmed",
    ("Requested", "decline"):   "Declined",
    ("Requested", "cancel"):    "Cancelled",
    ("Requested", AT_START):    "Declined",
    ("Confirmed", "cancel"):    "Cancelled",
    ("Confirmed", "seat"):      "Seated",
    ("Confirmed", AT_LATE):     "NoShow",
    ("Seated",    AT_END):      "Completed",
    ("Confirmed", "confirm"):   "Confirmed",
    ("Declined",  "decline"):   "Declined",
    ("Cancelled", "cancel"):    "Cancelled",
    ("Seated",    "seat"):      "Seated",
}
```

Every pair that is not in the table is rejected. These are the "reject" cells of the state-event table, and also its "n/a" cells. One test checks every arrow, and one checks every other pair.

## Code against the models

Each row compares one thing in the models with the code. **Convergence** — the code is as designed.
**Divergence** — the code has something the models do not. **Absence** — the models have something the code does not.
Every difference has a decision: fix the code, fix the model, or accept it with a reason.

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | class `Reservation`, enumeration `ReservationStatus`, attributes in camelCase (`startsAt`, `partySize`) | tables with the names of the ERD; the same seven state names in the `CHECK` constraint and in `TRANSITIONS`; the API answers with `startsAt`, `partySize`, `guestId`; snake_case stays inside the database | convergence | — |
| 2 | ERD and mapping table (Lab 2): keys, `NOT NULL`, `UNIQUE`, `host_id` may be empty, `/endsAt` is derived | `CREATE TABLE` statements with the same tables, keys and rules; `reservations.host_id` has no `NOT NULL`; there is no column `ends_at`: `get()` computes `endsAt` | convergence | — |
| 3 | class diagram: `startsAt` and `createdAt` have no type and no time zone | the code stores them as text, in the local time of the restaurant, without a time zone (`2030-06-15T19:00`) | divergence | **fixed the model:** the page of Lab 2 now says that these times are the local time of the restaurant. The code was right: a table is reserved for an evening at the restaurant, whatever the time zone of the server |
| 4 | UC2 steps 3–7 and extensions 4a, 4b, 6a | `reserve()` follows the steps in order; 4a refuses with `409` and the existing reservation, 4b with `409`; the SMS is stored in `sms_outbox` in the same transaction (6a); in both refusals nothing is stored | convergence | — |
| 5 | UC2 extension 1a: the time is in the past, **or the restaurant is closed** | `reserve()` refuses only times in the past; there are no opening hours in the ERD, so the code cannot know when the restaurant is closed | absence | **accept** for the MVP: opening hours are not modelled. Until they are, a guest can ask for a table at 3 a.m. and the host declines it |
| 6 | UC2 precondition: the guest is signed in | no sign-in; `guestId` comes in the request | absence | **accept** for the MVP only. Before any real use this must be built: today anybody can reserve in anybody's name |
| 7 | sequence diagram: one API message, `POST /reservations`, answered with `409` or `201` | five more operations (`GET /free-tables`, `GET /reservations/{id}` and four `POST …/{event}`) and two more answers: `404` (unknown guest, table or reservation) and `400` (a field is missing or broken) | divergence | **accept:** the lab asks for one sequence diagram. The other operations come from the use case diagram (UC1, UC3, UC4, UC5) and from the state machine; `404` and `400` answer a broken client, not a step of a use case |
| 8 | state machine: 8 arrows between states, the guard `[before startsAt]`, the effect `SMS to guest`, 4 "ignore" cells; tests TC1–TC6 | `TRANSITIONS` has the same 8 pairs and the 4 lines for "ignore"; the guard is checked in `change()`; `NOTIFY_GUEST` lists the transitions with an SMS; TC1–TC6 are tests | convergence | — |
| 9 | time events `at(startsAt)`, `at(startsAt + 15 min)`, `at(startsAt + 2 h)`; BR-4 | `run_timers()` fires them and is tested, but nothing calls it on a schedule | absence | **accept** for the MVP: the schedule is the next step. Until then requests are not declined and no-shows are not marked by themselves, and a no-show's table stays blocked |
| 10 | container **Web App** | not built: the slice is driven by `curl` and by the tests | absence | **accept** for the MVP: one slice through the API first; the pages come next |
| 11 | relationship API → **SMS Service** (HTTPS) | messages are written to `sms_outbox` and stay there; no job sends them | absence | **accept** for the MVP: the external system is simulated. The stored messages can be read in the table, so the behavior of ADR-001 is visible. The price: no guest gets a real message |
| 12 | BR-1, BR-2, BR-3 (overlap, seats, one active reservation per guest) and ADR-001 (check and insert in one transaction) | BR-2 is checked in `reserve()`; BR-1 and BR-3 are checked in `reserve()` inside `transaction()`, which takes the write lock first; a test shows that a second request waits (`test_adr_001…`) | convergence | — |

**What the comparison showed.** The models and the code agree on the names, the tables, the states, the transitions and the rules of UC2. One difference was repaired, in the model (row 3). Five things in the models are not built yet (rows 5, 6, 9, 10 and 11) and the code has one more operation than the diagram shows (row 7) — each is a deliberate limit of the MVP, written down here so that nobody mistakes the MVP for the finished system.