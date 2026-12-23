#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from summary import causes  # noqa: E402


class Causes(unittest.TestCase):
    def test_each_redial_is_named_by_the_close_before_it(self):
        """A re-dial after a live socket silent 3 s or more is the silence rule's; after a shorter silence, a live give-up;
        after a socket that had ended, the socket's; after a failed dial, that failure; a dial with no close before it overlaps
        the session it replaces."""
        wire = [{"dial": 0, "open": 100},
                {"close": 9000, "live": True, "quietMs": 3200}, {"dial": 9001, "open": 9100},
                {"close": 12000, "live": False, "quietMs": 400}, {"dial": 12001, "open": 12100},
                {"close": 15000, "live": True, "quietMs": 10}, {"dial": 15001, "open": 15100},
                {"dial": 16000, "open": 16100},
                {"close": 20000, "live": True, "quietMs": 3500}, {"dial": 20001, "failed": 25001}, {"dial": 26001, "open": 26100}]
        self.assertEqual(causes({"wire": wire}), ["silence", "ended", "live", "overlap", "silence", "failed"])

    def test_a_visit_with_one_dial_has_no_redial(self):
        """The first dial is not a re-dial, and the visit's last close (the page's own) names nothing."""
        self.assertEqual(causes({"wire": [{"dial": 0, "open": 90}, {"close": 5000, "live": True, "quietMs": 4000}]}), [])
        self.assertEqual(causes({}), [])


if __name__ == "__main__":
    unittest.main()
