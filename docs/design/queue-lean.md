# A leaner queue: what a worker's firing reads, and how to read less

A proposal (QUEUE-LEAN, 2026-12-08). Nothing in the workers, their prompts or the procedure is changed by it.

## What a firing reads today

The workers' prompt (the same text for D, B, E and C) asks, before a row is known to be due: `CLAUDE.md`; three
sections of `docs/lines/coordination.md`; "the first open queue file **in full** (its standing rules, every
Amendment, ..., the rows and the briefs)"; two sections of `docs/queue-2026-11-24.md`; and, by the procedure's step 2,
"every status file `docs/queue/<ROW>.md` ... for the rows of this file". When the first file has no due row, the next
file too.

Measured at `origin/claude/work-ledger` `107c1d096`, 2026-12-08 23:30 UTC (`wc -c`, `wc -l`; the split by the
`## Rows` and `## Briefs` headings):

| what | bytes | lines | asked |
| --- | ---: | ---: | --- |
| `CLAUDE.md` | 4 032 | 84 | whole |
| `docs/lines/coordination.md` | 57 855 | 515 | three sections, 7 800 bytes |
| `docs/queue-2026-11-30.md` | 556 162 | 5 503 | whole |
| &nbsp;&nbsp;its rules and 27 amendments | 47 216 | | |
| &nbsp;&nbsp;its rows table (571 rows) | 104 050 | | |
| &nbsp;&nbsp;its briefs (503 sections) | 404 896 | | |
| `docs/queue-2026-12-05.md` (99 rows) | 56 291 | 499 | whole, when the first has nothing due (today) |
| `docs/queue-2026-11-24.md` | 90 136 | 897 | two sections, 3 335 bytes |
| status files of the 670 rows (653 exist) | 2 794 890 | | the `state` and `heartbeat` lines suffice |

**The live part is small** (measured, same revision): of 670 rows, 644 are done, 3 blocked, 3 held, 3 started and 17
have no status file. The table lines and briefs of the 26 rows not done come to about 22 000 bytes, **3.6 % of the
two queue files' 612 000**.

**A literal read is not possible** (derived): at about 4 bytes a token for English prose (a rule of thumb, not
measured here), the first queue file alone is about 139 000 tokens, near or past a session's context; the file tool
reads 2 000 lines a call. So every worker already reads a part, by its own choice of greps. This firing read about
45 000 bytes of tool output before its claim (measured roughly, from its own transcript). The guarantee that a worker
saw every amendment rests on that choice, not on the procedure.

**What an idle firing costs.** Four workers fire hourly, 96 firings a day, and the coordination check nine. With 26
live rows and about four running, most firings find nothing they may take. The last runs of two workers took 70 s
(E, 22:35) and 113 s (F, 22:10) (measured from the scheduler's run records; their outcome was not checked). Their
tokens are not visible to a session; at the sizes above a careful idle firing reads tens of thousands of bytes to
end with "nothing due".

**The table order and the newest amendment disagree** (measured, today): Amendment 27 item 4 puts
TELEMETRY-ONE-STEP-REBASE last, but the table lists it before QUEUE-LEAN and PHONE-KIT-FIX. A worker must read the
amendments to pick correctly; a reader of the table alone would pick wrong.

## Options

Each keeps the procedure's guarantees: a claim before work, stalls resumed from what is pushed, a review never by its
author, no work lost. They compose; the order is the recommended one.

### 1. A due-rows script run first, ending an idle firing at once

A script on `claude/work-ledger` (sketch: `docs/queue/due.py`, 32 lines, below) reads the open queue files listed in
`coordination.md` §Queue files and the status files, and prints only the rows a worker could take: no status file,
or `started` with a heartbeat an hour old (stalled), skipping held, local and the owner's. The prompt's first step
runs it; **an empty list ends the firing with "nothing due" before anything else is read**. A non-empty list is read
with the rows' needs, and the worker opens only the briefs and amendments it needs.

* **Removes**: on an idle firing, every read but `git fetch` and the script (output today: 1 334 bytes, 13 lines, 2.0 s,
  measured). On a working firing, the table scan.
* **Risks**: the script parses marks written in prose (`**held**`, `**local**`, "the owner's"); a new spelling slips
  through. It does not judge needs, the 20-minute rule, or an amendment's reorder: those stay the worker's.
* **The check that proves nothing is lost**: replay. At the parent of every claim commit since 12-06, the script must
  list the row that was then claimed. Run for this proposal: see §Replay. Kept as a standing check, the coordination
  check reruns it on the day's claims.
* **Pair it with one rule**: an amendment that reorders rows moves them in the table in the same commit, so the table
  order is the only order (the coordination check already may "move a row up the table").

### 2. Done rows and spent briefs leave the live file

When a queue file is opened, it carries only the rows not done; a done row's line and brief stay in the closed file
(git history keeps both, as `docs/cloud-queue.md` did at its closing commit `6e9c126`). Better still, a brief lives in
one file per row, `docs/queue/briefs/<ROW>.md`, written when the row is appended, and the table links it.

* **Removes**: about 96 % of the queue files' bytes (the 590 000 bytes that are not live, above); a working firing
  reads one brief.
* **Risks**: an amendment that changes a brief must now edit the brief's file (one home, as `CLAUDE.md` §Docs asks
  of docs); a carried row's brief left behind.
* **Check**: the script fails when a live row has no brief file, and lists any brief newer than its row's claim.

### 3. One page of the rules in force; spent amendments archived

