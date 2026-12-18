import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import reservations

STATES = ["Requested", "Confirmed", "Declined", "Cancelled", "Seated", "Completed", "NoShow"]
EVENTS = ["confirm", "decline", "cancel", "seat",
          reservations.AT_START, reservations.AT_LATE, reservations.AT_END]


class StateMachineTest(unittest.TestCase):
    def test_every_arrow_of_the_diagram(self):
        arrows = [("Requested", "confirm", "Confirmed"), ("Requested", "decline", "Declined"),
                  ("Requested", "cancel", "Cancelled"), ("Requested", "at(startsAt)", "Declined"),
                  ("Confirmed", "cancel", "Cancelled"), ("Confirmed", "seat", "Seated"),
                  ("Confirmed", "at(startsAt + 15 min)", "NoShow"), ("Seated", "at(startsAt + 2 h)", "Completed")]
        for state, event, expected in arrows:
            self.assertEqual(reservations.next_state(state, event), expected, msg=f"{state} x {event}")

    def test_the_same_event_twice_is_ignored(self):
        for state, event in [("Confirmed", "confirm"), ("Declined", "decline"),
                             ("Cancelled", "cancel"), ("Seated", "seat")]:
            self.assertEqual(reservations.next_state(state, event), state)

    def test_every_other_pair_is_rejected(self):
        allowed = set(reservations.TRANSITIONS)
        self.assertEqual(len(allowed), 12)
        for state in STATES:
            for event in EVENTS:
                if (state, event) not in allowed:
                    with self.assertRaises(reservations.NotAllowed, msg=f"{state} x {event}"):
                        reservations.next_state(state, event)

    def test_the_cells_of_the_three_findings(self):
        for state, event in [("Declined", "confirm"), ("NoShow", "seat")]:
            with self.assertRaises(reservations.NotAllowed):
                reservations.next_state(state, event)


if __name__ == "__main__":
    unittest.main()