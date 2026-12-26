"""by_case.py's plan, its commands and its reading on hand-made rows, and relay.py's port change, on loopback."""
import io
import json
import os
import shlex
import socket
import sys
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import by_case as bc  # noqa: E402
import relay  # noqa: E402

HEAD = "t_us\tevent\tframe\tbytes\tnote\n"
START_NS = 5_000_000_000


def rust_rows(lines):
    rows = [(0, "clock", None, None, f"monotonic_ns={START_NS}")] + lines
    return HEAD + "".join(f"{int(t * 1000)}\t{e}\t{'-' if f is None else f}\t{'-' if b is None else b}\t{n}\n"
                          for t, e, f, b, n in rows)


def cut_line(at_ms, exit_code=0, realtime_ms=None):
    mono = START_NS + int(at_ms * 1e6)
    real = int((realtime_ms if realtime_ms is not None else at_ms) * 1e6)
    return f"{mono} {real} {mono + 1000} {real + 1000} {exit_code}\n"


def fill_rows(frames, stall_at, stall_ms, every=250, size=1000, again=()):
    """A fill whose frames land every `every` ms, the frame after `stall_at` ms held `stall_ms` longer."""
    lines, t = [(0, "dial", None, None, "conn=0"), (40, "fill", None, None, "")], 40
    for i in range(frames):
        t += every + (stall_ms if t < stall_at <= t + every else 0)
        lines.append((t, "last_byte", i, size, ""))
        if i in again:
            lines.append((t + 1, "again", i, size, ""))
    return rust_rows(lines)


class Plan(unittest.TestCase):
    def test_each_round_holds_each_arm_and_cycle_once_in_a_seeded_order(self):
        plan = bc.orders(15, 7)
        self.assertEqual(len(plan), 15)
        for order in plan:
            self.assertEqual(sorted(order), sorted((a, c) for a in bc.ARMS for c in bc.CYCLES))
        self.assertEqual(plan, bc.orders(15, 7))
        self.assertNotEqual(plan, bc.orders(15, 8))

    def test_a_subset_of_arms_and_cycles_plans_only_those_tries(self):
        for order in bc.orders(6, 7, ("reconnect", "move"), ("fill",)):
            self.assertEqual(sorted(order), [("move", "fill"), ("reconnect", "fill")])

    def test_the_client_cuts_at_the_change_and_restores_after_its_kinds_time(self):
        args = bc.client_args("reconnect", "fill", "both", "https://h/", "ab", "/r", 101, 100)
        switches = [args[i + 1] for i, x in enumerate(args) if x == "--switch"]
        self.assertEqual([s.split("=", 1)[0] for s in switches], ["3000", "8000"])
        self.assertEqual(shlex.split(switches[0].split("=", 1)[1])[-1], f"{bc.WIFI_OFF}; svc data disable")
        self.assertEqual(args[args.index("--mode") + 1], "reconnect")
        self.assertEqual(args[args.index("--standby") + 1], "100")

    def test_a_kind_with_no_restore_cuts_once_and_a_start_off_wifi_has_no_standby(self):
        args = bc.client_args("move", "read", "back", "https://h/", "ab", "/r", 100, None)
        self.assertEqual(args.count("--switch"), 1)
        self.assertNotIn("--standby", args)
        self.assertEqual(args[args.index("--mode") + 1], "migrate")
        self.assertEqual(args[args.index("--pace-ms") + 1], "1000")


