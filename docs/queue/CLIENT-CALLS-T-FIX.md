state: done
started: 2026-12-06 17:17 UTC
heartbeat: 2026-12-06 17:19 UTC
by: wJ6k6hLe
outputs: claude/client-calls-t 5b059f0df, 4409827a6, 3eba758a5 (docs only, no PR, nothing merged); docs/lines/coordination.md §Decisions this week, one line (387c8f0eb)
## Resume
Done 2026-12-06 17:19 UTC. Nothing to resume. CLIENT-CALLS-T-FIX-REVIEW is next (a session that wrote none of CLIENT-CALLS-T, its review or this fix):
git diff 23f70d5d0..3eba758a5 on claude/client-calls-t; re-derive with python3 lab/client-calls/cell_t_summary.py on both rows files
(the review's is lab/viewer/rows/client-calls-t-4x-review.jsonl on claude/client-calls-t-review b992b8199).
Note: claimed at 17:17, about two minutes before the review's last push (16:58:54) was 20 minutes old.
## Result
B1 closed in place in transferred-buffer-per-frame.md §Cell T at 4×: the verdict now says the first 9 rounds were unresolved by
the A/A while T failed its hold test, and a dated section records the review's 9 position-balanced rounds: A/A 1.054 (mean 1.024,
0.976-1.071, includes 1), transfer/shared fill median 1.106 (tolerance 1.054; mean 1.073, 1.011-1.136), first -23 ms (tolerance 44):
T fails at 4x on dbts_b1's fill, named a regression of the default for the owner. Derived from the same rows: transfer/shared'
1.050 (1.003-1.095); against both shared arms' mean 1.073 (1.011-1.110), slower 7 of 9; pooled 18 rounds 1.058 mean (1.019-1.097),
slower 14 of 18, with shared'/shared itself 1.037 (1.006-1.067). Every review number re-derived; its "95 %" intervals are the mean's,
beside a median, and the page says so. m1: design.md's lab-only line said "transferred buffers" (now "shared frames") and the
owner's setting named the refused "transfer"; both fixed, and its line moved. m2: the caps are per thread without `cores` (slow
threads on a fast box, many-threaded decode slowed under 4x), stated. m3: the busy share at the fill sample spans from the previous
load's last sample and shows no saturation under per-thread caps, stated. Product untouched; comment budget and check_links green;
the gate not run (docs only). Fixtures: dbts_b1 and dbts_a1 (one dataset), two 4-core cloud containers, headless Chromium,
software decode, per-thread caps, loopback; no Firefox, phone or WebKit.

For the owner, in plain words: the page said the big-series test was undecided and the default safe; its own rule had already
flagged a slowdown, and the reviewer's 9 extra rounds settle it on this test rig: handing each decoded frame over (today's default,
chosen because it lets the browser free memory) makes the big series fill about 5 % slower on threads slowed to a quarter speed,
with no delay to the first picture. Two identical arms differ by nearly as much, so it is small and real by the rule, not large.
Nothing changed in the product: keeping the memory win or going back to shared frames is your call, perhaps after the phone run.
