# A leaner queue: what a worker's firing reads, and how to read less

A proposal (QUEUE-LEAN, 2026-12-08; its script corrected 2026-12-09 by QUEUE-LEAN-FIX after the review's two blockers,
and again by QUEUE-LEAN-FIX-2 after the second review's third).
Nothing in the workers, their prompts or the procedure is changed by it.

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
| &nbsp;&nbsp;its briefs (502 `###` sections; *corrected 12-09*: read 503) | 404 896 | | |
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

A script on `claude/work-ledger` (sketch: `docs/queue/due.py`, 57 lines, below; *corrected 12-09*: read 53) reads the queue files listed in
`coordination.md` §Queue files that have not closed and the status files, and prints only the rows a worker could take:
no status file, `started` with a heartbeat an hour old (stalled) or one it cannot read (listed as stalled, never
dropped), and `check` for a status file it cannot parse; it skips held, local and the owner's. The prompt's first step
runs it:

* **exit 0 and an empty list** ends the firing with "nothing due" before anything else is read;
* **exit 0 and a list** is read with the rows' needs, and the worker opens only the briefs and amendments it needs;
* **any other exit** (a `check` row, a file it could not read, a listed queue file whose closing time it cannot read,
  a crash) means the worker reads the queue files as today. The script fails open: it can save a read, never cause a
  row of a listed queue file to be missed. *Qualified 12-09*: "listed" means a numbered line of §Queue files; a file
  named only in prose there, or not at all, is read by neither the script nor the procedure.

* **Removes**: on an idle firing, every read but `git fetch` and the script (output 2 224 bytes, 18 lines, 2.1 s,
  measured at `c93576f3e`, 2026-12-09 00:58 UTC; the page first read 1 334 bytes, 13 lines at 12-08 23:30). On a
  working firing, the table scan.
* **Risks**: the script parses marks written in prose (`**held**`, `**local**`, "the owner's"); a new spelling slips
  through. A status file's new spelling of a heartbeat lists the row as stalled, and one without a `state:` line exits
  non-zero, so both cost a full read, not a missed row (the mutants in §Replay). It does not judge needs, the 20-minute
  rule, or an amendment's reorder: those stay the worker's.
* **The check that proves nothing is lost**: replay. At the parent of every claim commit and every stall resume
  since 12-06, the script must list the row that was then taken; and each mutant of §Replay must be listed or exit
  non-zero. Run for this proposal: see §Replay. Kept as a standing check, the coordination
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
script ran at the claim's parent with the claim's commit time as "now".

* **265 of 265 claimed rows were in the list** (recall 100 %; no miss).
* The list held 4 to 68 rows, median 21; the claimed row was its **first entry 16 times**. *Corrected 12-09*: this
  page first read 3 to 66, median 19, and 24 times; the review and QUEUE-LEAN-FIX each re-ran the replay and got 4 to
  68, 21 and 16; the first figures' cause is not found. The list is the candidates, not the pick: needs, the 20-minute
  rule and Amendment 27's order still chose the row, as they must.

**Rerun 2026-12-09, after the review's blockers** (QUEUE-LEAN-FIX, 00:49 to 00:58 UTC, measured; raw rows in
[`docs/queue/QUEUE-LEAN-FIX/`](../queue/QUEUE-LEAN-FIX/), the loop as `replay.sh` there). The script before the fix
("old") and after ("fixed"), each run alone:

