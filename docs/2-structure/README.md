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
- `startsAt` holds the chosen date and time together.
- `startsAt` and `createdAt` are the **local time of the restaurant**, without a time zone.
- `ReservationStatus` lists the seven states of a reservation.
- There is **no composition** in this model. A reservation is not a *part* of a table or of a guest: it
  connects them, and it must stay in the history after the guest has left.

A rule that the diagram cannot show: **a table cannot have two active reservations whose slots overlap** (BR-1).

## ERD

```mermaid
erDiagram
    guests ||--o{ reservations : makes
    tables ||--o{ reservations : "is for"
    sections ||--o{ tables : contains
    hosts |o--o{ reservations : decides
    guests {
        integer id PK
        text name
        text phone UK
    }
    hosts {
        integer id PK
        text name
    }
    sections {
        integer id PK
        text name UK
    }
    tables {
        integer id PK
        integer section_id FK
        text label UK
        integer seats
    }
    reservations {
        integer id PK
        integer guest_id FK
        integer table_id FK
        integer host_id FK
        text starts_at
        integer party_size
        text note
        text created_at
        text status
    }
    sms_outbox {
        integer id PK
        text recipient
        text body
        text created_at
        text sent_at
    }
```
`sms_outbox` holds the SMS messages waiting to be sent (the SMS Service is simulated, and an SMS must be kept when it cannot be sent now (6a of UC2). It is a technical table, so it is in the ERD and not in the class diagram.

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| class `Guest` | table `guests` | a class becomes a table; its name is plural and lower-case |
| — (a domain class shows no identifier) | `id PK` in every table | a table needs a key, so that other tables can point to a row |
| `Reservation.startsAt`, `Reservation.partySize` | `reservations.starts_at`, `reservations.party_size` | an attribute becomes a column; names are camelCase in the classes and snake_case in the database |
| `Guest.phone` | `guests.phone` `UK` | a value that must not repeat becomes a unique key |
| `Guest "1" -- "0..*" Reservation` | `reservations.guest_id` FK | one-to-many: the foreign key is on the "many" side |
| `Reservation "0..*" -- "1" Table` | `reservations.table_id` FK | one-to-many |
| `Section "1" -- "0..*" Table` | `tables.section_id` FK | one-to-many |
| `Host "0..1" -- "0..*" Reservation` | `reservations.host_id` FK, may be empty | one-to-many; the "0..1" end means the column is nullable |
| `status : ReservationStatus` | `reservations.status` | an enumeration becomes a column with a fixed list of values |
| `/endsAt` | — | derived: computed from `starts_at`, not stored |

**A rule the ERD cannot express — and where it will be enforced:**

- *The number of guests does not exceed the seats of the table* (BR-2): checked by the code when a reservation is made (step 4 of UC2). The schema only adds `CHECK` constraints: `seats >= 1` and `party_size >= 1`.
- *A table has no two overlapping active reservations* (BR-1): a key cannot compare time intervals, so the code checks it in step 4 of UC2 and does the check and the insert in one transaction. The failing case is extension 4b.
- *A guest has at most one active reservation at the same time* (BR-3): checked by the code in step 4 of UC2 (the failing case is extension 4a).
