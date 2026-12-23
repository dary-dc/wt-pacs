state: started
started: 2026-12-23 00:19 UTC
heartbeat: 2026-12-23 00:33 UTC
by: iMxPnuvU
outputs: (none yet)

## Plan

Blind review of `claude/session-close-on-leave` 979ffb86f (PR 690) by §Reviews and SESSION-CLOSE-ON-LEAVE's brief.
1. Read the diff against the brief: option (a), the check first, the back-forward cache source, nothing outside the brief.
2. Rerun the claims here: release `series-server`, `check.mjs --leave` under playwright 1.56.1's Chromium 141, at
   `524e57ed0` (red expected) and at the tip (green expected), interleaved; and under the preinstalled Chromium.
3. Mutants: the tip without the `pagehide` line; without the page's own `close` to each downloader (the worker says red under 141).
4. Look for the simpler form (double close, the `pageshow` reload, the check's own close) and read the downloader's `close`.
5. Gate on the tip as far as this container runs it; CI's run read. Findings in `docs/queue/SESSION-CLOSE-ON-LEAVE-REVIEW/findings.md`.
Ends "ready to merge: branch, commit" or appends fix rows and their review.

## Resume

2026-12-23 00:33 UTC: Rows pushed (leave-rows.txt): under 141 base, no-pagehide and no-direct-close red 3/3 each, tip green 3/3; under 159 all 12 green. Next: tip's other viewer arms under 141 (TS), gate --quick --no-browser, findings.
2026-12-23 00:25 UTC: Built series-server and the grey series in /tmp/claude-0; playwright 1.56.1 Chromium 141 in the scratchpad; tip green once under 141. Next: /tmp/claude-0/run.sh, base, tip and two mutants interleaved under 141 and 159, 3 each; then the findings.
2026-12-23 00:19 UTC: claimed. Next: the brief.

## Result
