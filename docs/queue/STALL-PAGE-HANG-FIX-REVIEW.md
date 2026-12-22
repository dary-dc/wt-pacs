state: done
started: 2026-12-22 23:10 UTC
heartbeat: 2026-12-22 23:12 UTC
by: n8HigvW4
outputs: claude/work-ledger, docs/queue/STALL-PAGE-HANG-FIX-REVIEW/findings.md; reviewed claude/stall-from-oldest-ask a34f6de0f (PR 668); fix rows appended

## Plan

Blind review of `claude/stall-from-oldest-ask` `cbf18c58d..a34f6de0f` (PR 668). (1) Recount `done` from
`dark-rows.jsonl` and the 0/80 lines of `dark-first.txt`; check every changed count against them. (2) Read `run.mjs`
and `fetch.js`: an unfinished page's result is missing, printed as empty. (3) Check the cited #681 page at `b8436ca0f`
says what is quoted (56 and 72 of 80 at 300 s). (4) Diff: only the page and its line doc. (5) The gate's doc steps on
the branch and on its merge into `claude/release-v0`: `check_links.py`, the line-doc size step. Blockers append
STALL-PAGE-HANG-FIX-2 and its review; none ends "ready to merge".

## Resume

2026-12-22 23:10 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/stall-from-oldest-ask` `cbf18c58d..a34f6de0f` (PR 668, draft, into `claude/release-v0`): one blocker, not ready to merge; STALL-PAGE-HANG-FIX-2 and its review appended.
Counts recomputed from the rows (*measured*): `dark-rows.jsonl` `release` `done: false` 3 of 7 (each ~600 s, no error), `built` 0 of 7; `dark-first.txt` `release` 2 of 6 at 0/80 with no error, `built` 1 of 6 "Opening handshake failed.". 5 of 13 unfinished and 12 of 13 finished, as the page now says. `run.mjs:84` and `fetch.js:99-103` show an unfinished page prints as empty; #681's page at `b8436ca0f` says 56 and 72 of 80, as quoted. Only the page and its line doc changed.
B1: `docs/lines/transport.md` is 13 011 bytes on the merged tree (12 279 on `claude/release-v0`), over the gate's 12 288 (`scripts/gate.sh:88-89`); PR 668 grew it and this fix left it over.
m1: "It did not hang" states as measured what the rows did not record: unfinished is measured, still loading is inferred from #681. m2: the doubling wait is theory and is not labelled.
Findings: `docs/queue/STALL-PAGE-HANG-FIX-REVIEW/findings.md`. `check_links.py`: the same 3 unresolved before and after. Not run: the whole gate, which this docs-only review did not need; no CI run on `a34f6de0f`. Line doc not touched: the branch is not this row's, and touching it would make B1 worse.
Fixtures: the stall run's rows (loopback, userspace relay, headless Chromium, one container), recounted, not rerun.
For the owner: the corrected counts are right, and so is the reason. The old viewer's pages were still unfinished when the test stopped them, and the test tool printed that as "nothing delivered". But the page says outright that they "did not hang". Those runs never recorded that, so the page should say it was inferred. More pressing: this branch makes the transport line doc too long for the gate, so merging it would turn the release branch red. A small docs fix row has been queued for both.
