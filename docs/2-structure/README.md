# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR
    class Guest {
        name
        phone
    }
    class Host {
        name
    }
    class Section {
        name
    }
    class Table {
        label
        seats
    }
    class Reservation {
        startsAt
        partySize
        note
        createdAt
        /endsAt
        status : ReservationStatus
    }
    class ReservationStatus {
        <<enumeration>>
        Requested
        Confirmed
        Declined
        Cancelled
        Seated
        Completed
        NoShow
    }
    Guest "1" -- "0..*" Reservation : makes
    Reservation "0..*" -- "1" Table : is for
    Section "1" -- "0..*" Table : contains
    Host "0..1" -- "0..*" Reservation : decides
    Reservation ..> ReservationStatus
```

How to read it:

- A **Guest** makes any number of **Reservations** over time; a reservation is made by exactly one guest.
- A **Reservation** is for exactly one **Table**; a table can have any number of reservations (at different times).
- A **Section** (Main hall, Terrace, Bar …) contains any number of **Tables**; a table is in exactly one section.
- A **Host** decides on any number of reservations; a reservation is decided by at most one host — by none while it
  is still *Requested*.
- `/endsAt` is **derived**: `startsAt` plus the 2-hour slot (BR-1). It is computed, not stored.
- `ReservationStatus` lists the seven states of a reservation.
- There is **no composition** in this model. A reservation is not a *part* of a table or of a guest: it
  connects them, and it must stay in the history after the guest has left.

A rule that the diagram cannot show: **a table cannot have two active reservations whose slots overlap** (BR-1).

## ERD

```mermaid
erDiagram
    first_classes ||--o{ second_classes : verb
    first_classes {
        integer id PK
        text attribute_one
        text attribute_two
    }
    second_classes {
        integer id PK
        integer first_class_id FK
        text attribute_one
        text status
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| class `FirstClass` | table `first_classes` | a class becomes a table; its name is plural and lower-case |
| `FirstClass "1" -- "0..*" SecondClass` | `second_classes.first_class_id` FK | one-to-many: the foreign key is on the "many" side |
| _TODO_ | | |
| _TODO_ | | |

**A rule the ERD cannot express — and where it will be enforced:**

- _TODO_
