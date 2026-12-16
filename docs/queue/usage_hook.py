#!/usr/bin/env python3
"""Claude Code Stop hook: writes the session's usage record to branch claude/usage, without the model and without touching the work tree.

Reads the hook's JSON on stdin (session_id, transcript_path). Writes sessions/<first request's UTC date>/<session_id>.json
on the branch through a temporary index, and pushes; a rejected push is retried after a fetch. Always exits 0:
a failure here must never stop or slow the session beyond its timeout.
"""
import json, os, re, subprocess, sys, tempfile, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import usage  # noqa: E402

BRANCH = os.environ.get("USAGE_BRANCH", "claude/usage")
TRIES = 3
SNAPSHOT = os.environ.get("CLAUDE_USAGE_SNAPSHOT", "/tmp/claude-usage-snapshot.json")
SNAPSHOT_MAX_AGE = 2 * 3600
AUTHOR = {"GIT_AUTHOR_NAME": "dary-dc", "GIT_AUTHOR_EMAIL": "crespoydelgado@gmail.com",
          "GIT_COMMITTER_NAME": "dary-dc", "GIT_COMMITTER_EMAIL": "crespoydelgado@gmail.com"}  # CLAUDE.md §Agents; a cloud session's own is not it


def allowance():
    """The status line's latest reading of the plan's use, if it ran in this machine in the last two hours."""
    try:
        if time.time() - os.path.getmtime(SNAPSHOT) > SNAPSHOT_MAX_AGE:
            return None
        with open(SNAPSHOT, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def prompt_cache(sid):
    """The status line's last reading of this session's prompt cache (statusline_usage.py's session snapshot), if any."""
    base, ext = os.path.splitext(SNAPSHOT)
    try:
        with open(f"{base}-{re.sub(r'[^A-Za-z0-9_-]', '_', sid)}{ext}", encoding="utf-8") as f:
            return json.load(f).get("prompt_cache")
    except (OSError, ValueError, AttributeError):
        return None


def git(*a, env=None, inp=None):
    return subprocess.run(["git", *a], capture_output=True, text=True, env=env, input=inp, timeout=40)


def record(hook):
    s = usage.summarize(usage.with_subagents(hook["transcript_path"]))
    s.update({"session_id": hook.get("session_id", ""), "line": usage.line(s),
              "branch": git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip(),
              "remote_session": os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", ""),
              # allowance readings are per account: the owner names the account in each environment ("max")
              "account": os.environ.get("USAGE_ACCOUNT", ""),
              "allowance": allowance(), "prompt_cache": prompt_cache(hook.get("session_id", ""))})
    return s


def commit(rec, path):
    """One commit on top of the branch's tip (or a first, parentless one), built in a private index."""
    have = git("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}").returncode == 0
    parent = git("rev-parse", "-q", "--verify", f"refs/remotes/origin/{BRANCH}").stdout.strip() if have else ""
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(d, "index"))
        git("read-tree", parent, env=env) if parent else git("read-tree", "--empty", env=env)
        blob = git("hash-object", "-w", "--stdin", inp=json.dumps(rec, indent=1) + "\n").stdout.strip()
        git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
        tree = git("write-tree", env=env).stdout.strip()
    args = ["commit-tree", tree, "-m", f"usage: {rec['session_id'] or 'session'}"] + (["-p", parent] if parent else [])
    return git(*args, env=dict(os.environ, **AUTHOR)).stdout.strip()


def main():
    try:
        hook = json.load(sys.stdin)
        rec = record(hook)
    except Exception as e:  # no transcript, unreadable input: nothing to write
        print(f"usage hook: {e}", file=sys.stderr)
        return
    day = (rec["first"] or "unknown")[:10]
    path = f"sessions/{day}/{rec['session_id'] or 'unknown'}.json"
    for _ in range(TRIES):
        c = commit(rec, path)
        if c and git("push", "-q", "origin", f"{c}:refs/heads/{BRANCH}").returncode == 0:
            return
    print("usage hook: push failed", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    finally:
        sys.exit(0)
