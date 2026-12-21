#!/usr/bin/env python3
"""switches.py's choices without a phone: the arms, order and switch times as given, its own tab and no other, the
first evaluate retried past a missing context, and the transport file kept outside client/."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import switches  # noqa: E402


class Parameters(unittest.TestCase):
    def test_an_arm_is_a_name_and_the_page_query(self):
        """The query keeps its own `=` and `&`; an empty query is the client as it is."""
        self.assertEqual(switches.parse_arm("failure=change=redial&follow=failure"),
                         ("failure", "change=redial&follow=failure"))
        self.assertEqual(switches.parse_arm("off="), ("off", ""))
        with self.assertRaises(ValueError):
            switches.parse_arm("off")

    def test_a_switch_is_a_known_action_at_seconds(self):
        """Only the actions the phone can take are accepted, so a typo cannot run as no switch."""
        self.assertEqual(switches.parse_switch("wifi-off@8.5"), ("wifi-off", 8.5))
        with self.assertRaises(ValueError):
            switches.parse_switch("wifi-of@8")

    def test_rounds_rotate_unless_an_order_is_given(self):
        """Rotation puts every arm first once in as many rounds; a written order runs as written and names only arms."""
        arms = {"a": "", "b": "x=1", "c": "y=2"}
        self.assertEqual(switches.round_order(arms, 3, None), [["a", "b", "c"], ["b", "c", "a"], ["c", "a", "b"]])
        self.assertEqual(switches.round_order(arms, 9, "c,a;b"), [["c", "a"], ["b"]])
        with self.assertRaises(ValueError):
            switches.round_order(arms, 1, "a,d")

    def test_switches_are_sorted_and_default_to_the_migration_cell(self):
        """Wi-Fi off at 8 s and on at 20 s, as the 2026-12-10 and 2026-12-21 rounds ran, when none is given."""
        a = switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--arm", "off="])
        self.assertEqual(a.switch, [("wifi-off", 8.0), ("wifi-on", 20.0)])
        a = switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--arm", "off=",
                            "--switch", "wifi-on@9", "--switch", "wifi-off@2", "--fill", "10", "--pace", "500"])
        self.assertEqual(a.switch, [("wifi-off", 2.0), ("wifi-on", 9.0)])
        self.assertEqual(a.budget, 95)

    def test_the_url_carries_the_arm_the_reading_and_the_nonce(self):
        url = switches.page_url("http://h:1", "/p.html", "change=redial", 64, 937, "n1")
        self.assertEqual(url, "http://h:1/p.html?change=redial&fill=64&pace=937&run=n1")
        self.assertEqual(switches.page_url("http://h:1", "/v.html?s=x", "", 0, 0, "n2"), "http://h:1/v.html?s=x&run=n2")


class OwnTab(unittest.TestCase):
    def test_a_stale_tab_with_the_same_page_is_never_taken(self):
        """2026-12-21: the driver took a frozen background tab by its URL. Only a target new since the open, carrying
        this round's nonce, is this round's."""
        stale = {"id": "old", "url": "http://h/p.html?run=n1", "webSocketDebuggerUrl": "ws://old"}
        other = {"id": "new2", "url": "http://h/p.html?run=n0", "webSocketDebuggerUrl": "ws://new2"}
        mine = {"id": "new", "url": "http://h/p.html?run=n1", "webSocketDebuggerUrl": "ws://new"}
        self.assertIsNone(switches.own_target({"old"}, [stale, other], "n1"))
        self.assertEqual(switches.own_target({"old"}, [stale, other, mine], "n1"), mine)

    def test_a_run_refuses_while_another_tab_shows_the_page(self):
        tabs = [{"id": "1", "url": "http://h/lab/session-survival/index.html?run=x"}, {"id": "2", "url": "about:blank"}]
        with mock.patch.object(switches.devtools, "tabs", return_value=tabs):
            self.assertEqual(switches.stale_tabs(1, "/lab/session-survival/index.html"), [tabs[0]["url"]])
            self.assertEqual(switches.stale_tabs(1, "/lab/viewer/index.html?x=1"), [])


class Evaluate(unittest.TestCase):
    def test_a_missing_context_is_retried_and_any_other_error_is_not(self):
        """Chrome 159 answered the first evaluate `Cannot find default execution context`; that, and only that, waits."""
        answers = [RuntimeError("Runtime.evaluate: {'message': 'Cannot find default execution context'}"), 7]
        with mock.patch.object(switches.devtools, "evaluate", side_effect=answers), mock.patch.object(switches.time, "sleep"):
            self.assertEqual(switches.evaluate(None, "1"), 7)
        with mock.patch.object(switches.devtools, "evaluate", side_effect=[RuntimeError("ReferenceError"), 7]):
            with self.assertRaises(RuntimeError):
                switches.evaluate(None, "1")

    def test_a_missing_context_past_the_patience_is_raised(self):
        lost = RuntimeError("Cannot find default execution context")
        with mock.patch.object(switches.devtools, "evaluate", side_effect=lost):
            with self.assertRaises(RuntimeError):
                switches.evaluate(None, "1", patience_s=0.3)


class TransportFile(unittest.TestCase):
    def test_a_file_inside_client_is_refused(self):
        """The dev server's certificate step rewrites client/dev-transport.json; the run's file must live elsewhere."""
        inside = os.path.join(switches.HERE, "..", "..", "client", "dev-transport.json")
        with self.assertRaises(SystemExit) as e:
            switches.check_transport("http://h", inside, served={})
        self.assertIn("inside client/", str(e.exception))

    def test_the_served_file_must_be_the_one_given(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"wt_url": "https://host:4434/", "cert_sha256": "ab"}, f)
        try:
            self.assertEqual(switches.check_transport("http://h", f.name, served={"wt_url": "https://host:4434/",
                                                                                 "cert_sha256": "ab"})["cert_sha256"], "ab")
            with self.assertRaises(SystemExit):
                switches.check_transport("http://h", f.name, served={"wt_url": "https://127.0.0.1:4433/", "cert_sha256": "ab"})
        finally:
            os.unlink(f.name)


class Round(unittest.TestCase):
    def test_a_round_switches_in_order_then_restores_and_closes_its_tab(self):
        """Each switch is taken at its time with the page's clock and the host's around it; Wi-Fi comes back and the
        round's own tab is closed even when the page never finishes."""
        calls = []

        class Device:
            port = 1

            def switch(self, action, page):
                calls.append(action)

            def restore(self):
                calls.append("restore")

        a = switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--arm", "off=", "--budget", "0",
                            "--switch", "wifi-on@0.02", "--switch", "wifi-off@0.01"])
        values = {a.ready: True, a.done: False, switches.NOW: 123.0}
        target = {"id": "t1", "webSocketDebuggerUrl": "ws://t1"}
        with mock.patch.object(switches, "open_own_tab", return_value=target), \
                mock.patch.object(switches.devtools, "Page"), \
                mock.patch.object(switches, "evaluate", side_effect=lambda p, e: values.get(e)), \
                mock.patch.object(switches, "close_tab", side_effect=lambda *x: calls.append(("closed", x[2]["id"]))):
            row = switches.one_round(Device(), a, "u", "n")
        self.assertEqual(calls, ["wifi-off", "wifi-on", "restore", ("closed", "t1")])
        self.assertEqual([s["action"] for s in row["switches"]], ["wifi-off", "wifi-on"])
        self.assertTrue(all(s["at"] == 123.0 and s["host_after_ms"] >= s["host_before_ms"] for s in row["switches"]))
        self.assertIsNone(row["result"])
        self.assertIn("not done", row["why"])


if __name__ == "__main__":
    unittest.main()
