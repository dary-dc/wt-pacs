#!/usr/bin/env python3
"""Ledger commands for queue workers: take a row, beat its heartbeat, mark it done (docs/design/worker-usage.md N6).

  ledger.py take [ROW] [--fable]       claim ROW, or the first row due.py lists; prints its table line and brief
  ledger.py beat ROW ["resume line"] [--outputs TEXT]   heartbeat, and the line on top of the Resume
  ledger.py done ROW --state done|blocked --result FILE [--outputs TEXT] [--leave-waiting]

Each writes `claude/work-ledger` without touching the work tree: one commit on the fetched tip, pushed, rebuilt on the
new tip when the push is rejected. Times come from the clock, `by:` from the session's id.
"""
import argparse, os, re, subprocess, sys, tempfile
from collections import namedtuple
from datetime import datetime, timezone

BRANCH = "claude/work-ledger"
REF = f"origin/{BRANCH}"
TRIES = 4
STALL_SECONDS = 3600
STAMP = r"(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)"
IDENTITY = {"GIT_AUTHOR_NAME": "dary-dc", "GIT_AUTHOR_EMAIL": "crespoydelgado@gmail.com",
            "GIT_COMMITTER_NAME": "dary-dc", "GIT_COMMITTER_EMAIL": "crespoydelgado@gmail.com"}  # CLAUDE.md §Agents
HEADER = ("state", "started", "heartbeat", "by", "outputs")
Blob = namedtuple("Blob", "sha")  # a file copied by its object name, byte for byte


class Lost(Exception):
    pass


def git(*args, stdin=None, env=None, check=True):
    r = subprocess.run(["git", *args], capture_output=True, text=True, input=stdin, env=env)
    if check and r.returncode:
        sys.exit(f"git {args[0]}: {r.stderr.strip()}")
    return r


def show(rev, path):
    r = git("show", f"{rev}:{path}", check=False)
    return r.stdout if r.returncode == 0 else None


def stamp(t):
    return t.strftime("%Y-%m-%d %H:%M UTC")


def parse_stamp(s):
    m = re.search(STAMP, s or "")
    return datetime.strptime(" ".join(m.groups()), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) if m else None


def session_token():
    sid = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or os.environ.get("CLAUDE_CODE_SESSION_ID")
    if not sid:
        sys.exit("no session id in the environment: by: is never typed by hand")
    return sid[-8:]


def fields(text):
    head = text.split("\n## ")[0]
    return {k.lower(): v.strip() for k, v in re.findall(r"^(\w+): *(.*)$", head, re.M)}


def state(text, now):
    """none, running, stalled, done, blocked or another written state; a started row without a heartbeat is stalled."""
    if text is None:
        return "none"
    f = fields(text)
    st = f.get("state", "").split()[0].lower() if f.get("state") else "check"
    if st != "started":
        return st
    hb = parse_stamp(f.get("heartbeat"))
    return "running" if hb and (now - hb).total_seconds() < STALL_SECONDS else "stalled"


def set_field(text, key, value):
    head, sep, body = text.partition("\n## ")
    line = f"{key}: {value}"
    if re.search(rf"^{key}:.*$", head, re.M):
        head = re.sub(rf"^{key}:.*$", lambda _: line, head, count=1, flags=re.M)
    else:
        head = head.rstrip("\n") + "\n" + line + "\n"
    return head + sep + body


def section_bounds(text, name):
    m = re.search(rf"^## {name}[^\n]*\n", text, re.M)
    if not m:
        return None
    end = re.search(r"^## ", text[m.end():], re.M)
    return m.end(), m.end() + end.start() if end else len(text)


def prepend_resume(text, line):
    b = section_bounds(text, "Resume")
    if b is None:
        r = section_bounds(text, "Result")
        at = r[0] - len(re.search(r"^## Result[^\n]*\n", text, re.M).group(0)) if r else len(text)
        return text[:at].rstrip("\n") + f"\n\n## Resume\n\n{line}\n" + ("\n" + text[at:] if r else "")
    start = b[0]
    while text[start:start + 1] == "\n":
        start += 1
    return text[:start] + line + "\n" + text[start:]


def claimed(old, now, by):
    """The status file a claim writes: a new header, or a resume of a stalled row with its history kept."""
    t = stamp(now)
    if old is None:
        return (f"state: started\nstarted: {t}\nheartbeat: {t}\nby: {by}\noutputs: (none yet)\n\n"
                f"## Resume\n\n{t}: claimed. Next: the brief.\n\n## Result\n")
    text = set_field(set_field(set_field(old, "state", "started"), "heartbeat", t), "by", by)
    return prepend_resume(text, f"{t}: claimed, a resume (by {by}). Next: this Resume and the output branch's tip.")


