state: done
started: 2026-12-11 21:13 UTC
heartbeat: 2026-12-11 21:16 UTC
by: FSiA5vER
outputs: this file and docs/queue/BBR-RATE-SAMPLE-FIX-REVIEW/ on claude/work-ledger (rederive.py and rederive-out.txt, mutants-review.txt); reviewed claude/bbr-rate-sample 72beb0d84 against 436801597; nothing pushed to it, no PR (none named), nothing merged
## Resume
2026-12-11 21:16 UTC: done. Nothing to resume.
2026-12-11 21:14 UTC: AR2's run re-derived by rederive.py (own code, own bootstrap): every reading's word, the start numbers and the verdict "stays" equal.
2026-12-11 21:13 UTC: claimed.

## Result

Second-round review of BBR-RATE-SAMPLE-FIX (`claude/bbr-rate-sample` 1673d111b to 72beb0d84). **No blocker: B1, M1, m1-m3 and n1
are closed, and nothing else changed.** BBR-RATE-SAMPLE is not set `blocked`.

1. **B1 closed.** Departure (4) (the shared snapshot dropped at the first ACK frame, `<=`) and (5) (newest packet by send time)
   are named in `bbr-cost.md` §9 under Built; the cost is scoped to "this patch (436801597)" in §9's verdict, the line doc and
   `BBR-RATE-SAMPLE.md` items 5 and the owner paragraph; the "because" is labelled **theory**, one of two candidates.
2. **The rule came before the rows**: committed 20:24:00 UTC (023e0d945), unchanged since (diffed); first row 20:30:37 UTC.
   Banners and sha256 (`banners-rate2-1211.json`): AR2 its own binary at feee47343, `strict: true`; AB and AR one binary.
3. **AR2's run re-derived** (`rederive.py`, written without reading verdict.py's rate2 code; own bootstrap, 10 000 draws,
   another seed): 60 rows, 2 void; all 36 readings' words equal (AR/AB, AR2/AB, AR2/AR), ratios equal to three places, CIs within
   0.01; AR costs on 5 start readings, AR2 on 6, AR2/AR a tie on all 6; verdict **the start cost stays**, equal. Estimates at
   250/500/1000 ms, samples in the first 250 ms, peaks and blown counts equal to `verdict-rate2-1211.txt` (**measured**, re-derived).
4. **The crate re-run** (quinn-proto 0.11.19 by `scripts/patch_crate.sh`, checksummed): 12 tests pass. The fix's mutants S1
   (`<=`, AR), S2 (the review's R3), S3 (R7) each fail exactly the test named for it. Own mutants: V1 (sends never popped)
   killed, V4 (no restart from an empty flight) killed, V2 (every send its own state) and V3 (`>=` for newest) survive and are
   equivalent (states at one instant are identical). verdict_test 13 pass, trace_test 5 pass; comment budget ok.
5. **Nothing else changed**: verdict.py, run.mjs, trace.mjs only add AR2's paths; server, client, deploy and scripts untouched.

## Findings (none blocking)

* **m1: the 250 ms estimate is bimodal, not just noisy, and the cost does not follow it.** Per visit it is 0.64-0.66x or
  0.89-1.00x the link (both runs, every arm on the patch), so the median flips with how many visits land high. AR on LOSS
  was 0.66x in BBR-RATE-SAMPLE and 1.00x here with the same cost; here AR2 0.65x and AR 1.00x on LOSS tie on time (derived,
  `rederive.py`). So the cost is not carried by the patch's under-reading at 250 ms; what is left is the release's
  *over*-reading (1.5-1.8x), which is §9's candidate. §9.1 should say "bimodal", and §9's "AR's at 0.66x" read as one mode.
* **n1:** H-B1's estimate prediction (0.8x or more at 250 ms under AR2) is not scored in §9.1: held on DEEP18 (0.90x), missed
  on LOSS (0.65x).
* **n2:** V2 and V3 survive as equivalents, named in `mutants-review.txt`.

**Fixtures and limits of this review**: the branch's 60 rows as committed (`dbts_b1-q8-g8` with `dbts_b1`, one DBT volume;
the userspace relay's LOSS and DEEP18, cells J1 and X; 5 rounds, 4-5 kept visits a reading; no AA arm; one 4-vCPU container,
headless Chromium, software decode, the `telemetry` build). Nothing re-run in a browser; the crate tests and mutants ran in
the patched crate alone. No host, phone or real link. Owner decision: none.

**For the owner, in plain words**: the fix did what the review asked. It now says plainly that the slower first picture belongs
to this particular patch, that the reason given for it is still a theory, and it named the shortcut the patch took. Then it
tested the shortcut: it built a version without it and timed it again. I recomputed every one of those timings from the raw
results with my own code and got the same answers: removing the shortcut gives many more speed readings early on, but the first
picture is just as slow (about 0.1 s, 7-13 %). So the shortcut was not the cause. One extra thing I noticed: the early speed
reading jumps between two values from visit to visit (about two thirds of the link, or the full link), and the first picture is
equally slow either way. So the delay does not come from the patch reading the link too low. It comes from the release reading
it too high, which happens to let a new connection send more at once. That is still a theory. The next test is a start that
does not wait for the reading. Nothing needs your decision.
