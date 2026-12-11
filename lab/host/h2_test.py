#!/usr/bin/env python3
"""lab/host/h2.py: the job refuses a plan over its budget or outside its profiles; each segment's blocks run in §8.1.1's order,
BBR's route only in bbr blocks and to the runner alone, S's stock config only in stock blocks; a second peer stops the run;
no address leaves the host; H's sockets are read with their controller and round trips."""
import json
import tempfile
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h2  # noqa: E402


def refused(args):
    try:
        h2.parsed(args)
    except ValueError:
        return True
    return False


def test_plan_parsed_and_bounded():
    """Profiles of the helper only, a series, a warm-up; a plan whose blocks and switches pass the runner's budget is refused."""
    assert h2.parsed(["warm_s=30", "clean-40=90", "loss1-40=120", "usb_cine"]) == (30, [("clean-40", 90), ("loss1-40", 120)], ["usb_cine"])
    for args in (["warm_s=30", "wifi=90", "usb_cine"], ["clean-40=90", "usb_cine"], ["warm_s=30", "usb_cine"],
                 ["warm_s=30", "clean-40=90"], ["warm_s=30", "clean-40=x", "usb_cine"], ["warm_s=30", "clean-40=90", "a b"],
                 ["warm_s=30", "loss3-40=800", "usb_cine"]):
        assert refused(args), args
    assert h2.planned_s(30, [("loss3-40", 800)]) == 30 + 4 * 860


def test_blocks_order():
    """cubic, bbr, bbr, cubic; clean-40 adds the two stock blocks between the bbr ones."""
    assert h2.blocks("loss1-40") == ["cubic", "bbr", "bbr", "cubic"]
    assert h2.blocks("clean-40") == ["cubic", "bbr", "stock", "stock", "bbr", "cubic"]


def test_config_logs_peer_and_tls_and_stock_drops_the_tuning():
    """The log names each request's peer and TLS version (SC1); S-stock is S without its two tuned lines and nothing else."""
    tuned, stock = h2.config(False), h2.config(True)
    assert "$remote_addr $server_protocol $ssl_protocol" in tuned and h2.LOG_FORMAT not in tuned
    for line in h2.STOCK_LINES:
        assert line in tuned and line not in stock
    assert len(tuned) - len(stock) == sum(map(len, h2.STOCK_LINES))


SS = """0      0      [::ffff:10.0.0.5]:4434 [::ffff:203.0.113.7]:51234
\t cubic wscale:7,7 rto:204 rtt:120.5/3.1 ato:40 mss:1448 cwnd:10 minrtt:118.2 send 9.6Mbps
0      0      10.0.0.5:4434 198.51.100.9:40000
\t bbr wscale:7,7 rto:300 rtt:80/2 mss:1448 minrtt:79.9
"""


def test_sockets_read_with_controller_and_rtt_peer_named_only():
    """Each socket's controller, rtt and minrtt; its peer only runner or other."""
    rows = h2.sockets(SS, "203.0.113.7")
    assert rows == [{"peer": "runner", "cc": "cubic", "rtt_ms": 120.5, "minrtt_ms": 118.2},
                    {"peer": "other", "cc": "bbr", "rtt_ms": 80.0, "minrtt_ms": 79.9}]
    assert "203.0.113" not in json.dumps(rows)


def test_sample_writes_only_the_runners_sockets_and_skips_a_sample_without_one():
    """One line a sample holding the runner's sockets only; a sample with none of the runner's writes nothing."""
    outputs = iter([SS, SS.split("\n", 2)[2], ""])
    stop = type("Stop", (), {"n": 0, "wait": lambda self, s: (setattr(self, "n", self.n + 1), self.n > 3)[1]})()
    run, h2.subprocess.run = h2.subprocess.run, lambda *a, **k: type("R", (), {"stdout": next(outputs)})()
    try:
        with tempfile.TemporaryDirectory() as d:
            h2.sample(stop, Path(d, "ss.jsonl"), type("H", (), {"runner": "203.0.113.7"})())
            rows = [json.loads(line) for line in Path(d, "ss.jsonl").read_text().splitlines()]
    finally:
        h2.subprocess.run = run
    assert [[s["peer"] for s in r["sockets"]] for r in rows] == [["runner"]]


def test_scrubbed_log_names_no_address():
    data = b'1765400000.123 203.0.113.7 HTTP/2.0 TLSv1.3 200 1200 0.010 "GET /h3/k0.bin"\n1765400000.200 10.0.0.9 HTTP/1.1 TLSv1.3 200 5 0.001 "GET /h3/"\n'
    text = h2.scrubbed(data, "203.0.113.7").decode()
    assert "203.0.113" not in text and "10.0.0.9" not in text
    assert text.splitlines()[0] == "1765400000.123 runner HTTP/2.0 TLSv1.3 200 1200" and " other " in text.splitlines()[1]