def beaten(old, now, line=None, outputs=None):
    text = set_field(old, "heartbeat", stamp(now))
    if outputs:
        text = set_field(text, "outputs", outputs)
    return prepend_resume(text, f"{stamp(now)}: {line}") if line else text


def finished(old, now, st, result, outputs=None):
    text = set_field(set_field(old, "state", st), "heartbeat", stamp(now))
    if outputs:
        text = set_field(text, "outputs", outputs)
    b = section_bounds(text, "Result")
    body = result.strip("\n") + "\n"
    if b is None:
        return text.rstrip("\n") + "\n\n## Result\n\n" + body
    return text[:b[0]] + "\n" + body + ("\n" + text[b[1]:] if b[1] < len(text) else "")


def done_line(now, row, st):
    return f"{stamp(now)} {row} {st}\n"


def with_line(log, line):
    log = log or ""
    return log + ("" if log.endswith("\n") or not log else "\n") + line


def fetch(branch=BRANCH):
    git("fetch", "-q", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")
    return git("rev-parse", f"origin/{branch}").stdout.strip()


def commit(base, files, message):
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(d, "index"), **IDENTITY)
        git("read-tree", base, env=env)
        for path, content in files.items():
            blob = content.sha if isinstance(content, Blob) else git("hash-object", "-w", "--stdin", stdin=content).stdout.strip()
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
        tree = git("write-tree", env=env).stdout.strip()
        return git("commit-tree", tree, "-p", base, "-m", message, env=env).stdout.strip()


def publish(build, message, branch=BRANCH):
    """Commit build(tip)'s files on the fetched tip and push; a rejected push fetches and builds again."""
    for _ in range(TRIES):
        base = fetch(branch)
        files = build(base)
        if files is None:
            return None
        c = commit(base, files, message)
        if git("push", "-q", "origin", f"{c}:refs/heads/{branch}", check=False).returncode == 0:
            git("update-ref", f"refs/remotes/origin/{branch}", c)
            return c
    sys.exit(f"push rejected {TRIES} times; nothing written")


def queue_line(rev, row):
    for path in sorted(git("ls-tree", "--name-only", rev, "docs/").stdout.split(), reverse=True):
        if re.fullmatch(r"docs/queue-[\w.-]+\.md", path):
            text = show(rev, path) or ""
            m = re.search(rf"^\| {re.escape(row)}\b[^|]*\|.*$", text, re.M)
            if m:
                return path, text, m.group(0)
    return None, "", None


def brief(text, row):
    m = re.search(rf"^### {re.escape(row)}\b[^\n]*\n(.*?)(?=^##)", text + "\n##", re.M | re.S)
    return m.group(0).rstrip() if m else "(no brief section of its own)"


def due_rows(rev, fable, me):
    src = show(rev, "docs/queue/due.py")
    if src is None:
        sys.exit("no docs/queue/due.py on the ledger")
    r = subprocess.run([sys.executable, "-I", "-", rev], input=src, capture_output=True, text=True)
    rows = []
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) < 3 or parts[1] not in ("none", "stalled"):
            continue
        row = parts[2]
        _, _, tline = queue_line(rev, row)
        if bool(tline and "(Fable)" in tline) != fable:
            continue
        reviewed = row.rsplit("-REVIEW", 1)[0] if row.endswith("-REVIEW") else None
        if reviewed and fields(show(rev, f"docs/queue/{reviewed}.md") or "").get("by") == me:
            continue
        rows.append(row)
    return rows


def claim(row, me):
    """Claim ROW; Lost when the status file changed on the ledger between the first read and the push."""
    first = {}

    def build(tip):
        path = f"docs/queue/{row}.md"
        old = show(tip, path)
        if "seen" not in first:
            first["seen"] = old
            st = state(old, datetime.now(timezone.utc))
            if st not in ("none", "stalled"):
                raise Lost(f"{row} is {st}" + (f" by {fields(old).get('by')}" if old else ""))
        elif old != first["seen"]:
            raise Lost(f"{row} changed on the ledger while claiming (by {fields(old or '').get('by')})")
        return {path: claimed(old, datetime.now(timezone.utc), me)}

    publish(build, f"{row}: claim")
    return first["seen"]


