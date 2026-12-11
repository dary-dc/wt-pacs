#!/usr/bin/env python3
"""lab/host/outage.py: each outage is cut a fixed time after a new view session opens, the next waits for a session
opened after the last one settled, and the profile is always cleared."""
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import outage  # noqa: E402


def fake_docker(d):
    """`docker` on PATH: one `server` container whose /tmp/path.jsonl is `<d>/path.jsonl`; path-stats.sh's rename
    empties it, as the container's `mv` starts a new file."""
    rows = Path(d, "path.jsonl")
    Path(d, "docker").write_text(f"""#!/usr/bin/env python3
import re, sys
from pathlib import Path
args = sys.argv[1:]
rows = Path({str(rows)!r})
if args[0] == "ps":
    print("c0ffee" if "label=com.docker.compose.service=server" in args else "")
elif args[0] == "exec":
    text = rows.read_bytes() if rows.exists() else b""
    tail = re.search(r"tail -c \\+(\\d+)", args[-1])
    if tail:
        sys.stdout.buffer.write(text[int(tail.group(1)) - 1:])
    else:
        sys.stdout.buffer.write(text)
        rows.write_bytes(b"")
""")
    Path(d, "docker").chmod(0o755)
    return rows


def fake_helper(d):
    """The egress helper link-profile.sh calls: each call logged as `<utc ms> <args>`."""
    Path(d, "helper").write_text(f"""#!/usr/bin/env bash
echo "$(date +%s%3N) $*" >>{str(Path(d, 'helper.log'))!r}
""")
    Path(d, "helper").chmod(0o755)


def row(sid, closed=False, opened=None):
    now = outage.now_ms()
    t_ms = 0 if opened is None else now - opened
    return json.dumps({"session_id": sid, "t_ms": t_ms, "unix_ms": now, "closed": closed}) + "\n"


def calls(d):
    log = Path(d, "helper.log")
    lines = log.read_text().splitlines() if log.exists() else []
    return [(int(c.split()[0]), c.split()[1:]) for c in lines]


def wait_for(d, word, count):
    while sum(1 for _, c in calls(d) if c[0] == word) < count:
        time.sleep(0.02)


def env(d, results):
    return {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "RESULTS": results, "EGRESS_PROFILE": str(Path(d, "helper"))}


def test_only_lengths_and_the_three_waits_are_taken():
    assert outage.parsed(["lengths=3:300:5", "lead_ms=2500"])["lengths"] == [3, 300, 5]
    for bad in (["lengths="], ["lengths=0"], ["lengths=3601"], ["lengths=3;5"], ["lengths=3,5"], ["lengths=3", "lead_ms=-1"], ["lengths=3", "x=1"], []):
        try:
            outage.parsed(bad)
        except ValueError:
            continue
        raise AssertionError(f"{bad} was taken")


def test_a_list_of_lengths_passes_the_runners_argument_check():
    """The runner refuses a job whose argument holds a character outside runner.ARG, so the list's separator must be in it."""
    import runner
    word = "lengths=3:300:5:60"
    assert runner.ARG.fullmatch(word) and outage.parsed([word])["lengths"] == [3, 300, 5, 60]


