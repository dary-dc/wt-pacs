#!/usr/bin/env python3
"""host.py against a throwaway origin with fake lab-host/jobs and lab-host/results branches."""
import json, os, shutil, stat, subprocess, sys, tempfile, time
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
HOST = os.environ.get("HOST_PY", os.path.join(HERE, "host.py"))
LEDGER, JOBS, RESULTS, PRODUCT = "claude/work-ledger", "lab-host/jobs", "lab-host/results", "claude/product"
LOCK = "docs/queue/HOST-LOCK.md"


def sh(*args, cwd, env=None, check=True):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, env=env, timeout=120)
    if check and r.returncode:
        raise AssertionError(f"{args}: {r.stdout}{r.stderr}")
    return r


def ago(minutes):
    return (datetime.now(timezone.utc) - timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M UTC")


def lock(holder, heartbeat):
    return (f"# The lab host's hold (docs/queue-2026-12-09.md §The host is one at a time)\n\nheld by: {holder}\n"
            f"since: {heartbeat}\nheartbeat: {heartbeat}\nlast: EARLIER, before\n")


class Origin:
    def __init__(self, lock_text=None):
        self.root = tempfile.mkdtemp()
        self.bare = os.path.join(self.root, "origin.git")
        sh("git", "init", "-q", "--bare", self.bare, cwd=self.root)
        self.seed = self.clone("seed")
        self.push_files(LEDGER, {LOCK: lock_text or lock("(free)", ago(300)), "docs/queue/DONE.log": ""}, orphan=True)
        self.push_files(JOBS, {"jobs/20261201-0000-old.json": "{}\n"}, orphan=True)
        self.push_files(RESULTS, {"README.md": "answers\n"}, orphan=True)
        self.push_files(PRODUCT, {"lab/host/probe.sh": "echo probe\n"}, orphan=True)
        self.product = sh("git", "rev-parse", "HEAD", cwd=self.seed).stdout.strip()
        self.a, self.b = self.clone("a"), self.clone("b")
        for c in (self.a, self.b):
            sh("git", "fetch", "-q", "origin", f"+refs/heads/{PRODUCT}:refs/remotes/origin/{PRODUCT}", cwd=c)

    def clone(self, name):
        d = os.path.join(self.root, name)
        sh("git", "clone", "-q", self.bare, d, cwd=self.root, check=False)
        return d

    def push_files(self, branch, files, orphan=False):
        s = self.seed
        if orphan:
            sh("git", "checkout", "-q", "--orphan", branch, cwd=s)
            sh("git", "rm", "-rqf", "--ignore-unmatch", ".", cwd=s)
        else:
            sh("git", "fetch", "-q", "origin", branch, cwd=s)
            sh("git", "checkout", "-q", "-B", branch, "FETCH_HEAD", cwd=s)
        for p, c in files.items():
            os.makedirs(os.path.dirname(os.path.join(s, p)) or s, exist_ok=True)
            open(os.path.join(s, p), "w").write(c)
        sh("git", "add", "-A", cwd=s)
        sh("git", "-c", "user.name=lab-host", "-c", "user.email=lab-host@invalid", "commit", "-qm", branch, cwd=s)
        sh("git", "push", "-q", "origin", f"HEAD:refs/heads/{branch}", cwd=s)

    def host(self, clone, *args, check=True, wait=4, poll=1, background=False):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CLAUDE_CODE_"))}
        env.update(HOST_WAIT_SECONDS=str(wait), HOST_POLL_SECONDS=str(poll))
        cmd = [sys.executable, "-I", HOST, *args]
        if background:
            return subprocess.Popen(cmd, cwd=clone, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return sh(*cmd, cwd=clone, env=env, check=check)

    def file(self, branch, path):
        r = sh("git", "show", f"{branch}:{path}", cwd=self.bare, check=False)
        return r.stdout if r.returncode == 0 else None

    def jobs(self):
        names = sh("git", "ls-tree", "--name-only", f"{JOBS}:jobs", cwd=self.bare).stdout.split()
        return [n[:-5] for n in names if n != "20261201-0000-old.json"]

    def answer(self, job, status, out="probe\n"):
        self.push_files(RESULTS, {f"results/{job}/status.json": json.dumps(status) + "\n",
                                  f"results/{job}/out.txt": out, f"results/{job}/files/rows.csv": "a,b\n1,2\n"})

    def hook(self, clone, command):
        """A pre-push hook that runs `host.py command` from clone a once, before the first push reaches origin."""
        path = os.path.join(clone, ".git", "hooks", "pre-push")
        flag = os.path.join(clone, ".git", "hook-ran")
        open(path, "w").write(f"""#!/bin/sh
unset $(env | sed -n 's/^\\(GIT_[A-Z_]*\\)=.*/\\1/p')
[ -e {flag} ] && exit 0
touch {flag}
cd {self.a} && {sys.executable} -I {HOST} {command} >/dev/null
exit 0
""")
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)

    def close(self):
        shutil.rmtree(self.root)


def held_by(o):
    return [l for l in o.file(LEDGER, LOCK).splitlines() if l.startswith("held by:")][0][len("held by: "):]


def wait_for_job(o, seconds=20):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        jobs = o.jobs()
        if jobs:
            return jobs[0]
        time.sleep(0.2)
    raise AssertionError("no job asked")


def test_hold_and_free():
    """hold takes a free host and keeps the title and the last line; free writes `last:` and refuses a non-holder."""
    o = Origin()
    try:
        o.host(o.a, "hold", "ROW-A")
        text = o.file(LEDGER, LOCK)
        assert held_by(o) == "ROW-A" and "last: EARLIER, before" in text and text.startswith("# The lab host's hold"), text
        r = o.host(o.b, "free", "ROW-B", check=False)
        assert r.returncode == 1 and held_by(o) == "ROW-A", r.stderr
        o.host(o.a, "free", "ROW-A", "two jobs, the host as found")
        text = o.file(LEDGER, LOCK)
        assert held_by(o) == "(free)" and "last: ROW-A, " in text and text.rstrip().endswith("the host as found"), text
        subject = sh("git", "log", "-1", "--format=%an <%ae>|%s", LEDGER, cwd=o.bare).stdout.strip()
        assert subject == "dary-dc <crespoydelgado@gmail.com>|HOST-LOCK: ROW-A frees the host", subject
    finally:
        o.close()


def test_fresh_hold_refused_stale_taken():
    """A hold with a heartbeat under an hour old is refused; one older is taken, and the file says from whom."""
    o = Origin(lock("OTHER", ago(59)))
    try:
        r = o.host(o.a, "hold", "ROW-A", check=False)
        assert r.returncode == 1 and "held by OTHER" in r.stderr and held_by(o) == "OTHER", r.stderr
    finally:
        o.close()
    o = Origin(lock("OTHER", ago(61)))
    try:
        o.host(o.a, "hold", "ROW-A")
        text = o.file(LEDGER, LOCK)
        assert held_by(o) == "ROW-A" and "taken: from OTHER's stale hold" in text, text
    finally:
        o.close()


def test_empty_heartbeat_counts_from_since():
    """A hold whose heartbeat line is empty is stale an hour after its since; with neither readable it is refused."""
    for since, taken in ((ago(59), False), (ago(61), True), ("", False)):
        o = Origin(lock("OTHER", since).replace(f"heartbeat: {since}\n", "heartbeat: \n"))
        try:
            r = o.host(o.a, "hold", "ROW-A", check=False)
            assert (r.returncode == 0) == taken and held_by(o) == ("ROW-A" if taken else "OTHER"), (since, r.stderr)
            assert taken or "refused: held by OTHER" in r.stderr, r.stderr
        finally:
            o.close()


def test_two_holders_race():
    """Two holds at once: the push that lands first holds the host; the other is refused and writes nothing."""
    o = Origin()
    try:
        o.hook(o.b, "hold ROW-A")
        r = o.host(o.b, "hold", "ROW-B", check=False)
        assert r.returncode == 1 and "held by ROW-A" in r.stderr, r.stdout + r.stderr
        assert held_by(o) == "ROW-A"
        subjects = sh("git", "log", "--format=%s", LEDGER, cwd=o.bare).stdout.split("\n")
        assert not [s for s in subjects if "ROW-B" in s], subjects
    finally:
        o.close()


def test_hold_rebuilt_over_unrelated_push():
    """A push rejected by another file's write is rebuilt on the new tip: the hold lands and the other write stays."""
    o = Origin()
    try:
        path = os.path.join(o.b, ".git", "hooks", "pre-push")
        flag = os.path.join(o.b, ".git", "hook-ran")
        open(path, "w").write(f"""#!/bin/sh
unset $(env | sed -n 's/^\\(GIT_[A-Z_]*\\)=.*/\\1/p')
[ -e {flag} ] && exit 0
touch {flag}
cd {o.a} && git checkout -q -B w origin/{LEDGER} && echo x > other.md && git add other.md \\
  && git -c user.name=t -c user.email=t@t commit -qm other && git push -q origin w:{LEDGER}
exit 0
""")
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)
        sh("git", "fetch", "-q", "origin", cwd=o.a)
        o.host(o.b, "hold", "ROW-B")
        assert held_by(o) == "ROW-B" and o.file(LEDGER, "other.md") == "x\n"
    finally:
        o.close()


