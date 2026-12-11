#!/usr/bin/env python3
"""A total loss on the product's egress during a fill: each outage cut a fixed time after a new view session opens,
on the host's clock, through link-profile.sh. docs/design/lab-host.md §10.

  outage.sh lengths=<s>:<s>... [lead_ms=<ms>] [wait_s=<s>] [rest_s=<s>] [settle_s=<s>]
"""
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = "/tmp/path.jsonl"
POLL_S = 0.2


def parsed(args):
    """{lengths, lead_ms, wait_s, rest_s, settle_s}, or a ValueError naming the bad word."""
    out = {"lengths": None, "lead_ms": 2500, "wait_s": 300, "rest_s": 0, "settle_s": 200}
    for word in args:
        key, _, value = word.partition("=")
        if key == "lengths" and all(v.isdigit() and 1 <= int(v) <= 3600 for v in value.split(":")):
            out["lengths"] = [int(v) for v in value.split(":")]
        elif key in ("lead_ms", "wait_s", "rest_s", "settle_s") and value.isdigit():
            out[key] = int(value)
        else:
            raise ValueError(f"{word}: lengths=<s>:<s>... (1 to 3600 each), lead_ms=, wait_s=, rest_s=, settle_s=")
    if not out["lengths"]:
        raise ValueError("lengths=<s>:<s>... is needed")
    return out


def now_ms():
    return int(time.time() * 1000)


class Sessions:
    """The view server's sessions as its path rows show them: when each opened and whether it has closed."""

    def __init__(self):
        self.opened, self.closed = {}, set()

    def read(self, lines):
        for line in lines:
            try:
                row = json.loads(line)
            except ValueError:
                continue  # a row cut by the read; the next read has it whole
            sid = row["session_id"]
            self.opened.setdefault(sid, row["unix_ms"] - row["t_ms"])
            if row["closed"]:
                self.closed.add(sid)

    def first_since(self, ready_ms):
        """The earliest session opened at or after `ready_ms`, as (id, opened ms), or None."""
        new = sorted((t, sid) for sid, t in self.opened.items() if t >= ready_ms)
        return (new[0][1], new[0][0]) if new else None

    def all_closed(self):
        return set(self.opened) <= self.closed


class Server:
    """The `server` container's path rows, read as they are written; collect() moves them into a results directory."""

    def __init__(self):
        self.id = subprocess.run(
            ["docker", "ps", "-q", "--filter", "label=com.docker.compose.project=wt-pacs", "--filter", "label=com.docker.compose.service=server"],
            check=True, capture_output=True, text=True).stdout.strip()
        if not self.id:
            raise RuntimeError("no running server: deploy first (lab/host/deploy.sh <commit> stats)")
        self.offset = 0
        self.tail = ""

    def lines(self):
        """Whole rows written since the last call."""
        out = subprocess.run(["docker", "exec", self.id, "sh", "-c", f"tail -c +{self.offset + 1} {ROWS} 2>/dev/null || true"],
                             check=True, capture_output=True, text=True).stdout
        self.offset += len(out.encode())
        text, _, self.tail = (self.tail + out).rpartition("\n")
        return text.splitlines()

    def collect(self, out):
        """path-stats.sh into `out`; the file it renames starts again from its first byte."""
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["bash", str(HERE / "path-stats.sh")], env={**os.environ, "RESULTS": str(out)}, check=True)
        self.offset, self.tail = 0, ""


def wait_until(ms):
    time.sleep(max(0, ms - now_ms()) / 1000)


def cut(length_s, out):
    """link-profile.sh outage <length_s>, its own process group, so a SIGTERM here reaches its trap, which clears."""
    out.mkdir(parents=True, exist_ok=True)
    child = subprocess.Popen(["bash", str(HERE / "link-profile.sh"), "outage", str(length_s)],
                             env={**os.environ, "RESULTS": str(out)}, start_new_session=True)
    try:
        return child.wait()
    finally:
        if child.poll() is None:
            os.killpg(child.pid, signal.SIGTERM)
            child.wait()


def main(args):
    try:
        plan = parsed(args)
    except ValueError as e:
        print(f"outage.sh: {e}")
        return 2
    results = Path(os.environ["RESULTS"])
    server, sessions = Server(), Sessions()
    server.collect(results / "before")
    # The runner's timeout sends SIGTERM: leaving through `finally` in cut() ends the profile's job, whose trap clears.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    log = open(results / "outage.jsonl", "a")
    ready = now_ms()
    for n, length in enumerate(plan["lengths"]):
        found = None
        while found is None and now_ms() - ready < plan["wait_s"] * 1000:
            sessions.read(server.lines())
            found = sessions.first_since(ready)
            if found is None:
                time.sleep(POLL_S)
        if found is None:
            print(f"outage {n}: no session opened in {plan['wait_s']} s; the client has stopped", flush=True)
            return 1
        sid, opened = found
        cut_at = opened + plan["lead_ms"]
        wait_until(cut_at)
        row = {"n": n, "length_s": length, "session": sid, "opened": opened, "cut_at": now_ms()}
        out = results / f"outage-{n:02d}-{length}s"
        row["profile_exit"] = cut(length, out)
        row["back"] = now_ms()
        # The rest holds the hit visit's own resume, which may open long after the link is back, out of the next trigger.
        rested = row["back"] + plan["rest_s"] * 1000
        while (now_ms() < rested or not sessions.all_closed()) and now_ms() - rested < plan["settle_s"] * 1000:
            time.sleep(POLL_S)
            sessions.read(server.lines())
        row["settled"] = now_ms()
        sessions.read(server.lines())
        server.collect(out)
        sessions = Sessions()
        log.write(json.dumps(row) + "\n")
        log.flush()
        print(f"outage {n}: {length} s, session {sid}, profile exit {row['profile_exit']}, settled {row['settled'] - row['back']} ms after the link", flush=True)
        if row["profile_exit"] != 0:
            return 1
        ready = now_ms()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