class Reading(unittest.TestCase):
    def test_a_change_adds_the_longest_gap_over_its_window_less_the_usual_gap_before(self):
        t = bc.from_rust(bc.rust_events_text(fill_rows(60, 3000, 700)), bc.cuts_text(cut_line(3000)))
        self.assertEqual(t["cuts"], [3000.0])
        self.assertEqual(bc.wait_at_change(t), (700, 250))

    def test_a_gap_past_the_window_is_not_the_changes(self):
        t = bc.from_rust(bc.rust_events_text(fill_rows(200, 3000 + bc.WINDOW_MS + 1000, 5000)), bc.cuts_text(cut_line(3000)))
        self.assertEqual(bc.wait_at_change(t), (0, 250))

    def test_frames_whole_twice_give_the_bytes_sent_for_each_byte_needed(self):
        t = bc.from_rust(bc.rust_events_text(fill_rows(50, 3000, 0, again=(12,))), bc.cuts_text(cut_line(3000)))
        self.assertEqual((t["twice_bytes"], t["needed_bytes"]), (1000, 50000))

    def test_the_pages_cuts_are_put_on_its_clock_by_its_clock_pairs(self):
        result = {"issuedAt": 100, "frames": [{"i": i, "at": 100 + 250 * (i + 1)} for i in range(60)],
                  "clock": [{"wall": 1_000_100, "at": 100}, {"wall": 1_000_300, "at": 300}], "resumedAt": [9]}
        t = bc.from_page(result, bc.cuts_text(cut_line(0, realtime_ms=1_003_000)))
        self.assertEqual(t["cuts"], [3000.0])
        self.assertEqual(t["redials"], 1)

    def test_a_try_off_its_start_failed_or_with_a_cut_missing_is_void(self):
        cuts = bc.cuts_text(cut_line(3000))
        good = {"arm": "page", "start": {}, "result": {}, "network": "wifi"}
        self.assertIsNone(bc.void(good, cuts, "lost"))
        self.assertEqual(bc.void({**good, "network": "wifi"}, cuts, "back"), "started on wifi")
        self.assertEqual(bc.void(good, [], "lost"), "a cut missing or failed")
        self.assertEqual(bc.void(good, cuts, "silent"), "a cut missing or failed")
        self.assertEqual(bc.void(good, bc.cuts_text(cut_line(3000, exit_code=1)), "lost"), "a cut missing or failed")
        self.assertEqual(bc.void({"arm": "move", "start": {}, "exit": 2}, cuts, "lost"), "exit 2")
        self.assertEqual(bc.void({**good, "start": {"why": "start not WIFI in 90 s"}}, cuts, "lost"), "start not WIFI in 90 s")

    def test_a_client_that_did_not_finish_failed_and_waits_longer_than_any_that_did(self):
        timed_out = {"arm": "move", "start": {}, "exit": 1, "stderr": "Error: timed out after 120 s"}
        self.assertIsNone(bc.void(timed_out, bc.cuts_text(cut_line(3000)), "lost"))
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "rows"))
            with open(os.path.join(d, "rows", "t.cuts"), "w") as f:
                f.write(cut_line(3000))
            row = {**timed_out, "cycle": "fill", "cuts": "t.cuts"}
            self.assertEqual(bc.read_try(d, row, "lost")["failed"], "not done in 120 s")
        page = {"arm": "page", "start": {}, "result": None, "why": "not done in 120 s", "network": "wifi"}
        self.assertIsNone(bc.void(page, bc.cuts_text(cut_line(3000)), "lost"))
        self.assertEqual(bc.void({**page, "why": "never ready"}, bc.cuts_text(cut_line(3000)), "lost"), "never ready")
        self.assertEqual(bc.difference(float("inf"), 20000), float("inf"))
        self.assertEqual(bc.difference(float("inf"), float("inf")), 0)

    def test_a_frame_missing_fails_the_try(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "rows"))
            with open(os.path.join(d, "rows", "t.tsv"), "w") as f:
                f.write(fill_rows(59, 3000, 0))
            with open(os.path.join(d, "rows", "t.cuts"), "w") as f:
                f.write(cut_line(3000))
            row = {"arm": "reconnect", "cycle": "fill", "start": {}, "exit": 0, "rows": "t.tsv", "cuts": "t.cuts"}
            self.assertEqual(bc.read_try(d, row, "lost")["failed"], "59 of 60 frames whole")

    def test_most_rounds_decide_and_exactly_100_ms_is_not_within(self):
        self.assertEqual(bc.verdict([0] * 12 + [300] * 3), "within 0.1 s")
        self.assertEqual(bc.verdict([0] * 11 + [300] * 4), "not decided at this n")
        self.assertEqual(bc.verdict([100] * 12 + [0] * 3), "longer")
        self.assertEqual(bc.verdict([-100] * 12 + [0] * 3), "shorter")

    def test_read_pairs_each_arm_with_its_rounds_reconnect(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "rows"))
            tries = [{"kind": "lost", "seed": 1, "plan": []}]
            for n, (arm, stall) in enumerate((("reconnect", 400), ("move", 150))):
                with open(os.path.join(d, "rows", f"{n}.tsv"), "w") as f:
                    f.write(fill_rows(60, 3000, stall))
                with open(os.path.join(d, "rows", f"{n}.cuts"), "w") as f:
                    f.write(cut_line(3000))
                tries.append({"try": n, "round": 0, "arm": arm, "cycle": "fill", "start": {}, "exit": 0,
                              "rows": f"{n}.tsv", "cuts": f"{n}.cuts"})
            with open(os.path.join(d, "tries.jsonl"), "w") as f:
                f.write("".join(json.dumps(t) + "\n" for t in tries))
            out = io.StringIO()
            with redirect_stdout(out):
                bc.read(bc.argparse.Namespace(dir=d))
            lines = [json.loads(x) for x in out.getvalue().splitlines()]
            move = next(x for x in lines if x.get("arm") == "move" and x.get("cycle") == "fill" and "verdict" in x)
            self.assertEqual(move["diffs"], [-250])
            self.assertEqual([x["wait"] for x in lines if "try" in x], [400, 150])


class Relay(unittest.TestCase):
    def test_a_rebind_gives_the_server_a_new_source_port_and_replies_still_reach_the_client(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        server.bind(("127.0.0.1", 0))
        server.settimeout(2)
        ports = [socket.socket(socket.AF_INET, socket.SOCK_DGRAM) for _ in range(2)]
        for s in ports:
            s.bind(("127.0.0.1", 0))
        listen, control = (s.getsockname()[1] for s in ports)
        for s in ports:
            s.close()
        log = io.StringIO()
        threading.Thread(target=relay.serve, args=(listen, server.getsockname()[1], control, log), daemon=True).start()
        time.sleep(0.2)
        client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        client.settimeout(2)
        client.sendto(b"one", ("127.0.0.1", listen))
        data, first = server.recvfrom(64)
        server.sendto(b"back", first)
        self.assertEqual(client.recvfrom(64)[0], b"back")
        socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b"rebind", ("127.0.0.1", control))
        time.sleep(0.2)
        client.sendto(b"two", ("127.0.0.1", listen))
        data, second = server.recvfrom(64)
        self.assertEqual(data, b"two")
        self.assertNotEqual(first[1], second[1])
        server.sendto(b"again", second)
        self.assertEqual(client.recvfrom(64)[0], b"again")
        self.assertEqual(json.loads(log.getvalue())["ports"], [second[1]])


if __name__ == "__main__":
    unittest.main()