def test_run_answered():
    """run asks one job in the runner's form, waits, prints one line and copies the answer byte for byte."""
    o = Origin()
    try:
        o.host(o.a, "hold", "ROW-A")
        p = o.host(o.a, "run", "ROW-A", "probe-1", "probe", "x=1", "--commit", o.product, "--timeout", "60",
                   wait=30, background=True)
        job = wait_for_job(o)
        spec = json.loads(o.file(JOBS, f"jobs/{job}.json"))
        assert spec == {"commit": o.product, "script": "probe.sh", "args": ["x=1"], "timeout_s": 60}, spec
        assert job.endswith("-probe-1") and len(job) == len("20261216-0221-probe-1"), job
        o.answer(job, {"exit": 0, "timed_out": False}, out="last line \xe9\n")
        out, err = p.communicate(timeout=60)
        assert p.returncode == 0 and out.strip().splitlines() == [f"{job} answered: exit 0; copied to docs/queue/ROW-A/{job}/"], out + err
        for name in ("status.json", "out.txt", "files/rows.csv"):
            assert o.file(LEDGER, f"docs/queue/ROW-A/{job}/{name}") == o.file(RESULTS, f"results/{job}/{name}"), name
    finally:
        o.close()


def test_run_still_running_then_wait():
    """A job unanswered at the limit: run exits 3 naming the wait command; wait then copies the answer once."""
    o = Origin()
    try:
        o.host(o.a, "hold", "ROW-A")
        t0 = time.monotonic()
        r = o.host(o.a, "run", "ROW-A", "slow", "probe", "--commit", o.product, wait=3, check=False)
        took = time.monotonic() - t0
        job = o.jobs()[0]
        assert r.returncode == 3 and r.stdout.strip() == f"{job} still running after 0 min: host.py wait ROW-A {job}", r.stdout + r.stderr
        assert took < 15, took
        o.answer(job, {"exit": 2, "timed_out": True})
        r = o.host(o.a, "wait", "ROW-A", job)
        assert r.stdout.strip() == f"{job} answered: exit 2, timed out; copied to docs/queue/ROW-A/{job}/", r.stdout
        before = sh("git", "rev-parse", LEDGER, cwd=o.bare).stdout
        o.host(o.a, "wait", "ROW-A", job)
        assert sh("git", "rev-parse", LEDGER, cwd=o.bare).stdout == before
    finally:
        o.close()