def take(args):
    me = session_token()
    tip = fetch()
    if args.row:
        rows, retries = [args.row], 0
    else:
        rows, retries = due_rows(tip, args.fable, me), 1
    while rows:
        row = rows[0]
        try:
            old = claim(row, me)
        except Lost as e:
            print(f"lost: {e}")
            if retries == 0:
                sys.exit(1)
            retries -= 1
            rows = [r for r in due_rows(fetch(), args.fable, me) if r != row]
            continue
        path, text, tline = queue_line(REF, row)
        print(f"claimed {row} ({path})\n{tline}\n\n{brief(text, row)}")
        if old is not None:
            print(f"\n## Resume of the stalled claim\n{old.partition('## Resume')[2].split(chr(10) + '## ')[0].strip()}")
            for b in dict.fromkeys(re.findall(r"\bclaude/[\w./-]*\w", fields(old).get("outputs", ""))):
                git("fetch", "-q", "origin", f"+refs/heads/{b}:refs/remotes/origin/{b}", check=False)
                tipline = git("log", "-1", "--format=%h %cd %s", "--date=iso-strict", f"origin/{b}", check=False)
                print(f"output branch {b}: {tipline.stdout.strip() or 'not on origin'}")
        return
    sys.exit("nothing due")


def mine(text, row, me):
    if text is None or state(text, datetime.now(timezone.utc)) not in ("running", "stalled"):
        sys.exit(f"{row} is not started")
    if fields(text).get("by") != me:
        sys.exit(f"{row} is claimed by {fields(text).get('by')}, not this session ({me})")


def beat(args):
    me, path = session_token(), f"docs/queue/{args.row}.md"

    def build(tip):
        old = show(tip, path)
        mine(old, args.row, me)
        return {path: beaten(old, datetime.now(timezone.utc), args.line, args.outputs)}

    publish(build, f"{args.row}: heartbeat")


def open_queues(rev, now):
    listing = (show(rev, "docs/lines/coordination.md") or "").partition("## Queue files")[2].split("\n## ")[0]
    items = "\n".join(re.findall(r"^[ \t]*(?:[-*+]|\d+[.)])[ \t].*$", listing, re.M))
    path = r"docs/queue-[\w.-]+?\.md"
    closes = {m.group(1): parse_stamp(f"{m.group(2)} {m.group(3)}")
              for m in re.finditer(f"({path})[^\n]*?\\bcloses " + STAMP, items)}
    if not closes or set(re.findall(path, items)) != set(closes):
        sys.exit("docs/lines/coordination.md §Queue files: a listed file without its closing time; nothing written")
    return [q for q, t in closes.items() if t >= now]


def waiting_on(rev, row, now):
    """The rows of the open queue files, neither done nor blocked, whose needs cell names `ROW done`."""
    needs_row = re.compile(rf"(?<![\w-]){re.escape(row)} done\b")
    waiting = []
    for q in open_queues(rev, now):
        rows = (show(rev, q) or "").partition("\n## Rows")[2].split("\n## ")[0]
        for line in rows.splitlines():
            m = re.match(r"\| ([A-Z][A-Z0-9-]+)[^|]*\|[^|]*\|([^|]*)\|", line)
            if (m and needs_row.search(m.group(2))
                    and state(show(rev, f"docs/queue/{m.group(1)}.md"), now) not in ("done", "blocked")):
                waiting.append(f"{m.group(1)} ({q})")
    return waiting


def done(args):
    me, path = session_token(), f"docs/queue/{args.row}.md"
    result = open(args.result, encoding="utf-8").read()
    if len(result.strip("\n").splitlines()) > 15:
        sys.exit("a result holds at most 15 lines")

    def build(tip):
        old = show(tip, path)
        if old is not None and state(old, datetime.now(timezone.utc)) == args.state:
            print(f"{args.row} is already {args.state}; nothing written")
            return None
        mine(old, args.row, me)
        now = datetime.now(timezone.utc)
        waiting = waiting_on(tip, args.row, now) if args.state == "blocked" and not args.leave_waiting else []
        if waiting:
            sys.exit(f"refused: {', '.join(waiting)} still need {args.row} done. "
                     f"Give {args.row}-FIX the needs `—` and re-point the others to `{args.row}-FIX-REVIEW done` (docs/queue-2026-11-24.md, The review fix "
                     "loop), or pass --leave-waiting when they wait for the owner; nothing written")
        log = show(tip, "docs/queue/DONE.log")
        return {path: finished(old, now, args.state, result, args.outputs),
                "docs/queue/DONE.log": with_line(log, done_line(now, args.row, args.state))}

    publish(build, f"{args.row}: {args.state}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take")
    t.add_argument("row", nargs="?")
    t.add_argument("--fable", action="store_true", help="a Fable session: only rows marked (Fable)")
    b = sub.add_parser("beat")
    b.add_argument("row")
    b.add_argument("line", nargs="?")
    b.add_argument("--outputs")
    d = sub.add_parser("done")
    d.add_argument("row")
    d.add_argument("--state", choices=("done", "blocked"), required=True)
    d.add_argument("--result", required=True)
    d.add_argument("--outputs")
    d.add_argument("--leave-waiting", action="store_true", help="blocked for the owner: the rows needing ROW done wait")
    args = p.parse_args(argv)
    {"take": take, "beat": beat, "done": done}[args.cmd](args)


if __name__ == "__main__":
    main()
