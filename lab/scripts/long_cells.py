#!/usr/bin/env python3
"""The BDP cap's long cells: 30 s native fills through one relay, one or two flows, a row per visit.
neighbour_cells.sh's runs, with each cell's relay arguments, a `window` poll every 250 ms, the exit tally's
sojourn, a `delay` datagram at a set time, and every drain round line the measured server logged.
The protocol: docs/transport/evidence/cubic-queue-cap.md §Cells.

    lab/scripts/long_cells.py [--rounds 6] [--first 0] [--cells CELL-LONG,...] [--arms ...] [--out rows.jsonl]
    lab/scripts/long_cells.py --plan        the visits in order, with their seeds, and nothing run
    lab/scripts/long_cells.py --trace FILE  writes the STEP-RATE trace and exits

RELAY_CPU (3) and LOAD_CPUS (0-2) pin the relay and the rest as K1 did; NO_CHRT=1 drops the relay's chrt -f 50.
"""
import argparse
import json
import os
import re
import select
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/scripts"))
import order  # noqa: E402

ARMS = ["cubic-restart", "cubic-bdp2", "cubic-bdp3"]
DWELL_MS = 30_000
POLL_S = 0.25
SEED = 20261227
MTU = 1500
STEP_RATE_TRACE = "step_rate.trace"
CELL = ["--delay-ms", "13", "--rate-kbit", "30000", "--queue-ms", "725"]
WIFI = ["--delay-ms", "5", "--rate-kbit", "30000", "--queue-ms", "240"]
NEIGHBOUR = ["--delay-ms", "28", "--rate-kbit", "5000"]
CELLS = {
    "NB20": {"relay": NEIGHBOUR + ["--queue-pkts", "20"], "neighbour": True},
    "NB500": {"relay": NEIGHBOUR + ["--queue-pkts", "500"], "neighbour": True},
    "CELL-LONG": {"relay": CELL},
    "CELL-HELD": {"relay": CELL + ["--jitter-ms", "2", "--jitter-hold-ms", "52"]},
    "WIFI-LONG": {"relay": WIFI},
    "WIFI-HELD": {"relay": WIFI + ["--jitter-ms", "1.25", "--jitter-hold-ms", "20"]},
    "STEP-RTT": {"relay": CELL, "delay": (10.0, 39)},
    "STEP-RATE": {"relay": ["--delay-ms", "13", "--trace", STEP_RATE_TRACE, "--queue-bytes", "1495000"]},
}


def step_rate_trace(path):
    """A mahimahi trace: 2 s at 3 Mbit/s then 2 s at 30, one timestamp per MTU-sized opportunity, looped by the relay."""
    stamps = []
    for start_ms, mbit in ((0, 3), (2000, 30)):
        per_ms = mbit * 1e6 / 8 / MTU / 1000
        stamps += [start_ms + 1 + int(k / per_ms) for k in range(round(2000 * per_ms))]
    Path(path).write_text("".join("%d\n" % t for t in stamps))
    return stamps


def plan(rounds, first, cells, arms):
    """Each visit in run order: links by order.py for the round, the arms by a Williams square for the round,
    one relay seed per round and link shared by every arm."""
    visits = []
    for r in range(first, rounds):
        for link in order.order(cells, r):
            prev = None
            for arm in order.order(arms, r):
                visits.append({"round": r, "cell": link, "arm": arm, "prev": prev,
                               "seed": SEED + 100 * r + list(CELLS).index(link)})
                prev = arm
    return visits


FLOW = re.compile(r"^(WINDOW )?flow client udp :(\d+) \S+ packets (\d+) bytes (\d+) sojourn p50 ([\d.]+) p99 ([\d.]+) ms")


def flows(lines, port):
    """The relay's server-to-client flow lines for one listening port: (is a window, bytes, p50 ms, p99 ms)."""
    out = []
    for line in lines:
        m = FLOW.match(line)
        if m and int(m[2]) == port:
            out.append((bool(m[1]), int(m[4]), float(m[5]), float(m[6])))
    return out


def windows(timed_lines, port, t0):
    """(end since the fill's start in s, its length in s, bytes) of each `window` poll; a poll with no line for
    the port delivered nothing."""
    out, prev = [], t0
    for t, lines in timed_lines:
        got = sum(b for is_window, b, _, _ in flows(lines, port) if is_window)
        out.append((round(t - t0, 3), round(t - prev, 3), got))
        prev = t
    return out


def mbit(windows_):
    return [(end, round(b * 8 / span / 1e6, 3) if span else 0.0) for end, span, b in windows_]


def mean_after(windows_, skip_s=2.0):
    """Mbit/s over the windows that start at or after `skip_s`."""
    kept = [(span, b) for end, span, b in windows_ if end - span >= skip_s - 1e-3]
    span = sum(s for s, _ in kept)
    return sum(b for _, b in kept) * 8 / span / 1e6 if span else 0.0


