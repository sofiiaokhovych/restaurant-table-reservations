import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import db as database
import reservations

NOW = datetime(2030, 6, 1, 12, 0)
EVENING = "2030-06-15T19:00"
T1, T2, T3 = 1, 2, 3
MARIA, PETRO, IRYNA = 1, 2, 3
HOST = 1


def count(db, table):
    return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


class ReserveTest(unittest.TestCase):
    def setUp(self):
        self.db = database.connect(":memory:", demo_data=True)

    def reserve(self, guest=MARIA, table=T2, starts_at=EVENING, party=2, **more):
        return reservations.reserve(self.db, guest, table, starts_at, party, now=NOW, **more)

    def test_main_success_scenario(self):
        r = self.reserve(note="a birthday")
        self.assertEqual((r["status"], r["guestId"], r["tableId"], r["partySize"]), ("Requested", MARIA, T2, 2))
        self.assertEqual((r["startsAt"], r["endsAt"], r["hostId"]), (EVENING, "2030-06-15T21:00", None))
        self.assertEqual(r["note"], "a birthday")
        sms = self.db.execute("SELECT recipient, body, sent_at FROM sms_outbox").fetchall()
        self.assertEqual(len(sms), 1)
        self.assertEqual(sms[0]["recipient"], "+380000000001")
        self.assertIsNone(sms[0]["sent_at"])

    def test_extension_4a_the_guest_has_an_active_reservation_at_that_time(self):
        first = self.reserve(table=T2)
        with self.assertRaises(reservations.NotAllowed) as refused:
            self.reserve(table=T3, starts_at="2030-06-15T20:00")
        self.assertEqual(refused.exception.details["existing"], first)
        self.assertEqual(count(self.db, "reservations"), 1)
        self.assertEqual(count(self.db, "sms_outbox"), 1)

    def test_extension_4b_the_table_is_taken(self):
        self.reserve(guest=MARIA, table=T2)
        with self.assertRaises(reservations.NotAllowed) as refused:
            self.reserve(guest=PETRO, table=T2, starts_at="2030-06-15T20:30")
        self.assertIn("not free", str(refused.exception))
        self.assertEqual(count(self.db, "reservations"), 1)
        self.assertEqual(count(self.db, "sms_outbox"), 1)

    def test_the_slot_is_two_hours_long(self):
        self.reserve(guest=MARIA, table=T2)
        self.reserve(guest=PETRO, table=T2, starts_at="2030-06-15T21:00")
        self.reserve(guest=IRYNA, table=T2, starts_at="2030-06-15T17:00")
        self.assertEqual(count(self.db, "reservations"), 3)

    def test_extension_1a_the_time_is_in_the_past(self):
        with self.assertRaises(reservations.NotAllowed):
            self.reserve(starts_at="2030-05-31T19:00")
        self.assertEqual(count(self.db, "reservations"), 0)

    def test_br2_not_more_guests_than_seats(self):
        with self.assertRaises(reservations.NotAllowed) as refused:
            self.reserve(table=T1, party=3)
        self.assertIn("2 seats", str(refused.exception))

    def test_unknown_guest_and_broken_time(self):
        with self.assertRaises(reservations.NotFound):
            self.reserve(guest=99)
        with self.assertRaises(reservations.BadRequest):
            self.reserve(starts_at="tomorrow evening")

    def test_free_tables_uc1(self):
        self.assertEqual([t["label"] for t in reservations.free_tables(self.db, EVENING, 2)], ["T1", "T2", "T3"])
        self.assertEqual([t["label"] for t in reservations.free_tables(self.db, EVENING, 5)], ["T3"])
        self.reserve(table=T2)
        self.assertEqual([t["label"] for t in reservations.free_tables(self.db, EVENING, 2)], ["T1", "T3"])

    def test_the_database_guards_its_own_rules(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO reservations (guest_id, table_id, starts_at, party_size, created_at, status)"
                            " VALUES (1, 99, ?, 2, ?, 'Requested')", (EVENING, NOW.isoformat()))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO reservations (guest_id, table_id, starts_at, party_size, created_at, status)"
                            " VALUES (1, 1, ?, 2, ?, 'Pending')", (EVENING, NOW.isoformat()))


