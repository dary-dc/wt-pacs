#!/usr/bin/env python3
"""ledger.py against a throwaway origin: claims, lost races, resumes, heartbeats and one DONE.log line per finish."""
import os, re, shutil, stat, subprocess, sys, tempfile
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.environ.get("LEDGER_PY", os.path.join(HERE, "ledger.py"))
BRANCH = "claude/work-ledger"
A_ID, B_ID = "session_01aaaaaaaaaaaaaaaaSESSIONA", "session_01bbbbbbbbbbbbbbbbSESSIONB"

QUEUE = """# test queue

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| ONE | 01-01 00:00 | — | x | 12-31 23:00 |
| TWO | 01-01 00:00 | — | x | 12-31 23:00 |
| THREE | 01-01 00:00 | — | x | 12-31 23:00 |
| FAB (Fable) | 01-01 00:00 | — | x | 12-31 23:00 |
| OLD | 01-01 00:00 | — | x | 12-31 23:00 |
| FIN | 01-01 00:00 | — | x | 12-31 23:00 |
| BLK | 01-01 00:00 | — | x | 12-31 23:00 |

## Briefs

### ONE

The first brief.

### TWO

The second brief.
"""
STALLED = """state: started
started: 2026-12-01 10:00 UTC
heartbeat: 2026-12-01 11:00 UTC
by: OLDsessn
outputs: claude/old-branch abc1234

## Resume

2026-12-01 11:00 UTC: halfway. Next: the second half.

## Result
"""
BLK = "state: blocked\nstarted: 2026-12-01 10:00 UTC\nheartbeat: 2026-12-01 11:00 UTC\nby: BLKsessn\noutputs: x\n\n## Resume\n\n## Result\n\nwhy\n"
FIN = "state: done\nstarted: 2026-12-01 10:00 UTC\nheartbeat: 2026-12-01 11:00 UTC\nby: FINsessn\noutputs: x\n\n## Resume\n\n## Result\n\nok\n"


def sh(*args, cwd, env=None, check=True):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, env=env)
    if check and r.returncode:
        raise AssertionError(f"{args}: {r.stdout}{r.stderr}")
    return r


class Origin:
    def __init__(self):
        self.root = tempfile.mkdtemp()
        self.bare = os.path.join(self.root, "origin.git")
        sh("git", "init", "-q", "--bare", self.bare, cwd=self.root)
        seed = self.clone("seed")
        files = {"docs/lines/coordination.md": "## Queue files\n\n* `docs/queue-test.md`, closes 2099-12-31 23:59 UTC\n\n## Next\n",
                 "docs/queue-test.md": QUEUE, "docs/queue/due.py": open(os.path.join(HERE, "due.py")).read(),
                 "docs/queue/DONE.log": "2026-12-01 09:00 UTC EARLIER done\n",
                 "docs/queue/OLD.md": STALLED, "docs/queue/FIN.md": FIN, "docs/queue/BLK.md": BLK}
        for p, c in files.items():
            os.makedirs(os.path.dirname(os.path.join(seed, p)), exist_ok=True)
            open(os.path.join(seed, p), "w").write(c)
        sh("git", "add", "-A", cwd=seed)
        sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "seed", cwd=seed)
        sh("git", "push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}", cwd=seed)
        self.a, self.b = self.clone("a"), self.clone("b")

    def push(self, files):
        seed = os.path.join(self.root, "seed")
        sh("git", "pull", "-q", "origin", BRANCH, cwd=seed)
        for p, c in files.items():
            open(os.path.join(seed, p), "w").write(c)
        sh("git", "add", "-A", cwd=seed)
        sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "edit", cwd=seed)
        sh("git", "push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}", cwd=seed)

    def clone(self, name):
        d = os.path.join(self.root, name)
        sh("git", "clone", "-q", self.bare, d, cwd=self.root)
        return d

    def ledger(self, clone, sid, *args, check=True):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CLAUDE_CODE_"))}
        env["CLAUDE_CODE_REMOTE_SESSION_ID"] = sid
        return sh(sys.executable, "-I", LEDGER, *args, cwd=clone, env=env, check=check)

    def file(self, path):
        r = sh("git", "show", f"{BRANCH}:{path}", cwd=self.bare, check=False)
        return r.stdout if r.returncode == 0 else None

    def hook(self, clone, script):
        """A pre-push hook that runs each line of script once, one per push, before the push reaches origin."""
        path = os.path.join(clone, ".git", "hooks", "pre-push")
        steps = os.path.join(clone, ".git", "steps")
        open(steps, "w").write(script)
        open(path, "w").write(f"""#!/bin/sh
unset $(env | sed -n 's/^\\(GIT_[A-Z_]*\\)=.*/\\1/p')
line=$(head -n1 {steps}); [ -n "$line" ] || exit 0
sed -i 1d {steps}
cd {self.a} && CLAUDE_CODE_REMOTE_SESSION_ID={A_ID} {sys.executable} -I {LEDGER} $line >/dev/null
exit 0
""")
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)

    def close(self):
        shutil.rmtree(self.root)


