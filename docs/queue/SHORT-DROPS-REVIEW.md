state: done
started: 2026-12-23 06:20 UTC
heartbeat: 2026-12-23 06:25 UTC
by: 4YnJVXap
outputs: claude/work-ledger 9d2cc9e50 (findings, fix rows); PR 715 not merged

## Plan
Decided: is PR 715 (`claude/short-drops`) sound by §Reviews (measurement and code)? Checks, simplest first:
1. Page pushed before the first counted run: `f91cccf2e` (page) precedes run 51258222926 at `91658dd4e`; diff the page from f91cccf2e to tip, flag any edit to predictions or protocol after the run.
2. Rows are what the page says: cells, rounds, arms, seeded interleave, reads; 378 rows, none void.
3. Recompute: rerun `lab/short-drops/summary.py` on the committed rows, compare to `summary.txt` and the page's numbers (12/12, 6/6, 108/108, 0/378).
4. Claims inside fixtures (CI macOS runners, loopback cuts, browser versions), behaviour only, no time quoted as a phone's.
5. Arms below their best (e.g. Firefox's cut reaching the page; the post-run reader change `8fc870f1a`).
6. Sources quoted verbatim where checkable; code: rig and workflow match the queue's CI rules; nothing outside the brief changed; line doc size.
Blockers append SHORT-DROPS-FIX and its review; else "ready to merge: claude/short-drops, <commit>".

## Resume

2026-12-23 06:20 UTC: claimed. Next: the brief.

## Result

PR 715 (`claude/short-drops` at `b9f2cc826`) reviewed blind; one blocker, not merged: `docs/queue/SHORT-DROPS-REVIEW/findings.md`.
Held: page and predictions at `f91cccf2e` before counted run 51258222926 (`91658dd4e`, success); 378 rows, interleaved by seed 1223, byte-identical to the run's six artifacts; `summary.py` reproduces `summary.txt`, an independent reader the page's table; sources fetched and quoted verbatim; claims inside two macOS runners, loopback, behaviour only.
B1: the gate's "no personal path" step fails on the six committed `rows/*/caddy.log` (`/Users/runner/...`); it passes on the base. m1–m4: the run's end time, Safari's negative connect times read as "new connection", "commonest" for "bulk of lost time", the design line's missing "loopback alias".
SHORT-DROPS-FIX and SHORT-DROPS-FIX-REVIEW appended (`9d2cc9e50`); VIEWER-ACROSS-DROPS now waits on the fix review. Line doc not touched: this row pushes to no branch; the fix row updates it.
Fixtures and limits: GitHub macOS 15 and 26 runners, Safari 27.2, Chrome 159, Firefox 162; a loopback alias removed or a `pf` drop, not a radio or a phone; three rounds a cell; the gate's other steps not run here (no WASM build).
For the owner: the measurement is sound — what it says Chrome, Safari and Firefox do in a short drop is what its rows show, and the papers say what it quotes. One thing must be fixed before it can merge: six server log files copied from the test machines contain that machine's home folder, which the repository's check forbids. Deleting them loses nothing. Four sentences also need tightening so they say no more than the rows show.