def test_each_cut_follows_a_new_session_by_its_lead_and_neither_the_resume_nor_an_older_session_starts_the_next():
    """The hit visit's resume opens after the link is back, and an older session can still write a row after the
    settle: only a session opened after the settle starts the next outage."""
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as results:
        rows = fake_docker(d)
        fake_helper(d)
        before = outage.now_ms() - 60_000

        def write(text):
            with rows.open("a") as f:
                f.write(text)

        def client():
            time.sleep(0.5)
            write(row(1))
            wait_for(d, "clear", 1)
            time.sleep(0.2)
            write(row(2))  # the resume, after the link's return
            time.sleep(0.3)
            write(row(1, closed=True) + row(2, closed=True))
            while not Path(results, "outage.jsonl").exists() or not Path(results, "outage.jsonl").read_text():
                time.sleep(0.02)  # the first outage logged: its rows collected, the next trigger armed
            write(row(0, opened=before))  # a session from before the job, still open
            time.sleep(0.5)
            write(row(3))
            wait_for(d, "clear", 2)
            write(row(3, closed=True))

        writer = threading.Thread(target=client)
        writer.start()
        r = subprocess.run(["bash", HERE / "outage.sh", "lengths=1:1", "lead_ms=400", "wait_s=10", "settle_s=5"],
                           capture_output=True, text=True, env=env(d, results), timeout=60)
        writer.join()
        assert r.returncode == 0, r
        log = [json.loads(line) for line in Path(results, "outage.jsonl").read_text().splitlines()]
        assert [x["session"] for x in log] == [1, 3], log
        for x in log:
            assert 400 <= x["cut_at"] - x["opened"] < 600, x
        assert [c for _, c in calls(d) if c[0] == "apply"] == [["apply", "outage", "61"]] * 2, calls(d)
        applied = [t for t, c in calls(d) if c[0] == "apply"]
        for t, x in zip(applied, log):
            assert 0 <= t - x["cut_at"] < 500, (t, x)
        profile = Path(results, "outage-00-1s", "profile.csv").read_text().splitlines()
        assert [p.split(",")[0] for p in profile] == ["event", "applied", "cleared"], profile


def test_a_session_opened_during_the_rest_neither_starts_the_next_cut_nor_leaves_the_cut_s_rows():
    """After a long cut the hit visit resumes on a new session well after the link is back: with rest_s, sessions opened
    in the rest are collected with that cut, and only one opened after it starts the next."""
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as results:
        rows = fake_docker(d)
        fake_helper(d)

        def write(text):
            with rows.open("a") as f:
                f.write(text)

        def client():
            time.sleep(0.5)
            write(row(1))
            wait_for(d, "clear", 1)
            time.sleep(0.3)
            write(row(1, closed=True))
            time.sleep(0.5)
            write(row(2))  # the resume, opened when every earlier session has closed
            time.sleep(0.3)
            write(row(2, closed=True))
            while not Path(results, "outage.jsonl").exists() or not Path(results, "outage.jsonl").read_text():
                time.sleep(0.02)
            write(row(3))
            wait_for(d, "clear", 2)
            write(row(3, closed=True))

        writer = threading.Thread(target=client, daemon=True)
        writer.start()
        r = subprocess.run(["bash", HERE / "outage.sh", "lengths=1:1", "lead_ms=0", "wait_s=10", "rest_s=2", "settle_s=5"],
                           capture_output=True, text=True, env=env(d, results), timeout=60)
        writer.join(timeout=10)
        assert r.returncode == 0, r
        log = [json.loads(line) for line in Path(results, "outage.jsonl").read_text().splitlines()]
        assert [x["session"] for x in log] == [1, 3], log
        assert log[0]["settled"] - log[0]["back"] >= 2000, log[0]
        collected = {json.loads(line)["session_id"] for line in Path(results, "outage-00-1s", "server.jsonl").read_text().splitlines()}
        assert collected == {1, 2}, collected


def test_the_runner_s_timeout_during_a_cut_still_clears_the_profile():
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as results:
        rows = fake_docker(d)
        fake_helper(d)
        job = subprocess.Popen(["timeout", "3", "bash", HERE / "outage.sh", "lengths=60", "lead_ms=0"], env=env(d, results))
        time.sleep(0.5)
        rows.write_text(row(1))
        job.wait(timeout=20)
        words = [c[0] for _, c in calls(d)]
        assert words[:1] == ["apply"] and words[-1] == "clear", words
        assert calls(d)[-1][0] - calls(d)[0][0] < 4000, calls(d)


def test_no_session_cuts_nothing_and_fails():
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as results:
        fake_docker(d)
        fake_helper(d)
        r = subprocess.run(["bash", HERE / "outage.sh", "lengths=1", "wait_s=1"], capture_output=True, text=True, env=env(d, results), timeout=30)
        assert r.returncode == 1 and "no session" in r.stdout, r
        assert calls(d) == [], calls(d)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print(f"ok {name}")
