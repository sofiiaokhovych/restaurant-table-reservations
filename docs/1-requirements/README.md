# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| **Guest** | primary, a person | find a free table and be sure it is reserved for them |
| **Host** | primary, a person | keep the tables full, decide on requests and seat the guests who arrive |
| **SMS Service** | supporting, an external system | the system uses it to send text messages to guests |

## Use case specification: UC2 Reserve Table

<!-- Replace the title with the number and the name of YOUR main use case — the same name as in the diagram. -->

| Field | Content |
|---|---|
| **Primary actor** | Guest |
| **Level** | user goal |
| **Precondition** | The guest is signed in. |
| **Success guarantee** |  A reservation with the status *Requested* is stored for this guest and this table, for the chosen date and time. An SMS for the guest is stored and will be sent. |

**Main success scenario**

1. Guest enters the date, the time and the number of guests.
2. System shows the tables that are free at that time and have enough seats.
3. Guest chooses a table, adds an optional note and submits the reservation request.
4. System checks that the table is still free for the whole 2-hour slot and that the guest has no other active reservation at the same time.
5. System stores the reservation with the status *Requested*.
6. System sends the guest an SMS through the SMS Service, saying that the request was received.
7. System shows the guest the reservation and its status.

**Extensions**

- **1a.** The date and time are in the past, or the restaurant is closed at that time:
  System says so. The use case continues at step 1.
- **2a.** No table is free at that time for that number of guests:
  System says so. The use case continues at step 1.
- **4a.** The guest already has an active reservation at the same time:
  System refuses the new request and shows the existing reservation. The use case ends.
- **4b.** The table has been taken by another guest in the meantime:
  System says so and shows the free tables again. The use case continues at step 2.
- **6a.** The SMS cannot be sent now:
  System keeps the reservation and sends the SMS later. The use case continues at step 7.

**Words used above.**

*Slot* — the 2 hours for which a reservation occupies a table, counted from its start time.
*Free table* — a table with enough seats for the party and no active reservation that overlaps the slot.
*Active reservation* — a reservation that is *Requested*, *Confirmed* or *Seated*.