def header(text):
    return dict(re.findall(r"^(\w+): (.*)$", text.split("\n## ")[0], re.M))


def recent(stampline):
    t = datetime.strptime(stampline, "%Y-%m-%d %H:%M UTC").replace(tzinfo=timezone.utc)
    return abs((datetime.now(timezone.utc) - t).total_seconds()) < 180


def test_take_first_due():
    """take with no row claims the first due row: the five fields, both headings, times from the clock, by: from the session."""
    o = Origin()
    try:
        out = o.ledger(o.a, A_ID, "take").stdout
        h = header(o.file("docs/queue/ONE.md"))
        assert list(h) == ["state", "started", "heartbeat", "by", "outputs"], h
        assert h["state"] == "started" and h["by"] == A_ID[-8:] and h["started"] == h["heartbeat"] and recent(h["started"]), h
        assert "## Resume" in o.file("docs/queue/ONE.md") and "## Result" in o.file("docs/queue/ONE.md")
        assert "| ONE |" in out and "The first brief." in out, out
        log = sh("git", "log", "-1", "--format=%an <%ae>|%cn|%s", BRANCH, cwd=o.bare).stdout.strip()
        assert log == "dary-dc <crespoydelgado@gmail.com>|dary-dc|ONE: claim", log
    finally:
        o.close()


def test_lost_race_moves_once():
    """Two takes of one row: the one whose push lands first keeps it; the other leaves it alone and claims the next row."""
    o = Origin()
    try:
        o.hook(o.b, "take ONE\n")
        out = o.ledger(o.b, B_ID, "take").stdout
        assert header(o.file("docs/queue/ONE.md"))["by"] == A_ID[-8:]
        assert header(o.file("docs/queue/TWO.md"))["by"] == B_ID[-8:]
        assert out.count("lost:") == 1 and "claimed TWO" in out, out
        subjects = sh("git", "log", "--format=%s", BRANCH, cwd=o.bare).stdout.split("\n")
        assert subjects.count("ONE: claim") == 1, subjects
    finally:
        o.close()


def test_lost_twice_stops():
    """A second lost race ends the take: no third row is tried, nothing is written by the loser."""
    o = Origin()
    try:
        o.hook(o.b, "take ONE\ntake TWO\n")
        r = o.ledger(o.b, B_ID, "take", check=False)
        assert r.returncode == 1 and r.stdout.count("lost:") == 2, r.stdout + r.stderr
        assert o.file("docs/queue/THREE.md") is None
        assert header(o.file("docs/queue/TWO.md"))["by"] == A_ID[-8:]
    finally:
        o.close()


def test_named_row_lost_ends():
    """take ROW that loses its race does not move to another row."""
    o = Origin()
    try:
        o.hook(o.b, "take ONE\n")
        r = o.ledger(o.b, B_ID, "take", "ONE", check=False)
        assert r.returncode == 1 and "lost:" in r.stdout, r.stdout + r.stderr
        assert o.file("docs/queue/TWO.md") is None and header(o.file("docs/queue/ONE.md"))["by"] == A_ID[-8:]
    finally:
        o.close()


def test_unrelated_push_is_rebuilt():
    """A rejected push caused by another row's write is rebuilt on the new tip: both writes land."""
    o = Origin()
    try:
        o.ledger(o.a, A_ID, "take", "THREE")
        o.hook(o.b, "beat THREE meanwhile\n")
        o.ledger(o.b, B_ID, "take", "ONE")
        assert header(o.file("docs/queue/ONE.md"))["by"] == B_ID[-8:]
        assert "meanwhile" in o.file("docs/queue/THREE.md")
    finally:
        o.close()


def test_refuses_running_and_done():
    """take ROW refuses a running, a done and a blocked row and writes nothing."""
    o = Origin()
    try:
        o.ledger(o.a, A_ID, "take", "ONE")
        before = sh("git", "rev-parse", BRANCH, cwd=o.bare).stdout
        for row in ("ONE", "FIN", "BLK"):
            r = o.ledger(o.b, B_ID, "take", row, check=False)
            assert r.returncode == 1 and "lost:" in r.stdout, r.stdout
        assert sh("git", "rev-parse", BRANCH, cwd=o.bare).stdout == before
    finally:
        o.close()