def test_run_needs_the_hold():
    """run and wait refuse a row that does not hold the host, and ask nothing."""
    o = Origin()
    try:
        r = o.host(o.a, "run", "ROW-A", "x", "probe", "--commit", o.product, check=False)
        assert r.returncode == 1 and "does not hold the host" in r.stderr and o.jobs() == [], r.stderr
        o.host(o.b, "hold", "ROW-B")
        r = o.host(o.a, "run", "ROW-A", "x", "probe", "--commit", o.product, check=False)
        assert r.returncode == 1 and "held by ROW-B" in r.stderr and o.jobs() == [], r.stderr
    finally:
        o.close()


def test_run_refuses_what_the_runner_would():
    """A bad word, script, argument or timeout, an unpushed commit or a missing script: refused before asking."""
    o = Origin()
    try:
        o.host(o.a, "hold", "ROW-A")
        sh("git", "checkout", "-q", "-b", "local", f"origin/{PRODUCT}", cwd=o.a)
        sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "local", cwd=o.a)
        unpushed = sh("git", "rev-parse", "HEAD", cwd=o.a).stdout.strip()
        cases = [("Bad", "probe", [], o.product, "60"), ("x", "probe.sh", [], o.product, "60"),
                 ("x", "probe", ["a b"], o.product, "60"), ("x", "probe", [], o.product, "3601"),
                 ("x", "probe", [], unpushed, "60"), ("x", "absent", [], o.product, "60")]
        for word, script, extra, commit, timeout in cases:
            r = o.host(o.a, "run", "ROW-A", word, script, *extra, "--commit", commit, "--timeout", timeout, check=False)
            assert r.returncode == 1 and "refused" in r.stderr, (word, script, extra, timeout, r.stderr)
        assert o.jobs() == []
    finally:
        o.close()