The standing rules and the amendments that still bind (today the merge rule of Amendment 25, the order of 27, the
pause's leftovers) restated on one page; the 27 amendments moved below a dated cut, unchanged.

* **Removes**: about 38 000 of the 47 216 bytes of rules and amendments (derived: Amendments 1 to 26 total 39 711
  bytes; the in-force page is estimated, not written).
* **Risks**: restating changes a rule's meaning. This is the only option that rewrites the owner's words.
* **Check**: a map, one line per archived amendment, naming the line of the page that carries it or "spent" with why;
  a review row by a session that did not write the page reads the map against the amendments.

### 4. Fewer or event-fired workers

* **Fewer**: with option 1, an idle firing costs a fetch and a 2 s script, so four hourly workers cost little; without
  it, two would halve the idle reads and lengthen the wait for a due row to about 30 minutes (derived).
* **Event-fired**: a worker that finishes a row fires one more worker when that makes a review due. It collides with
  the prompts' "Schedule nothing" and with the 20-minute rule (the fired worker would find the review not yet due),
  so it gains little for a rule change. Not recommended.

## Recommendation

Option 1 now, with its reorder rule: one script and one line at the top of the workers' prompt, the largest gain
for the least change, and the replay proves it on the queue's own history. Option 2 when the next queue file opens
(it starts lean, nothing is moved in a file in use). Option 3 only with its review, after the week's goals. Keep the
four workers.

## Replay

Measured 2026-12-08 23:31 to 23:36 UTC, this session. For each of the **265 claim commits** on
`claude/work-ledger` from 2026-12-06 01:40 to 2026-12-08 23:26 UTC (commits whose message is `<ROW>: claim`), the
script below ran at the claim's parent with the claim's commit time as "now".

* **265 of 265 claimed rows were in the list** (recall 100 %; no miss).
* The list held 3 to 66 rows, median 19; the claimed row was its **first entry 24 times**. The list is the candidates,
  not the pick: needs, the 20-minute rule and Amendment 27's order still chose the row, as they must.

**Scope and limits.** Claims since 12-06 only, the two queue files of that span, and only claims committed with that
message form; the script was written after the history it is checked on (not pre-registered); recall is the only
thing checked, so a row the script lists but a worker must not take is caught by the worker, not by the script. Raw
lines: one per claim, `OK <time> <row> cand#<position>/<list size>`, reproducible with the commands in this section.

```bash
git log origin/claude/work-ledger --since="2026-12-06 00:00" --format='%H|%cd|%s' \
  --date=format-local:'%Y-%m-%d %H:%M' | grep -E '\|[A-Z0-9-]+: claim' > claims.txt   # TZ=UTC
while IFS='|' read h d s; do r=${s%%:*}; python3 due.py "$h^" "$d" | grep -q " $r |" \
  && echo "OK $d $r" || echo "MISS $d $r"; done < claims.txt
```

## The script (sketch, not committed as a tool)

```python
#!/usr/bin/env python3
"""List the queue rows a worker could take at a ledger revision: not done, not blocked, not held/local/owner's."""
import re, subprocess, sys
from datetime import datetime, timezone
rev = sys.argv[1] if len(sys.argv) > 1 else "origin/claude/work-ledger"
now = datetime.strptime(sys.argv[2], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) if len(sys.argv) > 2 else datetime.now(timezone.utc)
def show(p):
    r = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None
coord = show("docs/lines/coordination.md")
qs = re.findall(r"`(docs/queue-\d{4}-\d{2}-\d{2}\.md)`, closes", coord.split("## Queue files")[1].split("\n## ")[0])
out = []
for q in qs:
    t = show(q)
    rows = t[t.index("## Rows"):t.index("## Briefs")]
    for line in rows.splitlines():
        m = re.match(r"\| ([A-Z][A-Z0-9-]+)(.*?)\|", line)
        if not m or m.group(1) in ("row",):
            continue
        name, marks = m.group(1), m.group(2)
        if re.search(r"\*\*(held|local)\b|the owner's\)", marks):
            continue
        s = show(f"docs/queue/{name}.md")
        state = re.search(r"^state: *(\w+)", s, re.M).group(1) if s else "none"
        hb = re.search(r"^heartbeat: *(\d{4}-\d\d-\d\d \d\d:\d\d)", s or "", re.M)
        if state == "started" and hb:
            age = (now - datetime.strptime(hb.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)).total_seconds() / 60
            state = "stalled" if age >= 60 else "running"
        if state in ("none", "stalled", "running", "due"):
            cells = [c.strip() for c in line.split("|")[2:6]]
            out.append(f"{q[11:21]} {state:8} {name} | not before {cells[0]} | needs {cells[1][:160]} | latest {cells[3]}")
print("\n".join(out))
```

## For the owner

Every hour, four workers wake up and, before they know whether there is anything to do, are told to read about
700 000 bytes of rules, rows and briefs, of which today about 22 000 concern rows that are not finished. That is too
much to read whole, so each worker already skims by its own judgement, which is exactly where a missed amendment
would come from. The proposal is a short script that every worker runs first: it lists only the rows a worker could
take, and if the list is empty the worker stops at once, having spent a couple of seconds. Checked against the
queue's own history, the script listed the row actually claimed in all 265 claims since 12-06 (measured). It does
not decide for the worker: it only removes the reading of what is already done. Next, when a new queue file opens,
it would start with only the unfinished rows and keep each brief in its own file, so a working worker reads one
brief instead of five hundred. Rewriting the amendments onto one page is the riskiest step, because it restates your
words, so it waits for a review. One rule found on the way: when an amendment reorders rows, move them in the table
in the same commit; today the table puts a row first that Amendment 27 puts last.