class LifeCycleTest(unittest.TestCase):
    def setUp(self):
        self.db = database.connect(":memory:", demo_data=True)
        self.r = reservations.reserve(self.db, MARIA, T2, EVENING, 2, now=NOW)["id"]

    def change(self, event, now=NOW, host_id=None):
        return reservations.change(self.db, self.r, event, host_id=host_id, now=now)

    def test_tc1_reserve_confirm_seat_complete(self):
        confirmed = self.change("confirm", host_id=HOST)
        self.assertEqual((confirmed["status"], confirmed["hostId"]), ("Confirmed", HOST))
        self.assertEqual(self.change("seat", now=datetime(2030, 6, 15, 19, 5))["status"], "Seated")
        done = reservations.run_timers(self.db, now=datetime(2030, 6, 15, 21, 0))
        self.assertEqual([x["status"] for x in done], ["Completed"])

    def test_tc2_cancel_before_the_start_frees_the_table(self):
        self.change("confirm", host_id=HOST)
        self.assertEqual(self.change("cancel")["status"], "Cancelled")
        reservations.reserve(self.db, PETRO, T2, EVENING, 2, now=NOW)
        self.assertEqual(count(self.db, "reservations"), 2)

    def test_tc3_a_confirmed_reservation_cannot_be_cancelled_after_its_start(self):
        self.change("confirm", host_id=HOST)
        with self.assertRaises(reservations.NotAllowed):
            self.change("cancel", now=datetime(2030, 6, 15, 19, 5))
        self.assertEqual(reservations.get(self.db, self.r)["status"], "Confirmed")

    def test_tc4_a_request_that_nobody_decides_is_declined_at_its_start(self):
        self.assertEqual(reservations.run_timers(self.db, now=datetime(2030, 6, 15, 18, 59)), [])
        declined = reservations.run_timers(self.db, now=datetime(2030, 6, 15, 19, 0))
        self.assertEqual([x["status"] for x in declined], ["Declined"])
        self.assertEqual(count(self.db, "sms_outbox"), 2)

    def test_tc5_a_declined_reservation_cannot_be_confirmed(self):
        reservations.run_timers(self.db, now=datetime(2030, 6, 15, 19, 0))
        with self.assertRaises(reservations.NotAllowed):
            self.change("confirm", host_id=HOST)
        self.assertEqual(reservations.get(self.db, self.r)["status"], "Declined")

    def test_tc6_a_late_guest_cannot_be_seated_from_a_noshow(self):
        self.change("confirm", host_id=HOST)
        noshow = reservations.run_timers(self.db, now=datetime(2030, 6, 15, 19, 15))
        self.assertEqual([x["status"] for x in noshow], ["NoShow"])
        with self.assertRaises(reservations.NotAllowed):
            self.change("seat", now=datetime(2030, 6, 15, 19, 20))
        reservations.reserve(self.db, PETRO, T2, "2030-06-15T19:30", 2, now=NOW)

    def test_the_same_event_twice_changes_nothing_and_sends_nothing(self):
        self.change("confirm", host_id=HOST)
        sms_before = count(self.db, "sms_outbox")
        self.assertEqual(self.change("confirm", host_id=HOST)["status"], "Confirmed")
        self.assertEqual(count(self.db, "sms_outbox"), sms_before)


class StorageTest(unittest.TestCase):
    def test_the_reservation_is_still_there_after_a_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "restaurant.db")
            first = database.connect(path, demo_data=True)
            made = reservations.reserve(first, MARIA, T2, EVENING, 2, now=NOW)
            first.close()
            second = database.connect(path, demo_data=True)
            self.assertEqual(reservations.get(second, made["id"]), made)
            second.close()

    def test_adr_001_the_second_request_waits_for_the_first(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "restaurant.db")
            one = database.connect(path, demo_data=True)
            two = database.connect(path, timeout=0.1)
            one.execute("BEGIN IMMEDIATE")
            with self.assertRaises(sqlite3.OperationalError):
                reservations.reserve(two, PETRO, T2, EVENING, 2, now=NOW)
            one.execute("ROLLBACK")
            one.close()
            two.close()


if __name__ == "__main__":
    unittest.main()