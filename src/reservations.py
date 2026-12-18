from datetime import datetime, timedelta
from db import transaction

SLOT = timedelta(hours=2)
GRACE = timedelta(minutes=15)
ACTIVE = ("Requested", "Confirmed", "Seated")


class NotAllowed(Exception):
    def __init__(self, reason, **details):
        super().__init__(reason)
        self.details = details


class NotFound(Exception):
    """No such guest, table or reservation. The API answers 404 Not Found."""


class BadRequest(Exception):
    """The request itself is broken (for example, a time that is not a time). The API answers 400."""


AT_START = "at(startsAt)"
AT_LATE = "at(startsAt + 15 min)"
AT_END = "at(startsAt + 2 h)"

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
NOTIFY_GUEST = ("confirm", "decline", "cancel", AT_START)


def next_state(state, event):
    if (state, event) not in TRANSITIONS:
        raise NotAllowed(f"'{event}' is not allowed when the reservation is {state}")
    return TRANSITIONS[(state, event)]


def _time(text):
    try:
        return datetime.fromisoformat(text)
    except (TypeError, ValueError):
        raise BadRequest("startsAt must look like 2030-06-15T19:00") from None


def get(db, reservation_id):
    row = db.execute("SELECT id, guest_id AS guestId, table_id AS tableId, host_id AS hostId, starts_at AS startsAt,"
                     " party_size AS partySize, note, created_at AS createdAt, status"
                     " FROM reservations WHERE id = ?", (reservation_id,)).fetchone()
    if row is None:
        raise NotFound(f"no reservation {reservation_id}")
    reservation = dict(row)
    reservation["endsAt"] = (_time(row["startsAt"]) + SLOT).isoformat(timespec="minutes")
    return reservation


def _overlapping(db, where, value, starts_at):
    """The active reservations of a table or of a guest whose slot overlaps the slot that starts at starts_at."""
    return db.execute(
        f"SELECT id FROM reservations WHERE {where} = ? AND status IN ('Requested', 'Confirmed', 'Seated')"
        " AND datetime(starts_at) < datetime(?, '+2 hours') AND datetime(?) < datetime(starts_at, '+2 hours')",
        (value, starts_at, starts_at)).fetchall()


def free_tables(db, starts_at, guests):
    """UC1 Check Table Availability: the tables with enough seats and no active reservation in that slot."""
    _time(starts_at)
    rows = db.execute("SELECT t.id, t.label, t.seats, s.name AS section FROM tables t"
                      " JOIN sections s ON s.id = t.section_id WHERE t.seats >= ? ORDER BY t.id", (guests,)).fetchall()
    return [dict(r) for r in rows if not _overlapping(db, "table_id", r["id"], starts_at)]


def _notify(db, recipient, body, now):
    """ADR-001: the text message is not sent here. It is stored with the change and sent later."""
    db.execute("INSERT INTO sms_outbox (recipient, body, created_at) VALUES (?, ?, ?)",
               (recipient, body, now.isoformat()))


def reserve(db, guest_id, table_id, starts_at, party_size, note=None, now=None):
    """UC2 Reserve Table, steps 3 to 7 of the main success scenario."""
    now = now or datetime.now()
    start = _time(starts_at)
    if start <= now:                                                    # extension 1a (the "in the past" half)
        raise NotAllowed("the time is in the past")
    with transaction(db):    # one transaction, write lock first: the checks, the reservation and the SMS (ADR-001)
        guest = db.execute("SELECT * FROM guests WHERE id = ?", (guest_id,)).fetchone()
        table = db.execute("SELECT * FROM tables WHERE id = ?", (table_id,)).fetchone()
        if guest is None or table is None:
            raise NotFound("no such guest or table")
        if not isinstance(party_size, int) or party_size < 1:
            raise BadRequest("partySize must be a whole number, at least 1")
        if party_size > table["seats"]:                                 # BR-2
            raise NotAllowed(f"the table has {table['seats']} seats, not {party_size}")
        mine = _overlapping(db, "guest_id", guest_id, starts_at)
        if mine:                                                        # extension 4a: show the existing one
            raise NotAllowed("the guest already has an active reservation at that time",
                             existing=get(db, mine[0]["id"]))
        if _overlapping(db, "table_id", table_id, starts_at):           # extension 4b
            raise NotAllowed("the table is not free for that time")
        cursor = db.execute(                                            # step 5
            "INSERT INTO reservations (guest_id, table_id, starts_at, party_size, note, created_at, status)"
            " VALUES (?, ?, ?, ?, ?, ?, 'Requested')",
            (guest_id, table_id, start.isoformat(timespec="minutes"), party_size, note, now.isoformat()))
        _notify(db, guest["phone"],                                     # step 6 (and extension 6a)
                f"Your request for table {table['label']} on {start:%Y-%m-%d %H:%M} was received.", now)
    return get(db, cursor.lastrowid)                                    # step 7


def change(db, reservation_id, event, host_id=None, now=None):
    """UC3, UC4 and UC5: confirm, decline, cancel or seat a reservation, and the three time events."""
    now = now or datetime.now()
    with transaction(db):
        row = db.execute(
            "SELECT r.*, g.phone, t.label FROM reservations r JOIN guests g ON g.id = r.guest_id"
            " JOIN tables t ON t.id = r.table_id WHERE r.id = ?", (reservation_id,)).fetchone()
        if row is None:
            raise NotFound(f"no reservation {reservation_id}")
        new_status = next_state(row["status"], event)
        if new_status == row["status"]:
            return get(db, reservation_id)
        if event == "cancel" and row["status"] == "Confirmed" and now >= _time(row["starts_at"]):
            raise NotAllowed("a confirmed reservation can be cancelled only before its start time")
        if host_id is not None and event in ("confirm", "decline"):
            if db.execute("SELECT 1 FROM hosts WHERE id = ?", (host_id,)).fetchone() is None:
                raise NotFound(f"no host {host_id}")
        db.execute("UPDATE reservations SET status = ?, host_id = COALESCE(?, host_id) WHERE id = ?",
                   (new_status, host_id if event in ("confirm", "decline") else None, reservation_id))
        if event in NOTIFY_GUEST:
            _notify(db, row["phone"], f"Your reservation of table {row['label']} on "
                    f"{_time(row['starts_at']):%Y-%m-%d %H:%M}: {new_status}.", now)
    return get(db, reservation_id)


def run_timers(db, now=None):
    """The three time events of the diagram: every reservation whose time has come gets its event."""
    now = now or datetime.now()
    changed = []
    for state, event, offset in (("Requested", AT_START, "+0 minutes"),
                                 ("Confirmed", AT_LATE, "+15 minutes"),
                                 ("Seated", AT_END, "+2 hours")):
        due = db.execute("SELECT id FROM reservations WHERE status = ? AND datetime(starts_at, ?) <= datetime(?)",
                         (state, offset, now.isoformat(timespec="minutes"))).fetchall()
        changed += [change(db, row["id"], event, now=now) for row in due]
    return changed