| check | old | fixed |
| --- | --- | --- |
| 265 claims, 12-06 00:00 to 12-08 23:27 | 265 listed | 265 listed; every list identical to old's |
| 4 stall resumes (`<ROW>: resumed (stall…`), 12-08 14:36 to 15:36 | 4 listed, stalled | 4 listed, stalled |
| mutant: WS-NGINX-443 `started`, heartbeat `2026-12-09T00:30Z`, at 03:00 (review B1) | **not listed** | listed, stalled |
| the same, heartbeat `2026-12-09 00:30 UTC` | listed, stalled | listed, stalled |
| mutant: WS-NGINX-443 with no `state:` line (review B2) | **crash, exit 1, empty output** | listed as `check`, exit 1 |
| mutant: WS-NGINX-443 `started`, no heartbeat line | **not listed** | listed, stalled |
| at 2026-12-10 12:00, ledger `9c13d8d33`, both files closed (review M1) | 5 rows | 0 rows |
| ledger `19dd42106` (the 12-09 queue file listed, which has no `## Briefs`), at 12-09 01:00 | **crash, exit 1, empty output** | 18 rows, exit 0 |
| the same at 12-10 12:00 | **crash** | 8 rows, of the 12-09 file only |

The last two rows are a third failure of the same kind, found by this rerun: the page's script cut §Rows at
`## Briefs`, which the 12-09 queue file does not have; it crashed at every revision from the commit that listed that file. The fixed script
reads §Rows to the next `## ` heading. The mutants were committed on a detached scratch worktree at `9c13d8d33` (the
review's revision), never pushed.

**Rerun 2026-12-09, after the second review's blocker** (QUEUE-LEAN-FIX-2, 02:43 to 02:46 UTC, measured; raw rows in
[`docs/queue/QUEUE-LEAN-FIX-2/`](../queue/QUEUE-LEAN-FIX-2/)). The script read §Queue files only through lines spelled
`` `docs/queue-<digits and dashes>.md`, closes YYYY-MM-DD HH:MM ``; any other line was skipped, exit 0. Now every
numbered line of §Queue files that names a `` `docs/queue-….md` `` must yield a `closes YYYY-MM-DD HH:MM` (either date
form), or the script prints `check` and exits 1. Probes on scratch commits of ledger `06d56efc8`, never pushed:

| check | before | fixed |
| --- | --- | --- |
| the ledger as it is, at 12-09 03:00 (`docs/queue-client-2026-12-09.md` listed since 02:35) | **15 rows, its 21 rows missing, exit 0** | 36 rows, exit 0 |
| the same at 12-10 12:00 | **8 rows, exit 0** | 29 rows, exit 0 |
| a new file listed `, closes 12-12 23:59 UTC` (no year), at 12-09 03:00 | **its row not listed, exit 0** | `check`, exit 1 |
| the same listed `(closes 2026-12-12 23:59 UTC)` | **not listed, exit 0** | listed, exit 0 |
| the same listed with no closing time | **not listed, exit 0** | `check`, exit 1 |
| the same listed `, closes 2026-12-12 23:59 UTC` | listed | listed |
| the 12-09 file listed `closes 12-11 23:59 UTC` (no year), at 12-10 12:00 | **0 rows, exit 0** ("nothing due") | `check`, exit 1 |
| every listed file closed, at 12-12 00:00 | 0 rows | 0 rows |
| 285 claims, 12-06 00:00 to 12-09 02:41 | 285 listed | 285 listed; the 281 before 02:35 identical to before's |
| 4 stall resumes | 4 listed, stalled | 4 listed, stalled |

The first row is the blocker live, not a probe: the client queue file was listed at 02:35, and its name has letters,
which the old path pattern did not accept; from then until this fix the page's script left its rows out with exit 0.
The last four claims of the replay (02:36 to 02:41) are listed by both scripts because the row taken was in another
file; their lists differ only by the client file's rows. The label before each listed row is now the file's whole stem
(`client-2026-12-09`, not `client-202`).

**Rerun 2026-12-10, after the third review's blocker** (QUEUE-LEAN-FIX-3, 14:38 to 14:43 UTC, measured; raw rows, the
probe script and the mutants in [`docs/queue/QUEUE-LEAN-FIX-3/`](../queue/QUEUE-LEAN-FIX-3/)). B4: the script read only lines
spelled `N. ` with a backticked path, so a file listed as a bullet, as `5)` or indented was skipped, exit 0. The review's
sketch (read every path in the section) closes it but fails on the ledger as it is today: §Queue files' new paragraph names
`docs/queue-2026-11-24.md` in prose, so the sketch prints `check`, exit 1, at every firing, and every worker reads
everything. The installed script reads the section's list items only (`*`, `-`, `+`, `N.`, `N)`, any indent); every queue
file an item names must yield a closing time, or `check`, exit 1; prose is not a listing. Probes on scratch commits of
ledger `45746873d`, never pushed, at 12-10 14:40 unless said:

