"""deploy/visit_devices.py on lines the server keeps but no viewer writes; run with DEFECTS=1."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from visit_devices import counts  # noqa: E402


def kept(report):
    return json.dumps({"at": "2026-12-24T20:00:00Z", "report": json.dumps(report)}) + "\n"


@unittest.skipUnless(os.environ.get("DEFECTS") == "1", "defect: a kept report of odd field types stops the count")
class OddFields(unittest.TestCase):
    def test_a_report_whose_fields_are_of_another_type_is_counted_unread(self):
        """The server keeps any object of schema 1 to 7, so a visit that is a list, a `sent` that is text or a
        system that is a list is one unread line, and the readers' visits are still counted."""
        good = {"schema": 5, "from": "user", "visit": "a", "sent": 1,
                "device": {"engine": "webkit", "major": 18, "system": "ios", "mobile": True}}
        odd = [{"schema": 5, "visit": ["x"], "sent": 1},
               {"schema": 5, "visit": "a", "sent": "2"},
               {"schema": 5, "visit": "b", "sent": 1, "device": {"system": ["ios"]}}]
        readers, _, unread, _, _ = counts([kept(good)] + [kept(r) for r in odd])
        self.assertEqual((readers, unread), (1, 3))


if __name__ == "__main__":
    unittest.main()
