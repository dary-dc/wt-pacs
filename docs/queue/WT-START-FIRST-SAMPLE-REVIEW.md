state: done
started: 2026-12-23 17:35 UTC
heartbeat: 2026-12-23 17:40 UTC
by: RbBX6dob
outputs: claude/work-ledger bf98e1e66: docs/queue/WT-START-FIRST-SAMPLE-REVIEW/findings.md; reviewed claude/wt-start-window-read 257a0f240, PR 744

## Resume

2026-12-23 17:37 UTC: 2026-12-23 17:37 UTC: code claims rerun (bbr_s_ passes both builds; mutant = patch at 1cf3b2aa2 fails 0ns vs 40ms; patch_crate --check applies). Next: page-before-run order, rows vs page, recompute §16 from rows, fixtures, arms' best; findings to docs/queue/WT-START-FIRST-SAMPLE-REVIEW/findings.md
2026-12-23 17:35 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23, blind: no blocker. Ready to merge: `claude/wt-start-window-read`, `257a0f240` (PR 744, into `claude/wt-start-probe-rtt`); not merged here.
Checked: §15 pushed before each counted run (f8443d20a before b183b60c4, 514dc6f79 before 4816a362b; run heads match); rows carry page and seed; 120 visits, none failed, every frame exact; split.py reproduces split-run-5/6.md byte for byte; an independent recompute (findings dir, recompute.py) gives §16's table and three tests.
Code rerun: the patch applies; bbr_window passes with and without the feature; mutant redone (patch at 1cf3b2aa2: 0ns vs 40ms); the line is quiche's clause, the one-clause form. Nothing outside the brief; line doc 12 277 B on a scratch merge; links: the 3 pre-existing.
Findings (`docs/queue/WT-START-FIRST-SAMPLE-REVIEW/findings.md`): n1, §16's "18-25 packets a counted drop" is 17.8-29.7 (median 20.8), one visit above the 24-packet send the theory names; n2, "a median 718-779 drops" sums netem's and tbf's equal counters (one count: 359-389.5). Neither enters the verdict; both handed to SHAPER-DROP-COUNT's brief (bf98e1e66), which owns that correction. n3 (two jump medians rounded by 1 ms), n4 (WTs and WTf share a banner): minors, no fix row.
Fixtures as the page's: GitHub runners, Chrome 158 headless, netem+tbf, 1000-40 and 300-40, the first ~1.5 s. The line doc is the output branch's, not this row's; not edited.
For the owner, plainly: the test that found the fix is sound. The code change does what it says, the test catches its absence, and the numbers behind "no late starts, no stuck windows, first image ~275 ms" come out the same when recomputed from the raw rows. Two side numbers about the test link's drop counter are off and are passed to the row already reading that counter.