| check | before (FIX-2) | review's sketch | installed |
| --- | --- | --- | --- |
| the ledger as it is; the same at 12-11 12:00 | 10 rows | **`check`, exit 1** | 10 rows, identical |
| a new file listed as `* `, `- `, `5)` or `   5. ` | **its row not listed, exit 0** | `check`, exit 1 | listed |
| listed `5. ` with no year, or no closing time, or closes on the next line | `check` | `check` | `check` |
| two files on one item, one closing time | **the second not listed, exit 0** | `check` | `check` |
| no backticks, a link, bold | not listed / listed / listed | `check` | listed |
| a file named only in prose, with or without a later "closes" | ignored | `check` | ignored |
| every listed file closed, at 12-12 00:00 | 0 rows | `check` | 0 rows |
| 353 claims, 12-06 00:00 to 12-10 14:36 | 353 listed | (not run) | 353 listed; every list identical to before's |
| 5 stall resumes | 5 listed, stalled | (not run) | 5 listed, stalled |

Four mutants of the installed script, each caught by a probe: the unread check removed (no year, no closing time, two
files, wrapped: listed silently), numbered items only (the bullets and `5)`), no indent (the indented item), prose read
(the ledger as it is: `check`). Limit: a file named only in a link relative to the page (`../queue-….md`) is not matched
by any of the three, so it is skipped, exit 0; the section links none today.

**Scope and limits.** Claims since 12-06 only, the two queue files of that span, and only claims committed with that
message form; the script was written after the history it is checked on (not pre-registered); recall is the only
thing checked, so a row the script lists but a worker must not take is caught by the worker, not by the script. Raw
lines: one per claim, `OK <time> <row> cand#<position>/<list size>`, reproducible with the commands in this section.

```bash
git log origin/claude/work-ledger --since="2026-12-06 00:00" --format='%H|%cd|%s' \
  --date=format-local:'%Y-%m-%d %H:%M' | grep -E '\|[A-Z0-9-]+: claim' > claims.txt   # TZ=UTC
while IFS='|' read h d s; do r=${s%%:*}; python3 due.py "$h^" "$d" | grep -q " $r |" \
  && echo "OK $d $r" || echo "MISS $d $r"; done < claims.txt
# the stall resumes the same way, from: grep -E '\|[A-Z0-9-]+: resumed \(stall'
```

## The script

