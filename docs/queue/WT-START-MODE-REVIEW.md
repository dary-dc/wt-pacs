state: done
started: 2026-12-23 04:24 UTC
heartbeat: 2026-12-23 04:28 UTC
by: f7HFwkgy
outputs: claude/work-ledger, docs/queue/WT-START-MODE-REVIEW/findings.md; reviewed PR 703 at 7b13f68b2, not merged

## Plan

Decides: whether PR 703 (`claude/wt-start-mode` 7b13f68b2) is ready to merge into `claude/fast-link-run`, or which fix rows it needs.
Measurement (§Reviews): (1) page commits 589656956 / 17abb6bce / 70f7bb7b5 precede each counted run's head commit and start time (runs 51221572506, 51225691930, read by `gh api`);
(2) the committed rows are what §4/§7 say (arms, cell, rounds, seeded interleave); (3) recompute from the rows: slow counts 16/20 vs 11/20, Fisher p, F0 197 vs 500 ms,
the ProbeRtt split 15 of 16 vs 0 of 4, run 1's 1 of 40; (4) the claims stay inside the fixtures (runners, Chrome headless, netem/tbf, one cell); (5) any arm below its best (WT traced vs WTu).
Theory (e): read quinn-proto 0.11.19 bbr source for `is_min_rtt_expired` and the 200 ms hold.
Code: rerun lab/wt-start-mode tests, redo a sample of mutants, `git diff` against `claude/fast-link-run` for anything outside lab/ and docs/ (server/src untouched), look for the simpler form.
Ends: "ready to merge: branch, commit" or blockers with fix rows appended; findings in docs/queue/WT-START-MODE-REVIEW/findings.md.

## Resume

2026-12-23 04:27 UTC: 04:50 UTC: read PR 703 at 7b13f68b2: page order, rows, recompute (all reproduce), quinn source verbatim, 6 mutants (3 survive), scratch merge onto fast-link-run (line-doc conflict, 12 374 B). Next: write docs/queue/WT-START-MODE-REVIEW/findings.md, note on WT-START-PROBE-RTT-FIX brief, ledger.py done.
2026-12-23 04:24 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: PR 703 (`claude/wt-start-mode` 7b13f68b2) has no blocker. Ready to merge: `claude/wt-start-mode`, 7b13f68b2, into `claude/fast-link-run`, once the line-doc conflict is resolved (m1). Findings: `docs/queue/WT-START-MODE-REVIEW/findings.md`. Recompute: `recompute.py` there.
What holds: each page commit is an ancestor of its counted run's head (runs 51221572506 and 51225691930). The rows match §4 and §7. Every number reproduces from the rows: WT 16/20 slow, WTu 11/20, Fisher p 0.176, F0 197 vs 500 ms, (e) 15/16 slow and 0/4 fast. split.py regenerates both split files byte for byte. The quinn-proto 0.11.19 quotes are verbatim. Nothing changed in server/src. The workflow is within the CI rules. The claims stay inside the fixtures.
(e) is specific to ProbeRtt (measured, recomputed with BBR's mode): 213-257 ms in ProbeRtt under 1 MB in each slow visit, 3-4 ms in each fast one.
Minors: m1 merging onto fast-link-run conflicts in docs/lines/transport.md; resolved, the file is 12 374 B, over 12 288. m2 every slow visit leaves ProbeRtt into ProbeBw (the pipe wrongly declared full while capped) and spends another 108-166 ms under 1 MB; every fast visit leaves into Startup. A note on this was added to WT-START-PROBE-RTT-FIX's brief. m3 fast visits' window falls from ~10 MB to ~255 KB when they leave ProbeRtt. m4 three of six mutants redone here survive, among them the fast cap of the "shown" rule. m5 the change is 2-3 lines, not one.
Fixtures: GitHub ubuntu-24.04 runners, Chrome 158 headless, netem+tbf on a veth pair, 1000 Mbit/s and 40 ms, quinn-proto 0.11.19 bbr. Nothing was rerun on a runner: the review reads the committed rows and traces only.
In plain words: the work is sound. The numbers come out the same when recomputed from its rows, and the cause holds: quinn's BBR runs its "measure the bare round trip" phase at the very start. One more cost sits on top, measured here: after that phase, the slow visits wrongly conclude the link is full and grow slowly for another ~150 ms. The proposed patch should remove both. The patch row stays held for your word.