def test_hold_beaten_by_run_when_old():
    """run beats a hold whose heartbeat is over half an hour old, so a long series of jobs never goes stale."""
    o = Origin(lock("ROW-A", ago(40)))
    try:
        r = o.host(o.a, "run", "ROW-A", "beat", "probe", "--commit", o.product, wait=1, check=False)
        assert r.returncode == 3, r.stdout + r.stderr
        text = o.file(LEDGER, LOCK)
        f = dict(l.split(": ", 1) for l in text.splitlines() if ": " in l)
        assert held_by(o) == "ROW-A" and f["heartbeat"] > f["since"], text
    finally:
        o.close()


def test_wait_beats_the_hold_while_it_waits():
    """A hold that passes half an hour old during a wait is beaten before the wait ends, so a waiting row never goes stale."""
    o = Origin()
    try:
        o.host(o.a, "hold", "ROW-A")
        o.host(o.a, "run", "ROW-A", "long", "probe", "--commit", o.product, wait=1, check=False)
        job = o.jobs()[0]
        p = o.host(o.a, "wait", "ROW-A", job, wait=10, background=True)
        time.sleep(3)
        o.push_files(LEDGER, {LOCK: lock("ROW-A", ago(40))})
        out, err = p.communicate(timeout=60)
        assert p.returncode == 3, out + err
        text = o.file(LEDGER, LOCK)
        f = dict(l.split(": ", 1) for l in text.splitlines() if ": " in l)
        assert held_by(o) == "ROW-A" and f["heartbeat"] > f["since"], text
    finally:
        o.close()


def test_refused_job_reported():
    """The runner's refusal is printed as such, not as an exit code."""
    o = Origin()
    try:
        o.host(o.a, "hold", "ROW-A")
        p = o.host(o.a, "run", "ROW-A", "no", "probe", "--commit", o.product, wait=30, background=True)
        job = wait_for_job(o)
        o.answer(job, {"refused": "commit on no branch"})
        out, _ = p.communicate(timeout=60)
        assert "answered: refused (commit on no branch)" in out, out
    finally:
        o.close()


def test_repeated_job_id_refused():
    """A second job with the same word in the same minute is refused, and the first job's file is left as it was."""
    o = Origin()
    try:
        o.host(o.a, "hold", "ROW-A")
        now = datetime.now(timezone.utc)
        first = {f"jobs/{t:%Y%m%d-%H%M}-dup.json": '{"first": true}\n' for t in (now, now + timedelta(minutes=1))}
        o.push_files(JOBS, first)
        r = o.host(o.a, "run", "ROW-A", "dup", "probe", "--commit", o.product, check=False)
        assert r.returncode == 1 and "already asked" in r.stderr, r.stdout + r.stderr
        assert all(o.file(JOBS, p) == c for p, c in first.items()) and len(o.jobs()) == 2, o.jobs()
    finally:
        o.close()


def test_wait_needs_an_asked_job():
    """wait on a job never asked is refused at once, not waited on."""
    o = Origin()
    try:
        o.host(o.a, "hold", "ROW-A")
        r = o.host(o.a, "wait", "ROW-A", "20991231-2359-never", wait=30, check=False)
        assert r.returncode == 1 and "no job 20991231-2359-never" in r.stderr, r.stdout + r.stderr
    finally:
        o.close()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ok")