def harness_mbit(path):
    """window-harness's own fill rate, None when it wrote no result: a visit that never filled."""
    try:
        m = json.loads(Path(path).read_text())
        return round(m["fill_bytes"] * 8 / m["fill_dwell_ms"] / 1000, 3)
    except (OSError, ValueError, KeyError, ZeroDivisionError):
        return None


ANSI = re.compile(r"\x1b\[[0-9;]*m")


def drain_lines(log):
    return [ANSI.sub("", line).strip() for line in log.splitlines() if "drain round" in line]


def cmd(*parts):
    return [str(p) for p in parts]


class Visit:
    def __init__(self, bins, tmp, ports, dwell_ms):
        self.bins, self.tmp, self.ports, self.dwell_ms = bins, tmp, ports, dwell_ms
        self.load = ["taskset", "-c", os.environ.get("LOAD_CPUS", "0-2")]
        relay_cpu = ["taskset", "-c", os.environ.get("RELAY_CPU", "3")]
        self.relay_prefix = relay_cpu + ([] if os.environ.get("NO_CHRT") else ["chrt", "-f", "50"])

    def server(self, i, congestion):
        log = open(self.tmp / ("server%d.log" % i), "w")
        p = subprocess.Popen(self.load + cmd(self.bins["server"], "--port", self.ports["srv"][i], "--series",
                             self.tmp / "series.sbnd", "--cert-pem", self.tmp / "cert.pem", "--key-pem",
                             self.tmp / "key.pem", "--congestion", congestion),
                             stdout=log, stderr=subprocess.STDOUT, env={**os.environ, "RUST_LOG": "series_server=info", "NO_COLOR": "1"})
        for _ in range(100):
            if "wt_url=" in (self.tmp / ("server%d.log" % i)).read_text():
                return p
            time.sleep(0.1)
        raise SystemExit("server %d did not start: %s" % (i, (self.tmp / ("server%d.log" % i)).read_text()))

    def fill(self, i, dwell_ms):
        return subprocess.Popen(self.load + cmd(self.bins["harness"], "--url", "https://127.0.0.1:%d/" %
                                self.ports["in"][i], "--mode", "saturate", "--fill-dwell-ms", dwell_ms,
                                "--frame-count", 100, "--depth", 8, "--read-bps", 0, "--stream-mode", "per-frame",
                                "--json"), stdout=open(self.tmp / ("flow%d.json" % i), "w"), stderr=subprocess.DEVNULL)

    def run(self, v):
        c = CELLS[v["cell"]]
        n = 2 if c.get("neighbour") else 1
        servers = [self.server(0, v["arm"])] + ([self.server(1, "cubic")] if n == 2 else [])
        udp = [a for i in range(n) for a in ("--udp", "%d:%d" % (self.ports["in"][i], self.ports["srv"][i]))]
        relay = subprocess.Popen(self.relay_prefix + cmd(sys.executable, "-I", ROOT / "lab/scripts/link_impair.py",
                                 *udp, *c["relay"], "--rate-up-kbit", 0, "--self-timing", "--seed", v["seed"],
                                 "--control-port", self.ports["ctrl"]),
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=self.tmp, bufsize=1)
        lines = Lines(relay.stdout)
        if not lines.wait_for("READY", 10):
            raise SystemExit("relay did not start: %s" % lines.seen)
        ctrl = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        send = lambda m: ctrl.sendto(m.encode(), ("127.0.0.1", self.ports["ctrl"]))
        send("window")
        lines.drain(0.05)
        fills = [self.fill(i, self.dwell_ms) for i in range(n)]
        t0 = time.monotonic()
        timed, delay = [], c.get("delay")
        while any(f.poll() is None for f in fills) and time.monotonic() - t0 < self.dwell_ms / 1000 + 60:
            if not timed:
                lines.drain(POLL_S)
            if delay and time.monotonic() - t0 >= delay[0]:
                send("delay %g" % delay[1])
                delay = None
            send("window")
            timed.append((time.monotonic(), lines.drain(0.02)))
            # A reply later than the drain above arrives in the next wait, and belongs to this poll.
            next_t = t0 + POLL_S * (len(timed) + 1)
            timed[-1][1].extend(lines.drain(max(0.0, next_t - time.monotonic())))
        for f in fills:
            f.wait(timeout=120)
        relay.terminate()
        tail = lines.drain(2.0, until_eof=True)
        for s in servers:
            s.terminate()
            s.wait(timeout=10)
        ours = self.ports["in"][0]
        polls = windows(timed, ours, t0)
        total = [f for f in flows(tail, ours) if not f[0]]
        row = {**v, "mean_mbit_after_2s": round(mean_after(polls), 3), "windows_mbit": mbit(polls),
               "sojourn_p50_ms": total[-1][2] if total else None, "sojourn_p99_ms": total[-1][3] if total else None,
               "void": any("VOID" in line for line in lines.seen),
               "drain": drain_lines((self.tmp / "server0.log").read_text()),
               "relay_tally": [line for line in tail if not line.startswith("WINDOW")],
               "harness_mbit": [harness_mbit(self.tmp / ("flow%d.json" % i)) for i in range(n)]}
        if n == 2:
            row["neighbour_windows_mbit"] = mbit(windows(timed, self.ports["in"][1], t0))
        return row


