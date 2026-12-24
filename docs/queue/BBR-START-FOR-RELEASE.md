state: done
started: 2026-12-23 23:58 UTC
heartbeat: 2026-12-24 00:42 UTC
by: 5DxVQvA1
outputs: claude/bbr-start-for-release 3fb8b6850, PR 785; run branch claude/bbr-start-for-release-run a7951c421; run 51472440463

## Resume

2026-12-24 00:40 UTC: Run 1 rows pushed on the run branch (a7951c421, lab/bbr-start/rows/read-run-1.md): FIX F0 -197/-226 ms, fill -22/-20 %, but bytes test fails in both cells (+0.11x q10, +0.03x l1) and F0 interval test fails at q10. Next: §5 + verdict on the patch branch, overshoot row appended, line doc, PR, done.
2026-12-24 00:23 UTC: Smoke 51470603967 read (all steps; REL ProbeRtt 2 of 2, FIX 0). Counted run 51472440463 at bda926f58 (page 672cece23) running. Next: when done, download artifacts (gh api runs/51472440463/artifacts) into lab/bbr-start/rows on the run branch, read.py > rows/read-run-1.md, §5 + design line + line doc on claude/bbr-start-for-release, upstream text final, draft PR into claude/release-v0, ledger done.
2026-12-24 00:11 UTC: Page at 672cece23 (§4 amended before any run). Run branch claude/bbr-start-for-release-run f0cb054aa: smoke run 51470603967 (plan.json mode smoke). Next: read the smoke, set plan.json mode counted + push, wait (gh api runs), download artifacts to lab/bbr-start/rows, read.py, §5 on patch branch.
2026-12-24 00:08 UTC: Page pushed at 7a6792efc (docs/transport/evidence/bbr-clock-at-start.md §1-4: harms read, protocol and margins); gate's touched steps green (gate.log). Next: run branch claude/bbr-start-for-release-run (rig from PR 744 + REL/FIX arms, cells 1000-40-q10, 300-40-l1), smoke then counted, then §5, upstream text final, line doc, PR.
2026-12-24 00:03 UTC: Steps 1-2 done: one patch (bbr-clock-at-start) + both tests on claude/bbr-start-for-release db11d9d91; unpatched fails the Startup test, clock-only mutant fails the window test. Next: gate, then step 3 harm reading + protocol page, then CI runs.
2026-12-23 23:58 UTC: claimed. Next: the brief.

## Result

Done. Draft PR 785 (`claude/bbr-start-for-release` 3fb8b6850 into `claude/release-v0`): one quinn-proto patch (`bbr-clock-at-start`: PR 744's form, keeps `Bbr::new`'s signature, with the first-sample clause), both studies' tests; the unpatched build fails the Startup test, a clock-only mutant fails the window test. Page `docs/transport/evidence/bbr-clock-at-start.md` (protocol pushed at 672cece23 before any run); text for quinn's maintainers `docs/transport/upstream-quinn-bbr-start.md`, ready, not sent.
Run 51472440463 (measured; rig and rows on `claude/bbr-start-for-release-run` a7951c421): one GitHub ubuntu-24.04 runner, Chrome 158 headless, veth + netem/tbf, cells 1000 Mbit/s 40 ms 10 ms queue and 300 Mbit/s 40 ms 1 % loss, `dbts_b1` frames 0-15 and 40, REL against FIX interleaved, 80 visits, none void, host under half a core.
Gain: first image median 468→271 ms and 517→291 ms; fill 816→636 and 1479→1184 ms; REL in ProbeRtt in 40 of 40 visits, FIX in 0.
Worst cell: 1000-40-q10, bytes sent per byte needed 1.387× against the release's 1.275× (lossy cell 1.398× against 1.369×).
Verdict by the page's rule: not recommended as is (bytes test fails in both cells; first-image interval test fails at the shallow queue: REL's 3 lucky visits).
Harms read from code (theory): the first min-RTT value is quinn's 333 ms initial RTT in both builds; a moved path's new controller loses its pause too; a competing-flow queue and 10 s in not measured.
Gate: gate.sh stops at prerequisites here (wasm-pack not installed); touched steps green (gate.log); gate.yml does not run on the branch.
Found and queued: PATCH-APPLY-SILENT-FIX (a `diff --git`-headed patch is skipped silently in a build under target/) and BBR-START-UNDER-BOUND (the same cells under `bbr-bound`), each with its review.
In plain words: today's server pauses at the start of every connection, so the first image usually arrives about a fifth of a second late. The patch removes that pause, and the image and the whole fill arrive sooner on both test links. But on these links the server already resends a quarter to a third of what it sends, and with the patch it resends a little more, up to a tenth more of the bytes the reader needs. We set a rule before the run that more bytes means no, so the answer here is "not yet". The next row tries the patch together with the server's existing option that limits that waste.
Owner decision: take the patch now for ~200 ms on every first image at 0.03–0.11× more bytes, or wait for BBR-START-UNDER-BOUND.