class FakeHost:
    """Records each call the segment makes of the host."""

    def __init__(self):
        self.calls, self.runner, self.since, self.conf = [], None, None, "conf"

    def announce(self, segment, profile, kind):
        self.calls.append(("announce", kind))

    def profile(self, name, deadline_s):
        self.calls.append(("profile", name))

    def end_profile(self, segment, name):
        self.calls.append(("end_profile", name))

    def helper_run(self, *args):
        self.calls.append(args)

    def block(self, kind, runner, deadline_s):
        self.calls.append(("block", kind, runner))
        return {"w": [kind], "available": "reno cubic bbr"}


def run_segment(lines, profile="clean-40", host=None):
    host = host or FakeHost()
    reloads = []
    h2.time.sleep, h2.h3.reload = (lambda s: None), (lambda conf, config: reloads.append("stock" if h2.STOCK_LINES[0] not in config else "tuned"))
    with tempfile.TemporaryDirectory() as d:
        log, out = Path(d, "access.log"), Path(d, "switch.jsonl")
        log.write_text("".join(f"{9e12 / 1000 + i} {peer} rest\n" for i, peer in enumerate(lines)))
        with open(out, "w") as switches:
            h2.segment(host, 0, profile, 90, 30, log, switches)
        return host, reloads, [json.loads(line) for line in out.read_text().splitlines()]


def test_segment_switches_in_order_bbr_route_only_in_bbr_blocks():
    """The runner read from the warm-up; each block logged in order; W and H switched every block, the route only for bbr
    (the block gets the runner), S's stock config in and out around the stock blocks."""
    host, reloads, rows = run_segment(["203.0.113.7", "203.0.113.7"])
    assert host.runner == "203.0.113.7"
    assert [r["kind"] for r in rows] == h2.blocks("clean-40") and [r["block"] for r in rows] == list(range(6))
    assert all(r["end"] >= r["start"] for r in rows) and rows[0]["available"] == "reno cubic bbr"
    assert [c for c in host.calls if c[0] == "block"] == [("block", k, "203.0.113.7") for k in h2.blocks("clean-40")]
    assert reloads == ["stock", "stock", "tuned"]
    announced = [c[1] for c in host.calls if c[0] == "announce"]
    assert announced == ["warm", *h2.blocks("clean-40")], announced
    assert host.calls.index(("announce", "stock")) > host.calls.index(("block", "stock", "203.0.113.7"))
    assert host.calls[0] == ("profile", "clean-40") and host.calls[-2:] == [("route-clear",), ("end_profile", "clean-40")]


def test_second_peer_or_none_stops_the_run():
    """Two addresses, an IPv6 one or none in the warm-up stop the segment before any block."""
    for lines in (["203.0.113.7", "198.51.100.9"], [], ["2001:db8::1"]):
        try:
            host, _, _ = run_segment(lines)
        except RuntimeError as e:
            assert "peer addresses" in str(e) and "203.0" not in str(e)
            continue
        raise AssertionError(f"ran with {lines}")
    host = FakeHost()
    host.runner, host.since = "203.0.113.7", 0
    try:
        run_segment(["203.0.113.7", "198.51.100.9"], "loss1-40", host)
    except RuntimeError:
        assert not [c for c in host.calls if c[0] == "block"]
    else:
        raise AssertionError("a later segment ran with a second peer")


def test_host_block_routes_bbr_to_the_runner_only_in_bbr_blocks():
    """Every block clears the route first; only a bbr block adds BBR's route, to the runner, and gives W `--congestion bbr`;
    the others name `cubic-restart`, since the release's default is bbr."""
    with tempfile.TemporaryDirectory() as d:
        calls = Path(d, "calls")
        helper = Path(d, "helper")
        helper.write_text(f"#!/bin/sh\necho \"$*\" >> {calls}\n")
        helper.chmod(0o755)
        served = []

        class Deploy:
            def __init__(self, src, stats):
                pass

            def serve(self, flags, scratch):
                served.append(flags)

        h2.Deploy, h2.h3.docker = Deploy, lambda *a, **k: type("R", (), {"stdout": ""})()
        host = h2.Host({"EGRESS_PROFILE": str(helper), "LAB_SRC": d}, d, d, "conf")
        for kind in ("cubic", "bbr", "stock"):
            host.block(kind, "203.0.113.7", 200)
        assert calls.read_text().splitlines() == ["route-clear", "route-clear", "route-bbr 203.0.113.7 200", "route-clear"]
        restart = ["--congestion", "cubic-restart"]
        assert served == [restart, ["--congestion", "bbr"], restart]
        Path(d, "srv/h3").mkdir(parents=True)
        host.conf = Path(d, "h3.conf")
        host.announce(2, "loss1-40", "bbr")
        assert json.loads(Path(d, "srv/h3/segment.json").read_text()) == {"segment": 2, "profile": "loss1-40", "kind": "bbr"}


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print(f"ok {name}")
