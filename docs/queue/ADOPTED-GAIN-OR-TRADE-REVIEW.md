state: started
started: 2026-12-25 17:44 UTC
heartbeat: 2026-12-25 17:48 UTC
by: Xa243Q7i
outputs: (none yet)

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
