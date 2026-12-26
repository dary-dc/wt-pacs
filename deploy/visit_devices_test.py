"""deploy/visit_devices.py on synthetic day-file lines, each shaped as server/src/transport/reports.rs keeps one."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from visit_devices import counts  # noqa: E402


def line(visit, sent, system, mobile, engine="webkit", major=18, frm="user"):
    report = {"schema": 5, "from": frm, "visit": visit, "sent": sent,
              "device": {"engine": engine, "major": major, "system": system, "mobile": mobile}}
    return line_of(report)


def line_of(report):
    return json.dumps({"at": "2026-12-24T20:00:00Z", "report": json.dumps(report)}) + "\n"


class Counts(unittest.TestCase):
    def test_a_visit_sent_three_times_counts_once_by_its_last_line(self):
        """A visit's several sends are one visit, read from its fullest (last) line."""
        lines = [line("a", 1, "ios", True), line("a", 3, "android", True, "chromium", 131), line("a", 2, "ios", True)]
        readers, _, _, by_system, by_engine = counts(lines)
        self.assertEqual(readers, 1)
        self.assertEqual(by_system, {("android", "phone or tablet"): 1})
        self.assertEqual(by_engine, {"chromium 131": 1})

    def test_team_visits_and_broken_lines_are_left_out_and_counted_apart(self):
        """A team visit is not a reader's, and a line that does not parse is counted as unread, not as a device."""
        lines = [line("a", 1, "ios", True), line("b", 1, "macos", False, frm="team"), "not json\n", "\n",
                 json.dumps({"at": "x", "report": "{"}) + "\n"]
        readers, team, unread, by_system, _ = counts(lines)
        self.assertEqual((readers, team, unread), (1, 1, 2))
        self.assertEqual(by_system, {("ios", "phone or tablet"): 1})

    def test_systems_split_phones_from_computers(self):
        """The same system family on a phone and on a computer are two rows."""
        lines = [line("a", 1, "ios", True), line("b", 1, "ios", True), line("c", 1, "macos", False), line("d", 1, "windows", False, "chromium", 131)]
        _, _, _, by_system, _ = counts(lines)
        self.assertEqual(by_system, {("ios", "phone or tablet"): 2, ("macos", "computer"): 1, ("windows", "computer"): 1})

    def test_the_command_prints_shares_of_the_readers_visits(self):
        """Run as the deploy README names it, on stdin, it prints each share of the readers' visits."""
        stdin = line("a", 1, "ios", True) + line("b", 1, "android", True, "chromium", 131) + line("c", 1, "ios", True) + line("d", 1, "ios", True)
        out = subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("visit_devices.py"))], input=stdin,
                             capture_output=True, text=True, check=True).stdout
        self.assertIn("visits 4 (team 0 and unreadable lines 0 left out)", out)
        self.assertRegex(out, r"ios / phone or tablet\s+3\s+75\.0 %")

    def test_a_report_whose_fields_are_of_another_type_is_counted_unread(self):
        """The server keeps any object of schema 1 to 7, so a visit that is a list, a `sent` that is text or a
        system that is a list is one unread line, and the readers' visits are still counted."""
        good = {"schema": 5, "from": "user", "visit": "a", "sent": 1,
                "device": {"engine": "webkit", "major": 18, "system": "ios", "mobile": True}}
        odd = [{"schema": 5, "visit": ["x"], "sent": 1},
               {"schema": 5, "visit": "a", "sent": "2"},
               {"schema": 5, "visit": "b", "sent": 1, "device": {"system": ["ios"]}}]
        readers, _, unread, _, _ = counts([line_of(good)] + [line_of(r) for r in odd])
        self.assertEqual((readers, unread), (1, 3))


if __name__ == "__main__":
    unittest.main()
