state: done
started: 2026-12-06 17:39 UTC
heartbeat: 2026-12-06 17:40 UTC
by: hcXDobFK
outputs: findings here; claude/client-calls-t 18f269626 (one rounding digit corrected in the page, n1; docs/lines/client.md); docs/lines/coordination.md §Decisions this week, the line's last clause; no PR, nothing merged
## Resume
Done 2026-12-06 17:40 UTC. Nothing to resume. No blocker, so no fix row appended.
## Findings (git diff 23f70d5d0..3eba758a5 on claude/client-calls-t, against docs/queue/CLIENT-CALLS-T-REVIEW.md)

Checked and holding:
* Scope: the fix touches docs/client/design.md, docs/client/evidence/transferred-buffer-per-frame.md and docs/lines/client.md only; no code, no rows, no script. Nothing beyond B1 and m1-m3 changed in substance.
* B1 closed: the verdict is corrected in place, dated, and quotes what it read before ("unresolved", "the default does not change (T failing is what would reverse it)") and the failed hold test (fill 1.097 > 1.051, first +76 > 55 ms). The rerun has its own dated section (rows file, script, branch and commit b992b8199, 27 loads, six orders plus the reversed cycle). The verdict follows the registered rule as written in the page (§The rule, before any row): the rerun's A/A interval includes 1, so it is not "unresolved"; the fill median 1.106 exceeds 1 + 0.054; first and cine hold: T fails at 4x on dbts_b1's fill. Named for the owner in design.md and in docs/lines/coordination.md §Decisions this week (387c8f0eb), with the evidence's quality (rounds, interleaving, A/A, fixtures, rig) and who decides.
* Every number re-derived (measured rows, derived ratios): python3 lab/client-calls/cell_t_summary.py on lab/viewer/rows/client-calls-t-4x.jsonl and on claude/client-calls-t-review's lab/viewer/rows/client-calls-t-4x-review.jsonl reproduces the first table and the rerun's registered lines exactly; the derived and pooled ratios by a scratch script reading fillMs per round with the script's own t table (t 2.31 at n 9, 2.11 at n 18): transfer/shared' 1.050, mean 1.049 (1.003-1.095), slower 8 of 9; transfer against both shared arms' mean 1.073, mean 1.060 (1.011-1.110), slower 7 of 9; pooled 18: against the mean 1.061, mean 1.058 (1.019-1.097), slower 14 of 18; transfer/shared mean 1.078 (1.032-1.125); shared'/shared mean 1.037 (1.006-1.067). All as written.
* m1 closed: design.md no longer names `pixels: "transfer"` (grep: none left); the stale line above it now says `pixels: "shared"` is the lab arm and transferred frames the default, which client/decode/decoder.js (shareFrames(m.pixels === "shared")) confirms.
* m2 closed: the deviations paragraph and the verdict say per-thread caps without `cores` are slow threads on a fast 4-core box, not a slow machine; lab/scripts/cpu_throttle.mjs line 38 says the same ("With `cores` ... a slow phone, not slow threads on a fast box").
* m3 closed: the busy share's span (from the previous load's last sample) and that per-thread caps saturate in each thread's quota, not in the host's busy share, are stated; the script's busy is samples[0], the "filled" sample, as the correction says.
* Labels: the pooled reading is marked derived and "a reading, not the registered test"; the collector mechanism stays theory, not tested.

Notes:
* n1 (fixed by this review, 18f269626): the rerun table's A/A interval read 0.976-1.071; the summary script prints 1.072 (the review's own figure). One digit, corrected in place.
* n2: docs/lines/client.md's "Last verified" header still reads 2026-12-05; the In flight entry carries the date. Left as is (the header is a long running list; the next row that verifies the line moves it).

## Result
CLIENT-CALLS-T-FIX-REVIEW: no blocker, two notes (one rounding digit corrected here). The fix closes B1 and m1-m3 as the review asked and changes nothing else; every number on the page re-derives from the two rows files. Fixtures: dbts_b1 (2560x3328, 10-bit, Q 8 G 1, window 15 of 50) and dbts_a1 (cut view, 56 frames), one dataset; two 4-core cloud containers, headless Chromium, software decode, per-thread CPU caps (not a slow machine), loopback; no Firefox, phone or WebKit. This review ran no browser: it re-derived from the committed rows.

For the owner, in plain words: the page about handing decoded frames to the page instead of sharing memory now says what its own rule found. On a slow-CPU imitation in one browser, with the big series that does not fit in the window, handing frames over makes the fill a few per cent slower (about 4-6 % over 18 rounds, measured; two identical arms also differ by about 4 %, so the effect is small against the noise), with no delay to the first picture and no cost on the small series. I recomputed every one of those numbers from the raw rows and they match, but one rounding digit. Nothing in the product changed. Whether to keep handed-over frames (they free memory) or go back to shared memory is your call, listed in the coordination page's decisions of the week; a phone run would settle it on a real slow CPU.
