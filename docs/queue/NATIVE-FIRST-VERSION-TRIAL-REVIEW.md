state: done
started: 2026-12-23 18:19 UTC
heartbeat: 2026-12-23 18:28 UTC
by: A8Ns6vib
outputs: docs/queue/NATIVE-FIRST-VERSION-TRIAL-REVIEW/findings.md (c931cc30d); PR 768 ready to merge at dc65f17f8, not merged

## Plan

Decides: whether PR 768 (`claude/native-first-version-trial` dc65f17f8) is ready to merge into `claude/native-first-version`, or which fix rows it needs. Not merged by this row (its row says so).
(1) Order: the page `26e830e4a` committed and pushed before run 51394052771 started; §1-4 of the page unchanged after the run.
(2) Build against §5's build list: each piece present; each new test mutated by the reviewer (the page's named mutations redone), tests run.
(3) Rows: run 51394052771's artifact downloaded and diffed against the committed rows; `first_version_rows.py` rerun; P1-P5 counts recomputed independently from `rows.tsv`/`switch.tsv`.
(4) Verdict against §5's refutation rules, scope kept to the emulation; arms at their best; the appended fix rows match what the rows show.
Output: `docs/queue/NATIVE-FIRST-VERSION-TRIAL-REVIEW/findings.md` on this branch; "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-23 18:25 UTC: independent recount matches P1-P5; build ok, 33 switch-client tests + rows test pass. Findings so far: server's new connection already starts at BBR's 240000 window (fix row (b) moot); B-dead move late 4/12 unreported; 10/14 not 9/15 split. Next: mutations (lab: cargo test -p switch-client), then findings.md.
2026-12-23 18:20 UTC: order checked (page 26e830e4a in a748d1a71's tree, one run 51394052771, §1-4 unchanged after); artifact 17689384700 equals committed rows (cert.pem left out, SOURCE added); first_version_rows.py reproduces runs.tsv and summary.txt. Next: independent recount from rows.tsv, code read against §5, mutations (cargo test in lab/switch-client).
2026-12-23 18:19 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. Blind review of PR 768 (claude/native-first-version-trial dc65f17f8) against first-version.md §5 at 377388818: no blocker. Ready to merge: claude/native-first-version-trial, dc65f17f8 (into claude/native-first-version; not merged here, as the row says).
Order holds: page 26e830e4a is in the tree of a748d1a71, the only run (51394052771); §1-4 and the code unchanged after it.
Rows: the run's artifact equals the committed rows (cert.pem out, SOURCE in); first_version_rows.py reproduces runs.tsv and summary.txt byte for byte; an independent reading from rows.tsv gives the same P1-P4 numbers.
Build: every piece of §5's list present; 33 switch-client tests and the rows test pass; the page's nine Rust and five Python mutations redone, all killed.
Verdicts follow §5's rules: P1 refuted (2 of 12, both at phi under 0.30 s - D_rt), P2's formula refuted (9 of 12 outside the band, 11 below -0.10 s), P3-P5 hold.
M1 (theory, no verdict moves): by source the server already starts every new connection at BBR's 240 000-byte window, the moved path's, and that window is above the link's 200 kB bandwidth-delay product. So the transfer fix's option (b) does nothing; its brief is amended (read (c) first, correct §5's sentence in place).
Minors m1-m4 in findings.md: the move late in 4 of 12 B-dead rounds, not reported; the transfer split is 10/14, not 9/15; B-dead's late sum compared with a one-frame prediction; summary() counting rules untested (3 mutants survive).
The line doc's "blind review next" is left to the merge (this row has no branch of its own).
In plain words: the trial was run as promised and its numbers check out from the raw data. Its conclusions stand. One explanation in it is wrong: a new connection does not start with a smaller window than a moved one. The follow-up row now looks for the real cause and no longer tries a setting that is already in place.
