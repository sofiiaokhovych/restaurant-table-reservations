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