As corrected 2026-12-09 (QUEUE-LEAN-FIX, then QUEUE-LEAN-FIX-2: the listing's lines). The first sketch, 32 lines, is in this file's history at `9c13d8d33`.
*Corrected 2026-12-10* (QUEUE-LEAN-FIX-3): installed as [`docs/queue/due.py`](../queue/due.py) on `claude/work-ledger`, which
is the source from now on; the heading read "sketch, not committed as a tool". §Queue files is read through its list items
(any marker, any indent), as §Rerun 2026-12-10 says.

```python
#!/usr/bin/env python3
"""List the queue rows a worker could take at a ledger revision; exit 1 when anything could not be read."""
import re, subprocess, sys
from datetime import datetime, timezone
rev = sys.argv[1] if len(sys.argv) > 1 else "origin/claude/work-ledger"
now = datetime.strptime(sys.argv[2], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) if len(sys.argv) > 2 else datetime.now(timezone.utc)
STAMP = r"(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)"  # both forms in use: `2026-12-09 00:30 UTC` and `2026-12-09T00:30Z`
def show(p):
    r = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None
def stamp(day, hm):
    return datetime.strptime(f"{day} {hm}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
def state(name):
    s = show(f"docs/queue/{name}.md")
    if s is None:
        return "none"
    st, hb = re.search(r"^state: *(\w+)", s, re.M | re.I), re.search(r"^heartbeat: *" + STAMP, s, re.M)
    if not st:
        raise ValueError("no state line")
    if st.group(1).lower() != "started":
        return st.group(1).lower()
    if not hb:
        return "stalled"  # a heartbeat it cannot read lists the row, never drops it
    return "stalled" if (now - stamp(*hb.groups())).total_seconds() >= 3600 else "running"
out, failed = [], False
try:
    listing = show("docs/lines/coordination.md").split("## Queue files")[1].split("\n## ")[0]
    PATH = r"docs/queue-[\w.-]+?\.md"
    items = "\n".join(re.findall(r"^[ \t]*(?:[-*+]|\d+[.)])[ \t].*$", listing, re.M))  # list items, any marker or indent; prose is not a listing
    queues = [(m.group(1), stamp(m.group(2), m.group(3))) for m in re.finditer(f"({PATH})[^\n]*?\\bcloses " + STAMP, items)]
    unread = set(re.findall(PATH, items)) - {q for q, _ in queues}
    if unread:
        raise ValueError(f"no closing time read for {sorted(unread)}")  # never skip a listed file
    assert queues, "no queue file listed"
except Exception as e:
    print(f"check    docs/lines/coordination.md §Queue files: {e!r}")
    sys.exit(1)
for q, closes in queues:
    if now > closes:
        continue
    try:
        rows = show(q).split("\n## Rows")[1].split("\n## ")[0]
    except Exception as e:
        out.append(f"{q[11:-3]} check    {q}: {e!r}"); failed = True; continue
    for line in rows.splitlines():
        m = re.match(r"\| ([A-Z][A-Z0-9-]+)(.*?)\|", line)
        if not m or m.group(1) == "row" or re.search(r"\*\*(held|local)\b|the owner's\)", m.group(2)):
            continue
        try:
            s = state(m.group(1))
        except Exception:
            s, failed = "check", True
        if s in ("none", "stalled", "running", "check"):
            cells = [c.strip() for c in line.split("|")[2:6]]
            out.append(f"{q[11:-3]} {s:8} {m.group(1)} | not before {cells[0]} | needs {cells[1][:160]} | latest {cells[3]}")
print("\n".join(out))
sys.exit(1 if failed else 0)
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

*Added 12-09*: the review found that the first script could lose a row a worker had abandoned, when that row's
time stamp was written in the other date form some sessions use, or when its file was malformed: it would then have
told every worker "nothing due". It also stopped working the moment the newest queue file opened, because that file
is laid out a little differently. All three are fixed: the script now reads both date forms, lists any row it is
unsure of rather than dropping it, and when anything at all goes wrong it says so, and the worker falls back to
reading everything as today. Rechecked on the same 265 claims and the four resumed rows: none missed.

*Added 12-09, later*: the second review found one more way the script could go quiet: it learns which queue files are
open from one hand-written line each in the coordination page, and it ignored any line written a little differently.
That had already happened, unnoticed, when the client's queue file was listed this morning: its name has letters, the
script did not recognise it, and left its 21 rows out. Now every numbered line there that names a queue file must
give a closing date the script can read, or it says "check" and the worker reads everything. Rechecked on 285 claims
and the four resumed rows: none missed.

*Added 12-10*: the third review found that the last fix had opened the same kind of hole: a queue file listed with a
bullet point, or indented, would have been ignored. Its suggested fix would have tripped on today's page, which now
mentions a queue file in a sentence, and sent every worker back to reading everything. The script now reads the
listed items, however they are marked, insists on a closing date for every file they name, and ignores sentences.
Rechecked on all 353 tasks taken since 12-06 and the five resumed rows: none missed, every list the same as before. It
is now installed as `docs/queue/due.py`, so every worker runs it first, as you decided.
