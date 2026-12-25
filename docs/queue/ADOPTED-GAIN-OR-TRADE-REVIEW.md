state: done
started: 2026-12-25 17:44 UTC
heartbeat: 2026-12-25 17:49 UTC
by: Xa243Q7i
outputs: claude/work-ledger a9bdeb505, docs/queue/ADOPTED-GAIN-OR-TRADE-REVIEW/page.md; no PR

## Plan

Blind review of both pages (§Reviews): this session wrote neither (by: p1rsME1o, MewBDEiZ). Read at `claude/release-v0` `9c7399ff8`, the tip both pages read.
Decided: five verdicts recomputed from the raw rows their evidence pages cite, two of them the most in favour of a change:
CLIENT 14 (one downloader, gain) and CLIENT 23 (dav1d on need, gain); then CLIENT 4 (re-dial spacing, bounded),
CLIENT 12 (next run after its frames, gain) and SERVER T1 (`bbr`, trade). Swap one for another only if its raw rows are absent, and say so.
For each: find the raw rows, recompute the quoted numbers (medians, counts, void), check void mixed in, compare the verdict.
Also: both pages' scope (did a list leave out a behaviour change?), the appended rows' briefs against their findings, the in-place corrections on PR 902.
Checked by a script per verdict in `docs/queue/ADOPTED-GAIN-OR-TRADE-REVIEW/`, outputs committed; findings in `page.md` there.
Ends "ready to merge" is not asked (no branch here to merge but PR 902: say whether it is ready) or fix rows; plain words for the owner last.

## Resume

2026-12-25 17:48 UTC: Five verdicts recomputed (c14 c23 c4 c12 t1 .py/.txt): all stand; minors: CLIENT 4's 20 s number, T1's LOSS K is J3, the phone pairs predate the adoption. Next: page.md, the two pages corrected in place, done
2026-12-25 17:46 UTC: CLIENT 14, 23, 4, 12 recomputed (c*.py, c*.txt in the row's folder): all stand; 4's 20 s loss is +0.46 s median, to +0.60, not 'about 0.4'. Next: SERVER T1 from the RANKED-ADOPT rows, then page.md
2026-12-25 17:44 UTC: claimed. Next: the brief.

## Result

Blind review of both pages at `claude/release-v0` `9c7399ff8`; nothing run, five verdicts recomputed from committed raw rows by new scripts (`docs/queue/ADOPTED-GAIN-OR-TRADE-REVIEW/`, `page.md` and `c14 c23 c4 c12 t1 t1b .py/.txt`, `t1-phone.txt`).
Most in favour of a change: CLIENT 14 (one downloader, gain) and CLIENT 23 (dav1d on need, gain): every quoted number comes out again; 14's void (25 of 96, unequal by arm on LOSS) put back moves nothing past a margin.
CLIENT 12 (gain) and CLIENT 4 (bounded) stand; 4's 20 s loss is +0.46 s at the medians, to +0.60, not "about 0.4", and the budget's 25 s against 26 s was unnamed (m1, m2).
SERVER T1 (`bbr`, trade) stands, a little stronger: the phone's 9 of 10 Wi-Fi pairs predate the adoption (11-11, shared stream); the undo's form is measured as far jump's arm C, better in every cell (m4). The 28.8/13.6 MB quoted as LOSS K is LOSS J3, in the page and in `docs/adr/stream-shape.md` §Adopted (m3).
No blocker; m1–m4 corrected in place on the two ledger pages; the ADR's one word left for the row that gathers minors.
PR 902: ready to merge: `claude/adopted-gain-or-trade-client`, `1c6651116` (docs only; CI did not run). This row merges nothing. No line doc changed: the row has no output branch.
For the owner: all five checked verdicts hold. The two big wins are real. The re-dial change costs about half a second on a long drop, likely luck of timing. Going back to the old congestion controller is better supported than the page said, and the combination it recommends is already measured. Your decision.
