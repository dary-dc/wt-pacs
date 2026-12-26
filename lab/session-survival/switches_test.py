#!/usr/bin/env python3
"""switches.py's choices without a phone: the arms, order and switch times as given, its own tab and no other, the
first evaluate retried past a missing context, the transport file kept outside client/, and the phone's adb commands
read off a fake adb."""
import contextlib
import io
import json
import os
import shlex
import shutil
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
        a = switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--mobile-data-always-on", "0", "--arm", "off="])
        self.assertEqual(a.switch, [("wifi-off", 8.0), ("wifi-on", 20.0)])
        a = switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--mobile-data-always-on", "0", "--arm", "off=",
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

    def test_a_target_without_a_debugger_socket_is_not_yet_this_rounds(self):
        """A listed tab with no webSocketDebuggerUrl cannot be driven; the round keeps polling for one that can."""
        self.assertIsNone(switches.own_target(set(), [{"id": "new", "url": "http://h/p.html?run=n1"}], "n1"))

    def test_a_run_refuses_while_another_tab_shows_the_page(self):
        tabs = [{"id": "1", "url": "http://h/lab/session-survival/index.html?run=x"}, {"id": "2", "url": "about:blank"}]
        with mock.patch.object(switches.devtools, "tabs", return_value=tabs):
            self.assertEqual(switches.stale_tabs(1, "http://h", "/lab/session-survival/index.html"), [tabs[0]["url"]])
            self.assertEqual(switches.stale_tabs(1, "http://h", "/lab/viewer/index.html?x=1"), [])

    def test_a_tab_at_another_origin_is_not_stale(self):
        """With `--page /` (the viewer) only the served origin's root counts, not every site's."""
        tabs = [{"id": "1", "url": "https://example.org/"}, {"id": "2", "url": "http://h:8/?s=1"}]
        with mock.patch.object(switches.devtools, "tabs", return_value=tabs):
            self.assertEqual(switches.stale_tabs(1, "http://h:8", "/"), ["http://h:8/?s=1"])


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

        a = switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--mobile-data-always-on", "0", "--arm", "off=", "--budget", "0",
                            "--switch", "wifi-on@0.02", "--switch", "wifi-off@0.01"])
        values = {a.ready: True, a.done: False, switches.NOW: 123.0, f"[{switches.NOW}, {a.ready_at}]": [123.0, 123.0]}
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


    def late_ready(self, ready_at):
        """A page the driver sees ready 3 s after its tab is found, the round shifted 400 ms, switches planned at 2 s
        and 5 s; the page's clock reads 10 000 ms when the driver sees it ready, and its own stamp is `ready_at`."""
        clock = FakeClock()
        taken = []

        class Device:
            port = 1

            def switch(self, action, page):
                taken.append((action, clock.t))

            def restore(self):
                pass

        a = switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--mobile-data-always-on", "0", "--arm", "off=", "--budget", "12",
                            "--switch", "wifi-off@2", "--switch", "wifi-on@5"])
        values = {a.done: False, f"[{switches.NOW}, {a.ready_at}]": [10_000.0, ready_at]}
        evaluate = mock.Mock(side_effect=lambda p, e: clock.t >= 3 if e == a.ready else values.get(e))
        with clock.patched(), self.page(values), mock.patch.object(switches, "evaluate", evaluate):
            row = switches.one_round(Device(), a, "u", "n", offset_ms=400)
        self.assertEqual([t[0] for t in taken], ["wifi-off", "wifi-on"])
        self.assertEqual([s["from_ready_s"] for s in row["switches"]], [2.4, 5.4])
        return [t[1] for t in taken], row

    def test_each_switch_is_taken_from_the_pages_own_ready_plus_the_rounds_offset(self):
        """The page stamped its ready 1 s before the driver saw it: ready is 2 s after the tab, so 4.4 s and 7.4 s."""
        times, row = self.late_ready(9_000.0)
        self.assertAlmostEqual(times[0], 4.4, delta=switches.READY_POLL_S)
        self.assertAlmostEqual(times[1], 7.4, delta=switches.READY_POLL_S)
        self.assertEqual(row["ready_from"], "page")
        self.assertAlmostEqual(row["ready_after_ms"], 2000, delta=switches.READY_POLL_S * 1000)

    def test_a_page_without_its_own_stamp_is_timed_from_the_driver_seeing_it_ready(self):
        """No stamp (`--page` another page): ready is when the driver saw it, 3 s, so 5.4 s and 8.4 s, and the row says so."""
        times, row = self.late_ready(None)
        self.assertAlmostEqual(times[0], 5.4, delta=switches.READY_POLL_S)
        self.assertAlmostEqual(times[1], 8.4, delta=switches.READY_POLL_S)
        self.assertEqual(row["ready_from"], "seen")

    def test_a_page_never_ready_ends_the_round_at_30_s(self):
        clock = FakeClock()
        device = mock.Mock(port=1)
        a = switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--mobile-data-always-on", "0", "--arm", "off="])
        with clock.patched(), self.page({a.ready: False}):
            row = switches.one_round(device, a, "u", "n")
        self.assertEqual(row["why"], "not ready in 30 s")
        self.assertLess(clock.t, 31)
        device.switch.assert_not_called()

    def test_a_finished_round_carries_the_result_and_marks_a_switch_after_done(self):
        """A fill can end before its switch: the switch is still taken, and its row says it came after done."""
        a = switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--mobile-data-always-on", "0", "--arm", "off=", "--switch", "wifi-off@0"])
        with self.page({a.ready: True, a.done: True, a.result: {"events": []}}):
            row = switches.one_round(mock.Mock(port=1), a, "u", "n")
        self.assertEqual(row["result"], {"events": []})
        self.assertNotIn("why", row)
        self.assertTrue(row["switches"][0]["after_done"])

    @staticmethod
    def page(values):
        values = {f"[{switches.NOW}, globalThis.__wtpacsReadyAt]": [123.0, None], **values}
        target = {"id": "t1", "webSocketDebuggerUrl": "ws://t1"}
        return mock.patch.multiple(switches, open_own_tab=mock.Mock(return_value=target), close_tab=mock.Mock(),
                                   devtools=mock.Mock(), evaluate=mock.Mock(side_effect=lambda p, e: values.get(e)))


