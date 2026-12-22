#!/usr/bin/env python3
"""Rewrite docs/queue/remove-branches.md: remote branches fully merged, listed a week before anyone may remove them. Deletes nothing."""
import json, re, subprocess, sys, urllib.request
from datetime import datetime, timedelta, timezone

LIST = "docs/queue/remove-branches.md"
INTO = ["origin/claude/release-v0", "origin/main"]
KEEP = {"main", "claude/release-v0", "claude/work-ledger"}
WAIT = timedelta(days=7)


def git(*a, ok=(0,)):
    r = subprocess.run(["git", *a], capture_output=True, text=True)
    if r.returncode not in ok:
        sys.exit(f"git {a[0]}: {r.stderr.strip()}")
    return r.stdout


def open_pr_branches():
    names, page = set(), 1
    while True:
        url = f"https://api.github.com/repos/dary-dc/wt-pacs/pulls?state=open&per_page=100&page={page}"
        with urllib.request.urlopen(url, timeout=20) as r:
            prs = json.load(r)
        names |= {p[side]["ref"] for p in prs for side in ("head", "base")}
        if len(prs) < 100:
            return names
        page += 1


git("fetch", "-q", "--prune", "origin")
today = datetime.now(timezone.utc).date()
keep = KEEP | open_pr_branches()
try:
    before = {m[1]: (m[2], m[3]) for m in re.finditer(r"^\| `([^`]+)` \| `(\w+)` \| (\S+) \|", open(LIST).read(), re.M)}
except FileNotFoundError:
    before = {}
tips = {}
for into in INTO:
    for line in git("branch", "-r", "--merged", into, "--format=%(refname:lstrip=3) %(objectname)").splitlines():
        name, sha = line.split()
        if name != "HEAD" and name not in keep:
            tips[name] = sha
cited = set()
for ref in [*INTO, "origin/claude/work-ledger"]:
    cited |= set(re.findall(r"claude/[\w.-]+(?=:)", git("grep", "-hoE", r"claude/[A-Za-z0-9_.-]+:", ref, "--", "*.md", ok=(0, 1))))
rows = {name: (sha, before[name][1] if before.get(name, ("",))[0] == sha else str(today)) for name, sha in sorted(tips.items())}
due = [n for n, (_, d) in rows.items() if n not in cited and today - datetime.strptime(d, "%Y-%m-%d").date() >= WAIT]
free, held = [n for n in rows if n not in cited], [n for n in rows if n in cited]


def table(names):
    return "\n".join(["| branch | tip | listed |", "| --- | --- | --- |", *(f"| `{n}` | `{rows[n][0]}` | {rows[n][1]} |" for n in names)])


open(LIST, "w").write(f"""# Branches to remove

Written by `docs/queue/remove_branches.py`, {today}. The rule: `docs/lines/coordination.md` §Branch removal. To keep a branch, say so
and it goes into the script's `KEEP`. A removed branch comes back with `git push origin <tip>:refs/heads/<branch>`: its commits stay
in the release's or `main`'s history. A branch that moves is listed anew.

{len(rows)} listed; {len(due)} listed a week or more and free to remove.

## Free to remove a week after their date ({len(free)})

{table(free)}

## A document names a file on it: point the document at the commit first ({len(held)})

{table(held)}
""")
print(f"{len(rows)} listed, {len(free)} free, {len(held)} cited, {len(due)} due")