def test_stalled_resume():
    """A stalled row is resumed: started and outputs kept, the old Resume kept under the claim's line and printed."""
    o = Origin()
    try:
        out = o.ledger(o.a, A_ID, "take", "OLD").stdout
        text = o.file("docs/queue/OLD.md")
        h = header(text)
        assert h["started"] == "2026-12-01 10:00 UTC" and h["outputs"] == "claude/old-branch abc1234", h
        assert h["by"] == A_ID[-8:] and h["state"] == "started" and recent(h["heartbeat"]), h
        resume = text.split("## Resume\n\n")[1]
        assert "claimed, a resume" in resume.splitlines()[0] and "halfway" in resume.splitlines()[1], resume
        assert "halfway" in out and "output branch claude/old-branch: not on origin" in out, out
    finally:
        o.close()


def test_fable_rows():
    """A Fable row is taken only by take --fable, and take --fable takes nothing else."""
    o = Origin()
    try:
        r = o.ledger(o.b, B_ID, "take", "--fable")
        assert "claimed FAB" in r.stdout and o.file("docs/queue/ONE.md") is None, r.stdout
        for row in ("ONE", "TWO", "THREE"):
            o.ledger(o.a, A_ID, "take", row)
        out = o.ledger(o.a, A_ID, "take").stdout
        assert "claimed OLD" in out, out
    finally:
        o.close()


def test_beat_only_own_row():
    """beat writes the heartbeat and the Resume line for the claiming session only."""
    o = Origin()
    try:
        o.ledger(o.a, A_ID, "take", "ONE")
        r = o.ledger(o.b, B_ID, "beat", "ONE", "not mine", check=False)
        assert r.returncode == 1 and "not mine" not in o.file("docs/queue/ONE.md")
        o.ledger(o.a, A_ID, "beat", "ONE", "step two pushed", "--outputs", "claude/one 89abcde")
        text = o.file("docs/queue/ONE.md")
        assert header(text)["outputs"] == "claude/one 89abcde", text
        assert text.split("## Resume\n\n")[1].splitlines()[0].endswith("UTC: step two pushed"), text
    finally:
        o.close()


def test_done_one_line():
    """done writes the state, the Result and one DONE.log line; a second done writes nothing; a race rebuilds without doubling."""
    o = Origin()
    try:
        o.ledger(o.a, A_ID, "take", "ONE")
        o.ledger(o.a, A_ID, "take", "TWO")
        res = os.path.join(o.root, "result.txt")
        open(res, "w").write("Two lines\nof result.\n")
        o.hook(o.a, "beat TWO meanwhile\n")
        o.ledger(o.a, A_ID, "done", "ONE", "--state", "done", "--result", res, "--outputs", "claude/x 1234567")
        o.ledger(o.a, A_ID, "done", "ONE", "--state", "done", "--result", res)
        log = o.file("docs/queue/DONE.log").splitlines()
        assert [l for l in log if " ONE " in l + " "] and len([l for l in log if l.endswith(" ONE done")]) == 1, log
        assert log[0] == "2026-12-01 09:00 UTC EARLIER done" and len(log) == 2, log
        text = o.file("docs/queue/ONE.md")
        assert header(text)["state"] == "done" and header(text)["outputs"] == "claude/x 1234567", text
        assert text.rstrip().endswith("Two lines\nof result."), text
        assert "meanwhile" in o.file("docs/queue/TWO.md")
    finally:
        o.close()


def test_racing_finishes_keep_both_lines():
    """B's done of ONE is rejected once by A's done of TWO; the rebuilt push keeps A's DONE.log line and adds B's."""
    o = Origin()
    try:
        o.ledger(o.b, B_ID, "take", "ONE")
        o.ledger(o.a, A_ID, "take", "TWO")
        res = os.path.join(o.root, "result.txt")
        open(res, "w").write("x\n")
        o.hook(o.b, f"done TWO --state done --result {res}\n")
        o.ledger(o.b, B_ID, "done", "ONE", "--state", "done", "--result", res)
        log = o.file("docs/queue/DONE.log").splitlines()
        assert log[0].endswith(" EARLIER done") and len(log) == 3, log
        assert log[1].endswith(" TWO done") and log[2].endswith(" ONE done"), log
    finally:
        o.close()


def test_done_needs_own_claim():
    """done by a session that does not hold the row writes nothing."""
    o = Origin()
    try:
        o.ledger(o.a, A_ID, "take", "ONE")
        res = os.path.join(o.root, "r.txt")
        open(res, "w").write("x\n")
        r = o.ledger(o.b, B_ID, "done", "ONE", "--state", "blocked", "--result", res, check=False)
        assert r.returncode == 1 and len(o.file("docs/queue/DONE.log").splitlines()) == 1
    finally:
        o.close()


