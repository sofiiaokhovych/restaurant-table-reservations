import sqlite3
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS guests (
  id          INTEGER PRIMARY KEY,
  name        TEXT NOT NULL,
  phone       TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS hosts (
  id          INTEGER PRIMARY KEY,
  name        TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sections (
  id          INTEGER PRIMARY KEY,
  name        TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS tables (
  id          INTEGER PRIMARY KEY,
  section_id  INTEGER NOT NULL REFERENCES sections (id),
  label       TEXT NOT NULL UNIQUE,
  seats       INTEGER NOT NULL CHECK (seats >= 1)
);
CREATE TABLE IF NOT EXISTS reservations (
  id          INTEGER PRIMARY KEY,
  guest_id    INTEGER NOT NULL REFERENCES guests (id),
  table_id    INTEGER NOT NULL REFERENCES tables (id),
  host_id     INTEGER REFERENCES hosts (id),
  starts_at   TEXT NOT NULL,
  party_size  INTEGER NOT NULL CHECK (party_size >= 1),
  note        TEXT,
  created_at  TEXT NOT NULL,
  status      TEXT NOT NULL CHECK (status IN
                ('Requested', 'Confirmed', 'Declined', 'Cancelled', 'Seated', 'Completed', 'NoShow'))
);
-- BR-1 and BR-3 are about overlapping time intervals: no key can say that. The API checks them (ADR-001).
CREATE TABLE IF NOT EXISTS sms_outbox (
  id          INTEGER PRIMARY KEY,
  recipient   TEXT NOT NULL,
  body        TEXT NOT NULL,
  created_at  TEXT NOT NULL,
  sent_at     TEXT
);
"""

DEMO_DATA = """
INSERT INTO sections (id, name) VALUES (1, 'Main hall'), (2, 'Terrace');
INSERT INTO tables (id, section_id, label, seats) VALUES
  (1, 1, 'T1', 2),
  (2, 1, 'T2', 4),
  (3, 2, 'T3', 6);
INSERT INTO guests (id, name, phone) VALUES
  (1, 'Maria Hrytsenko', '+380000000001'),
  (2, 'Petro Savchuk',   '+380000000002'),
  (3, 'Iryna Boyko',     '+380000000003');
INSERT INTO hosts (id, name) VALUES (1, 'Oksana Lysenko');
"""


def connect(path="restaurant.db", demo_data=False, timeout=5.0):
    db = sqlite3.connect(path, isolation_level=None, timeout=timeout)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    if demo_data and db.execute("SELECT COUNT(*) FROM tables").fetchone()[0] == 0:
        db.executescript(DEMO_DATA)
    return db


@contextmanager
def transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        db.execute("ROLLBACK")
        raise
    else:
        db.execute("COMMIT")