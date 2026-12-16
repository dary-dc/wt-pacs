#!/usr/bin/env python3
"""usage_hook.py against a throwaway origin: records land on claude/usage, the session's tree and index stay as they were."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import usage_test  # noqa: E402  (its hand-built transcript)

ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
           CLAUDE_USAGE_SNAPSHOT="/nonexistent/snap.json")
for k in ("USAGE_ACCOUNT", "USAGE_BRANCH"):  # a session's settings may set them
    ENV.pop(k, None)


def sh(*a, cwd=None, inp=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True, env=ENV, input=inp, check=False)


def hook(cwd, payload):
    return sh(sys.executable, "-I", os.path.join(HERE, "usage_hook.py"), cwd=cwd, inp=json.dumps(payload))


def setup(d):
    sh("git", "init", "-q", "--bare", os.path.join(d, "origin.git"))
    work = os.path.join(d, "work")
    sh("git", "clone", "-q", os.path.join(d, "origin.git"), work)
    open(os.path.join(work, "a.txt"), "w").write("a\n")
    sh("git", "add", "a.txt", cwd=work)
    sh("git", "commit", "-qm", "a", cwd=work)
    open(os.path.join(work, "a.txt"), "w").write("dirty\n")  # an edit the session has not committed
    open(os.path.join(work, "new.txt"), "w").write("staged\n")
    sh("git", "add", "new.txt", cwd=work)
    return work


def test_records_and_leaves_tree_alone():
    with tempfile.TemporaryDirectory() as d:
        work = setup(d)
        os.makedirs(os.path.join(d, "t"))
        t = usage_test.build(os.path.join(d, "t"))
        before = (sh("git", "status", "--porcelain", cwd=work).stdout, sh("git", "rev-parse", "HEAD", cwd=work).stdout)
        r1 = hook(work, {"session_id": "s1", "transcript_path": t})
        r2 = hook(work, {"session_id": "s2", "transcript_path": t})
        assert r1.returncode == 0 and r2.returncode == 0, (r1.stderr, r2.stderr)
        after = (sh("git", "status", "--porcelain", cwd=work).stdout, sh("git", "rev-parse", "HEAD", cwd=work).stdout)
        assert before == after, (before, after)
        origin = os.path.join(d, "origin.git")
        files = sh("git", "ls-tree", "-r", "--name-only", "claude/usage", cwd=origin).stdout.split()
        assert files == ["sessions/2026-12-14/s1.json", "sessions/2026-12-14/s2.json"], files
        rec = json.loads(sh("git", "show", "claude/usage:sessions/2026-12-14/s2.json", cwd=origin).stdout)
        assert rec["requests"] == 5 and rec["start_load"] == 20003 and rec["line"].startswith("usage: 5 requests"), rec
        assert sh("git", "rev-list", "--count", "claude/usage", cwd=origin).stdout.strip() == "2"
        who = sh("git", "log", "--format=%an|%cn", "claude/usage", cwd=origin).stdout.split()
        assert who == ["dary-dc|dary-dc"] * 2, f"the repository's author, not the session's git identity: {who}"


def test_allowance_fresh_or_absent():
    """A status-line reading under two hours old rides along in the record; an older one is left out."""
    with tempfile.TemporaryDirectory() as d:
        work = setup(d)
        os.makedirs(os.path.join(d, "t"))
        t = usage_test.build(os.path.join(d, "t"))
        snap = os.path.join(d, "snap.json")
        json.dump({"seven_day_pct": 43.0, "five_hour_pct": 15.5}, open(snap, "w"))
        ENV["CLAUDE_USAGE_SNAPSHOT"] = snap
        try:
            ENV["USAGE_ACCOUNT"] = "max"
            hook(work, {"session_id": "fresh", "transcript_path": t})
            del ENV["USAGE_ACCOUNT"]
            old = os.path.getmtime(snap) - 3 * 3600
            os.utime(snap, (old, old))
            hook(work, {"session_id": "stale", "transcript_path": t})
        finally:
            ENV["CLAUDE_USAGE_SNAPSHOT"] = "/nonexistent/snap.json"
        origin = os.path.join(d, "origin.git")
        get = lambda s: json.loads(sh("git", "show", f"claude/usage:sessions/2026-12-14/{s}.json", cwd=origin).stdout)
        assert get("fresh")["allowance"]["seven_day_pct"] == 43.0, get("fresh")
        assert get("stale")["allowance"] is None, get("stale")
        assert (get("fresh")["account"], get("stale")["account"]) == ("max", ""), "the account is the environment's"


def test_prompt_cache_of_this_session_only():
    """The record carries the status line's prompt_cache for its own session id, and none for a session without one."""
    with tempfile.TemporaryDirectory() as d:
        work = setup(d)
        os.makedirs(os.path.join(d, "t"))
        t = usage_test.build(os.path.join(d, "t"))
        pc = {"warm": True, "misses": 2, "miss_causes": {"tools_changed": 2}, "hit_ratio": 0.9}
        json.dump({"session_id": "c1", "start_load": 20003, "prompt_cache": pc}, open(os.path.join(d, "snap-c1.json"), "w"))
        ENV["CLAUDE_USAGE_SNAPSHOT"] = os.path.join(d, "snap.json")
        try:
            hook(work, {"session_id": "c1", "transcript_path": t})
            hook(work, {"session_id": "c2", "transcript_path": t})
        finally:
            ENV["CLAUDE_USAGE_SNAPSHOT"] = "/nonexistent/snap.json"
        origin = os.path.join(d, "origin.git")
        get = lambda s: json.loads(sh("git", "show", f"claude/usage:sessions/2026-12-14/{s}.json", cwd=origin).stdout)
        assert get("c1")["prompt_cache"] == pc, get("c1")
        assert get("c2")["prompt_cache"] is None, get("c2")


def test_bad_input_is_silent():
    with tempfile.TemporaryDirectory() as d:
        work = setup(d)
        r = hook(work, {"session_id": "x", "transcript_path": os.path.join(d, "missing.jsonl")})
        assert r.returncode == 0, r
        assert sh("git", "ls-remote", "--heads", os.path.join(d, "origin.git"), "claude/usage").stdout == ""


if __name__ == "__main__":
    test_records_and_leaves_tree_alone()
    test_allowance_fresh_or_absent()
    test_prompt_cache_of_this_session_only()
    test_bad_input_is_silent()
    print("ok")