FIX_ROWS = """
| ONE-FIX | 01-01 00:00 | {fix} | x | 12-31 23:00 |
| ONE-FIX-REVIEW | 01-01 00:00 | ONE-FIX done | x | 12-31 23:00 |
| NEXT | 01-01 00:00 | {next} | x | 12-31 23:00 |
"""
OTHER = "# other\n\n## Rows\n\n| row | not before | needs | output | latest |\n| --- | --- | --- | --- | --- |\n{}\n"
TWO_FILES = ("## Queue files\n\n* `docs/queue-test.md`, closes 2099-12-31 23:59 UTC\n"
             "* `docs/queue-other.md`, closes {} UTC\n\n## Next\n")


def blocked_one(o, *flags, state="blocked"):
    """A takes ONE and ends it; returns the run and whether anything reached the ledger."""
    o.ledger(o.a, A_ID, "take", "ONE")
    before = sh("git", "rev-parse", BRANCH, cwd=o.bare).stdout
    res = os.path.join(o.root, "r.txt")
    open(res, "w").write("why\n")
    r = o.ledger(o.a, A_ID, "done", "ONE", "--state", state, "--result", res, *flags, check=False)
    return r, sh("git", "rev-parse", BRANCH, cwd=o.bare).stdout != before


def with_fix(fix, nxt):
    return QUEUE.replace("\n## Briefs", FIX_ROWS.format(fix=fix, next=nxt) + "\n## Briefs")


def test_blocked_refused_while_fix_needs_it():
    """done --state blocked is refused, naming the row, while an appended FIX needs `ROW done`; nothing is written."""
    o = Origin()
    try:
        o.push({"docs/queue-test.md": with_fix("ONE done", "ONE-FIX-REVIEW done")})
        r, wrote = blocked_one(o)
        assert r.returncode == 1 and "ONE-FIX (docs/queue-test.md)" in r.stderr and not wrote, r.stdout + r.stderr
        assert "NEXT" not in r.stderr and "ONE-FIX-REVIEW (" not in r.stderr, r.stderr
        assert header(o.file("docs/queue/ONE.md"))["state"] == "started"
    finally:
        o.close()


def test_blocked_refused_for_other_queue_file():
    """A dependant in another open listed queue file refuses the block as well."""
    o = Origin()
    try:
        o.push({"docs/lines/coordination.md": TWO_FILES.format("2099-12-31 23:59"),
                "docs/queue-other.md": OTHER.format("| ELSE | 01-01 00:00 | THREE done, ONE done | x | 12-31 23:00 |")})
        r, wrote = blocked_one(o)
        assert r.returncode == 1 and "ELSE (docs/queue-other.md)" in r.stderr and not wrote, r.stdout + r.stderr
    finally:
        o.close()


def test_blocked_accepted_when_nothing_waits():
    """Accepted when the FIX needs `—` and the next row waits on the re-review; done rows, blocked rows, closed files and
    longer names ending in the row's name do not hold it."""
    o = Origin()
    try:
        queue = with_fix("—", "ONE-FIX-REVIEW done").replace(
            "| FIN | 01-01 00:00 | — |", "| FIN | 01-01 00:00 | ONE done |").replace(
            "| BLK | 01-01 00:00 | — |", "| BLK | 01-01 00:00 | ONE done |").replace(
            "| OLD | 01-01 00:00 | — |", "| OLD | 01-01 00:00 | PRE-ONE done, ONE-B done |")
        o.push({"docs/queue-test.md": queue, "docs/lines/coordination.md": TWO_FILES.format("2026-01-01 00:00"),
                "docs/queue-other.md": OTHER.format("| ELSE | 01-01 00:00 | ONE done | x | 12-31 23:00 |")})
        r, wrote = blocked_one(o)
        assert r.returncode == 0 and wrote and header(o.file("docs/queue/ONE.md"))["state"] == "blocked", r.stderr
    finally:
        o.close()


def test_blocked_leave_waiting_and_done_unchanged():
    """--leave-waiting accepts a block whose dependants should wait for the owner; done --state done never checks."""
    for flags, st in ((("--leave-waiting",), "blocked"), ((), "done")):
        o = Origin()
        try:
            o.push({"docs/queue-test.md": with_fix("ONE done", "ONE done")})
            r, wrote = blocked_one(o, *flags, state=st)
            assert r.returncode == 0 and wrote and header(o.file("docs/queue/ONE.md"))["state"] == st, r.stderr
        finally:
            o.close()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ok")