class Offsets(unittest.TestCase):
    def test_the_seed_draws_network_change_md_s_offsets(self):
        """docs/transport/evidence/network-change.md §7's table: Random(20261221).randrange(937), in round order."""
        self.assertEqual(switches.round_offsets_ms(20261221, 937, 12),
                         [48, 694, 72, 698, 457, 574, 68, 239, 241, 134, 767, 55])

    def test_no_seed_is_no_offset(self):
        self.assertEqual(switches.round_offsets_ms(None, 937, 3), [0, 0, 0])

    def test_offsets_are_refused_with_a_seed_or_below_zero(self):
        """Offsets are either drawn from --seed or given, never both, and none is negative."""
        for extra in (["--pace", "937", "--seed", "1", "--offsets", "48"], ["--offsets", "48,-1"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--arm", "a=", *extra])

    def test_a_phone_run_needs_the_always_on_setting(self):
        """Without --simulate the run must fix mobile_data_always_on, or §7's void rule has nothing to read."""
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--arm", "a="])

    def test_a_seed_needs_a_pace(self):
        with self.assertRaises(SystemExit), mock.patch("sys.stderr"):
            switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--arm", "a=", "--seed", "1"])


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def sleep(self, s):
        self.t += s
        if self.t > 3600:
            raise AssertionError("the round never ended")

    def patched(self):
        return mock.patch.multiple(switches.time, monotonic=lambda: self.t, sleep=self.sleep)


class Simulated(unittest.TestCase):
    def test_a_lost_wifi_closes_the_sessions_then_fires_change(self):
        """The dry run's stand-in for a switch: off is a close then `change`, on is `change` alone, in that order."""
        posted = []
        with mock.patch.object(switches, "evaluate", side_effect=lambda p, e: posted.append(e.split("postMessage(")[1])):
            switches.Simulated(1).switch("wifi-off", None)
            switches.Simulated(1).switch("wifi-on", None)
        self.assertEqual(posted, ['"close")', '"change")', '"change")'])


class CloseTab(unittest.TestCase):
    def test_a_tab_whose_close_call_fails_is_closed_by_its_id(self):
        page = mock.Mock()
        page.call.side_effect = OSError("gone")
        with mock.patch.object(switches.urllib.request, "urlopen") as urlopen:
            switches.close_tab(9, page, {"id": "t1"})
        self.assertEqual(urlopen.call_args[0][0], "http://127.0.0.1:9/json/close/t1")
        page.ws.sock.close.assert_called_once()


FAKE_ADB = f"""#!{sys.executable}
import json, os, sys
here = os.path.dirname(sys.argv[0])
with open(os.path.join(here, "argv"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
if sys.argv[-3:-1] == ["get", "global"] and os.path.exists(os.path.join(here, "says")):
    print(open(os.path.join(here, "says")).read())
sys.exit(1 if os.path.exists(os.path.join(here, "fail")) else 0)
"""


class PhoneCommands(unittest.TestCase):
    """The adb commands only the phone runs, read off a fake adb that records each call."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        self.adb = os.path.join(self.dir, "adb")
        with open(self.adb, "w") as f:
            f.write(FAKE_ADB)
        os.chmod(self.adb, 0o755)
        forwarded = []
        with mock.patch.object(switches.devtools, "forward", lambda *a: forwarded.append(a)):
            self.phone = switches.Phone([self.adb, "-s", "S1"], 9333, "com.chrome.beta")
        self.forwarded = forwarded

    def calls(self):
        with open(os.path.join(self.dir, "argv")) as f:
            return [json.loads(line) for line in f]

    def test_devtools_is_forwarded_to_the_named_browser(self):
        self.assertEqual(self.forwarded, [([self.adb, "-s", "S1"], 9333, "com.chrome.beta")])

    def test_wifi_off_disables_and_wifi_on_enables(self):
        self.phone.switch("wifi-off", None)
        self.phone.switch("wifi-on", None)
        self.assertEqual(self.calls(), ["-s S1 shell cmd wifi set-wifi-enabled disabled".split(),
                                            "-s S1 shell cmd wifi set-wifi-enabled enabled".split()])

    def test_restore_enables_wifi_and_a_failure_stops_nothing(self):
        """Restore runs in a `finally`, so an adb that fails there must not hide the round's own error."""
        self.phone.restore()
        open(os.path.join(self.dir, "fail"), "w").close()
        self.phone.restore()
        self.assertEqual(self.calls(), ["-s S1 shell cmd wifi set-wifi-enabled enabled".split()] * 2)

    def test_the_always_on_setting_is_written_then_read_back(self):
        """The value written is the value read; a phone that reads back another stops the run before any round."""
        with open(os.path.join(self.dir, "says"), "w") as f:
            f.write("0")
        switches.fix_always_on(self.phone, "0")
        self.assertEqual(self.calls(), ["-s S1 shell settings put global mobile_data_always_on 0".split(),
                                            "-s S1 shell settings get global mobile_data_always_on".split()])
        with self.assertRaises(SystemExit):
            switches.fix_always_on(self.phone, "1")

    def test_the_url_reaches_the_phones_shell_as_one_word(self):
        """`adb shell` joins its arguments into one shell line: an unquoted `&` would end the URL at the first option."""
        url = "http://localhost:8792/p.html?change=redial&follow=failure&run=n1"
        self.phone.open(url)
        words = self.calls()[0]
        self.assertEqual(words[:3], ["-s", "S1", "shell"])
        on_phone = list(shlex.shlex(" ".join(words[3:]), posix=True, punctuation_chars=True))
        self.assertEqual(on_phone, ["am", "start", "-a", "android.intent.action.VIEW", "-d", url, "com.chrome.beta"])


class Run(unittest.TestCase):
    """run()'s own refusals, with a fake device and DevTools listing."""

    def setUp(self):
        self.out = tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False).name
        self.a = switches.parse(["--base", "http://h", "--transport", "t", "--out", self.out, "--arm", "a=", "--arm",
                                 "b=x=1", "--rounds", "2", "--settle", "0", "--simulate"])

    def tearDown(self):
        os.unlink(self.out)

    def rows(self):
        with open(self.out) as f:
            return [json.loads(line) for line in f]

    def test_each_round_runs_at_its_own_offset_written_in_each_row(self):
        """Both arms of a round share its offset; the next round has the next draw; each row names its time base."""
        a = switches.parse(["--base", "http://h", "--transport", "t", "--out", self.out, "--arm", "a=", "--arm",
                            "b=x=1", "--rounds", "2", "--settle", "0", "--simulate", "--pace", "937",
                            "--seed", "20261221"])
        with mock.patch.object(switches, "check_transport"), \
                mock.patch.object(switches.devtools, "tabs", return_value=[]), \
                mock.patch.object(switches, "one_round", return_value={"result": {}}) as one_round:
            switches.run(a)
        self.assertEqual([c.args[4] for c in one_round.call_args_list], [48, 48, 694, 694])
        rows = self.rows()
        self.assertEqual([(r["offset_ms"], r["time_base"]) for r in rows],
                         [(48, "ready"), (48, "ready"), (694, "ready"), (694, "ready")])

    def test_given_offsets_reach_each_round_and_its_rows(self):
        """--offsets sets round r's offset as given, so a void try can be run again at the void round's o_r."""
        a = switches.parse(["--base", "http://h", "--transport", "t", "--out", self.out, "--arm", "a=", "--arm",
                            "b=x=1", "--order", "a,b;b", "--settle", "0", "--simulate", "--offsets", "694,457"])
        with mock.patch.object(switches, "check_transport"), \
                mock.patch.object(switches.devtools, "tabs", return_value=[]), \
                mock.patch.object(switches, "one_round", return_value={"result": {}}) as one_round:
            switches.run(a)
        self.assertEqual([c.args[4] for c in one_round.call_args_list], [694, 694, 457])
        self.assertEqual([(r["arm"], r["offset_ms"]) for r in self.rows()], [("a", 694), ("b", 694), ("b", 457)])

    def test_offsets_must_be_one_a_round(self):
        """A count of offsets other than the rounds' stops the run before any round."""
        a = switches.parse(["--base", "http://h", "--transport", "t", "--out", self.out, "--arm", "a=",
                            "--rounds", "2", "--settle", "0", "--simulate", "--offsets", "48"])
        with mock.patch.object(switches, "check_transport"), \
                mock.patch.object(switches, "one_round") as one_round:
            with self.assertRaises(SystemExit):
                switches.run(a)
        one_round.assert_not_called()

    def test_the_always_on_setting_is_fixed_before_the_cell_and_read_at_each_try(self):
        a = switches.parse(["--base", "http://h", "--transport", "t", "--out", self.out, "--arm", "a=",
                            "--rounds", "2", "--settle", "0", "--mobile-data-always-on", "0"])
        phone = mock.Mock(port=1)
        phone.always_on.return_value = "0"
        with mock.patch.object(switches, "check_transport"), mock.patch.object(switches, "Phone", return_value=phone), \
                mock.patch.object(switches.devtools, "tabs", return_value=[]), \
                mock.patch.object(switches, "one_round", return_value={"result": {}}):
            switches.run(a)
        phone.set_always_on.assert_called_once_with("0")
        self.assertEqual(phone.always_on.call_count, 3)
        self.assertEqual([r["mobile_data_always_on"] for r in self.rows()], ["0", "0"])

    def test_the_rounds_run_in_order_and_a_failed_round_is_a_row(self):
        """A round that raises is written with its `why` and the next round runs, so the interleave is kept."""
        results = [{"result": {"events": []}}, RuntimeError("no target"), {"result": {}}, {"result": {}}]
        with mock.patch.object(switches, "check_transport"), \
                mock.patch.object(switches.devtools, "tabs", return_value=[]), \
                mock.patch.object(switches, "one_round", side_effect=results):
            switches.run(self.a)
        rows = self.rows()
        self.assertEqual([(r["round"], r["arm"]) for r in rows], [(0, "a"), (0, "b"), (1, "b"), (1, "a")])
        self.assertIn("no target", rows[1]["why"])

    def test_a_run_stops_before_any_round_while_a_tab_shows_the_page(self):
        stale = [{"id": "1", "url": "http://h/lab/session-survival/index.html?run=old"}]
        with mock.patch.object(switches, "check_transport"), \
                mock.patch.object(switches.devtools, "tabs", return_value=stale), \
                mock.patch.object(switches, "one_round") as one_round:
            with self.assertRaises(SystemExit):
                switches.run(self.a)
        one_round.assert_not_called()

    def test_a_run_stops_before_any_round_when_the_served_transport_is_not_the_given_one(self):
        with mock.patch.object(switches, "check_transport", side_effect=SystemExit("STOP")) as check, \
                mock.patch.object(switches.devtools, "tabs", return_value=[]), \
                mock.patch.object(switches, "one_round") as one_round:
            with self.assertRaises(SystemExit):
                switches.run(self.a)
        check.assert_called_once_with("http://h", "t")
        one_round.assert_not_called()

    def test_net_log_and_the_setting_are_refused_under_simulate(self):
        for flag in (["--net-log", "n"], ["--mobile-data-always-on", "0"]):
            with self.assertRaises(SystemExit), mock.patch("sys.stderr"):
                switches.parse(["--base", "b", "--transport", "t", "--out", "o", "--arm", "a=", "--simulate", *flag])


if __name__ == "__main__":
    unittest.main()