class Lines:
    """A child's stdout read without blocking: what has arrived, as lines."""

    def __init__(self, stream):
        self.stream, self.seen, self.eof = stream, [], False

    def drain(self, wait_s, until_eof=False):
        got, deadline = [], time.monotonic() + wait_s
        while not self.eof:
            left = deadline - time.monotonic()
            if not select.select([self.stream], [], [], max(0.0, left))[0]:
                if left <= 0:
                    break
                continue
            line = self.stream.readline()
            if not line:
                self.eof = True
                break
            got.append(line.rstrip("\n"))
            if not until_eof and time.monotonic() >= deadline:
                break
        self.seen += got
        return got

    def wait_for(self, word, wait_s):
        deadline = time.monotonic() + wait_s
        while time.monotonic() < deadline and not self.eof:
            if any(word in line for line in self.drain(0.1)):
                return True
        return False


def build(tmp):
    target = Path(os.environ.get("CARGO_TARGET_DIR", ROOT / "target"))
    subprocess.run(["cargo", "build", "-q", "--release", "--features", "lab-levers", "-p", "series-server",
                    "-p", "pack-series"], cwd=ROOT, check=True)
    subprocess.run(["cargo", "build", "-q", "--release", "-p", "window-harness"], cwd=ROOT / "lab", check=True)
    subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
                    "-keyout", tmp / "key.pem", "-out", tmp / "cert.pem", "-days", "2", "-nodes", "-subj",
                    "/CN=localhost", "-addext", "basicConstraints=critical,CA:FALSE", "-addext",
                    "keyUsage=critical,digitalSignature", "-addext", "extendedKeyUsage=serverAuth", "-addext",
                    "subjectAltName=DNS:localhost,IP:127.0.0.1"], check=True, capture_output=True)
    (tmp / "frames").mkdir()
    for i in range(100):
        (tmp / "frames" / ("%03d.htj2k" % i)).write_bytes(os.urandom(65536))
    (tmp / "metadata.json").write_text('{"frameCount": 100}')
    subprocess.run(cmd(target / "release/pack-series", "--metadata", tmp / "metadata.json", "--frames",
                       tmp / "frames", "--output", tmp / "series.sbnd"), check=True, capture_output=True)
    step_rate_trace(tmp / STEP_RATE_TRACE)
    bins = {"server": target / "release/series-server", "harness": target / "release/window-harness"}
    missing = [str(b) for b in bins.values() if not b.exists()]
    if missing:
        sys.exit("not built: %s" % missing)
    return bins


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rounds", type=int, default=6)
    ap.add_argument("--first", type=int, default=0, help="resume: rounds FIRST..ROUNDS-1 appended to --out")
    ap.add_argument("--cells", default=",".join(CELLS))
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--out", default="long_cells.jsonl")
    ap.add_argument("--dwell-ms", type=int, default=DWELL_MS, help="a shorter fill checks the driver, never a count")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--trace")
    a = ap.parse_args()
    if a.trace:
        step_rate_trace(a.trace)
        return
    cells, arms = a.cells.split(","), a.arms.split(",")
    unknown = [c for c in cells if c not in CELLS]
    if unknown:
        sys.exit("unknown cells: %s" % unknown)
    visits = plan(a.rounds, a.first, cells, arms)
    if a.plan:
        for v in visits:
            print(json.dumps(v))
        return
    base = 34000 + int.from_bytes(os.urandom(2), "big") % 4000
    ports = {"srv": [base, base + 1], "in": [base + 2, base + 3], "ctrl": base + 4}
    with tempfile.TemporaryDirectory() as d, open(a.out, "a") as out:
        tmp = Path(d)
        run = Visit(build(tmp), tmp, ports, a.dwell_ms)
        for v in visits:
            row = run.run(v)
            out.write(json.dumps(row) + "\n")
            out.flush()
            print("round %d %-9s %-13s %6.2f Mbit/s sojourn p50 %s p99 %s ms, %d drain lines%s%s" % (
                v["round"], v["cell"], v["arm"], row["mean_mbit_after_2s"], row["sojourn_p50_ms"],
                row["sojourn_p99_ms"], len(row["drain"]), " VOID" if row["void"] else "",
                "" if None not in row["harness_mbit"] else " NO FILL"), flush=True)


if __name__ == "__main__":
    main()
