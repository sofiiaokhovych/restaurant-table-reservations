# Lab 4 — Architecture

The model is one text file: [workspace.dsl](workspace.dsl) (Structurizr DSL). Both pictures below are **views of that
one model**, exported from it.

## System context view

![System context view](context.svg)

## Container view

![Container view](containers.svg)

| Container | Technology | What it is responsible for |
|---|---|---|
| **Web App** | HTML, JavaScript | the pages that guests and the host see; no business rules |
| **API** | Python | every business rule: free tables, overlaps, the life cycle of a reservation, the time events (decline, no-show, completion) and the sending of the stored text messages |
| **Database** | SQLite | everything the system must remember, including the text messages that wait to be sent |

## ADR-001 — The check for overlaps and the insert are one transaction

**Status:** accepted

**Context.** Two guests can ask for the same table for the same evening in the same second (UC2, extension 4b). The overlap of two time intervals cannot be written as a key of the database (Lab 2, BR-1), so the rule lives in the code of the API: step 4 reads the active reservations of the table, step 5 inserts the new one. If another request inserts between the two, both requests have read "free" and both insert — the table is double-booked. Double booking is the very problem that Restaurant table reservations exists to solve.

**Decision.** The API does the read of step 4 and the insert of step 5 in **one transaction** that takes the write lock first (in SQLite: `BEGIN IMMEDIATE`). A second request waits for the first one, then sees its reservation, and if the table is taken answers 409 (extension 4b). The Web App checks nothing: the list of free tables on the screen is only a hint.

**Consequences.**

- ✓ Two guests can never get the same table for overlapping times, however fast they click.
- ✓ The rule has one place — the API — and the same code serves the tests of Lab 5.
- ✗ All writes wait in one line: one reservation at a time. For one restaurant this takes milliseconds; for hundreds of restaurants in one database it would not do.
- ✗ The database does not guard the rule: whoever writes to the file directly can double-book a table.
- ✗ The list of free tables on the screen may be old, so a guest can choose a table and get a 409 (extension 4b) and has to choose again.
- ✗ Another database needs another solution; PostgreSQL, for example, can guard overlaps itself.

**Alternatives that were rejected.** *Check in the Web App:* the screen can be minutes old and the browser can be bypassed. *Check and insert as two separate steps, without a transaction:* the simplest, but it has exactly the race described above. *A lock inside the Python process (a mutex):* it works only while exactly one API process runs; with a second process or worker the race is back, while the lock of the database does not have this limit.*Fixed time slots and a unique key on (table, slot):* the database would guard the rule, but guests could no longer choose any start time, and BR-1 would change. *PostgreSQL with an exclusion constraint:* the strongest guard, but one more server to install and run for a small restaurant, while Lab 5 uses one SQLite file.
