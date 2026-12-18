# Restaurant table reservations

Restaurant table reservations is a small web system for one restaurant. Guests reserve a table for a chosen date, time and number of people; the host confirms or declines each request and seats the guests when they arrive. Today reservations are taken by phone and written in a paper notebook: two parties sometimes get the same table, and a table stays empty when a guest cancels or does not come, because nobody finds out in time.

| | |
|---|---|
| **Author** | Okhovych Sofiia, group IPZ-32 |
| **Roles** | Guest, Host |
| **Main use case** | UC2 Reserve Table |
| **Entity with a life cycle** | Reservation: Requested → Confirmed, Declined or Cancelled; later Seated, Completed or NoShow |
| **External system** | SMS Service |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

The rules of your subject area that the system must keep, whoever uses it. Write two in Lab 1; add a row whenever
you find another one (a guard or a time event of your state machine in Lab 3 is a business rule too).

| # | Rule |
|---|---|
| BR-1 | A reservation occupies one table for a fixed slot of 2 hours. A table cannot have two *active* reservations that overlap in time.|
| BR-2 | The number of guests must not exceed the number of seats of the table. |
| BR-3 | A guest has at most one *active* reservation at the same time. |
| BR-4 | A *Confirmed* reservation that is not seated within 15 minutes after its start time becomes *NoShow*, and the table is free again. |
| BR-5 | The restaurant accepts reservations only for times within its opening hours. |
| BR-6 | A *Requested* reservation that is not decided before its start time is declined automatically. |

<!-- Everything marked TODO is yours to replace. When a lab is finished, no TODO is left on its page. -->
