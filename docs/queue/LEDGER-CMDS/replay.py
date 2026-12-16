#!/usr/bin/env python3
"""Replay ledger.py's writes against the ledger's history: every claim and every DONE.log line since 12-06 00:00 UTC.

usage: replay.py [REV] [SINCE]   (default da543e44f, "2026-12-06 00:00 +0000"); run from the repository.
A claim is a commit after which a status file says `state: started` where before it was absent, not started, or
started and stalled at the commit's time. At its parent, ledger.claimed() is compared with what the commit wrote,
field by field; times and `by:` aside. A finish is a commit adding DONE.log lines; ledger.finished() is compared the same
way, and ledger's done run again at the commit must write nothing.
"""
import collections, os, re, subprocess, sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import ledger  # noqa: E402

REV = sys.argv[1] if len(sys.argv) > 1 else "da543e44f"
SINCE = sys.argv[2] if len(sys.argv) > 2 else "2026-12-06 00:00 +0000"
STATUS = re.compile(r"docs/queue/([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*)\.md")
NOT_ROWS = {"HOST-LOCK", "DONE"}


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout


def show(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def resume_body(text):
    b = ledger.section_bounds(text or "", "Resume")
    return text[b[0]:b[1]].strip() if b else ""


commits = [l.split() for l in git("log", REV, f"--since={SINCE}", "--no-merges", "--format=%H %ct %P").splitlines()]
subjects = dict(l.split(" ", 1) for l in git("log", REV, f"--since={SINCE}", "--format=%H %s").splitlines())
claims, finishes, by_edits = [], [], []
for h, ct, parent, *_ in commits:
    when = datetime.fromtimestamp(int(ct), timezone.utc)
    changed = git("diff-tree", "--no-commit-id", "-r", "--name-only", parent, h).split()
    for path in changed:
        m = STATUS.fullmatch(path)
        if not m or m.group(1) in NOT_ROWS:
            continue
        new, old = show(h, path), show(parent, path)
        if new is None or ledger.fields(new).get("state", "").split()[:1] != ["started"]:
            continue
        before = ledger.state(old, when)
        of, nf = ledger.fields(old or ""), ledger.fields(new)
        if before in ("running", "stalled") and of.get("by") == nf.get("by"):
            continue  # the holder's own write
        if before == "running":
            restore = "restor" in subjects[h].lower()
            if of.get("started") == nf.get("started"):
                by_edits.append(h)
                continue
            before = "restore" if restore else "duplicate"
        claims.append((h, parent, when, m.group(1), before, old, new))
    if "docs/queue/DONE.log" in changed:
        added = [l[1:] for l in git("diff", parent, h, "--", "docs/queue/DONE.log").splitlines()
                 if l.startswith("+") and not l.startswith("+++")]
        finishes.append((h, parent, when, added))

subject_claims = sum(1 for s in git("log", REV, f"--since={SINCE}", "--format=%s").splitlines()
                     if re.match(r"[A-Z][A-Z0-9-]+: claim", s))
tally, lines = collections.Counter(), []
for h, parent, when, row, before, old, new in claims:
    mine = ledger.claimed(old if before != "none" else None, when, ledger.fields(new).get("by", ""))
    real_f, mine_f = ledger.fields(new), ledger.fields(mine)
    kind = "new" if before == "none" else before
    if kind == "restore":
        tally[(kind, "not a claim: a repair", True)] += 1
        lines.append(f"{h[:9]} {when:%m-%d %H:%M} {row:32} {kind:8} repair of an overwritten claim")
        continue
    checks = {
        "refused" if kind == "duplicate" else "takeable": (before in ("none", "stalled", "blocked")) != (kind == "duplicate"),
        "state": real_f.get("state", "").split()[:1] == ["started"] == mine_f["state"].split()[:1],
        "fields": not [k for k in ledger.HEADER if k not in real_f],
        "resume-heading": "\n## Resume" in "\n" + new,
        "result-heading": "\n## Result" in "\n" + new,
    }
    if kind == "duplicate":
        checks = {k: checks[k] for k in ("refused", "state")}
    elif kind != "new":
        checks["started-kept"] = real_f.get("started") == mine_f.get("started")
        checks["outputs-kept"] = real_f.get("outputs") == mine_f.get("outputs")
        checks["resume-kept"] = resume_body(old)[:200] in new
    else:
        checks["outputs-none-yet"] = real_f.get("outputs", "").startswith("(none")
    for k, ok in checks.items():
        tally[(kind, k, ok)] += 1
    bad = [k for k, ok in checks.items() if not ok]
    if not checks.get("fields", True):
        bad[bad.index("fields")] = "fields(no " + "+".join(k for k in ledger.HEADER if k not in real_f) + ")"
    lines.append(f"{h[:9]} {when:%m-%d %H:%M} {row:32} {kind:8} {'ok' if not bad else 'differs: ' + ','.join(bad)}")

done_tally, done_lines = collections.Counter(), []
for h, parent, when, added in finishes:
    done_tally[f"lines added: {len(added)}"] += 1
    for line in added:
        m = re.match(ledger.STAMP + r"(?: UTC)? (\S+) (\w+)", line)
        if not m:
            done_tally["line unread"] += 1
            done_lines.append(f"{h[:9]} unread: {line}")
            continue
        row, st = m.group(3), m.group(4)
        path = f"docs/queue/{row}.md"
        old, new = show(parent, path), show(h, path)
        log_old, log_new = show(parent, "docs/queue/DONE.log"), show(h, "docs/queue/DONE.log")
        mine_log = ledger.with_line(log_old, ledger.done_line(when, row, st))
        one_more = len(mine_log.splitlines()) == len((log_old or "").splitlines()) + 1
        same_rest = mine_log.splitlines()[:-1] == (log_old or "").splitlines()
        state_written = new is not None and ledger.fields(new).get("state", "").split()[:1] == [st]
        again = new is not None and ledger.state(new, when) == st
        by_same = old is not None and new is not None and ledger.fields(old).get("by") == ledger.fields(new).get("by")
        mine_status = ledger.finished(old, when, st, "r") if old is not None else None
        for k, ok in {"one-line": one_more and same_rest, "status-in-same-commit": state_written,
                      "done-again-writes-nothing": again, "by-unchanged": by_same,
                      "state-matches": mine_status is not None and ledger.fields(mine_status)["state"] == st}.items():
            done_tally[(k, ok)] += 1
        flags = [k for k, ok in (("status-in-same-commit", state_written), ("by-unchanged", by_same)) if not ok]
        done_lines.append(f"{h[:9]} {when:%m-%d %H:%M} {row:32} {st:8} {'ok' if not flags else 'note: ' + ','.join(flags)}")

print(f"rev {REV} since {SINCE}; {len(commits)} commits; {subject_claims} subjects 'ROW: claim…'; "
      f"{len(claims)} claims by state change; {len(by_edits)} by: rewritten under a running claim (not claims); {len(finishes)} commits adding DONE.log lines")
for k in sorted(tally, key=str):
    print(f"claim {k[0]:8} {k[1]:18} {'pass' if k[2] else 'FAIL'} {tally[k]}")
for k in sorted(done_tally, key=str):
    print(f"done  {k if isinstance(k, str) else k[0] + ' ' + ('pass' if k[1] else 'FAIL')} {done_tally[k]}")
print("\n## claims"), print("\n".join(lines))
print("\n## finishes"), print("\n".join(done_lines))
