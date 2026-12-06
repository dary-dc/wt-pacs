state: done
started: 2026-12-06 00:16 UTC
heartbeat: 2026-12-06 00:26 UTC
by: n25E73JD
outputs: findings in this file; re-run rows docs/queue/HELD-WRITES-REVIEW/rerun-loopback-2026-12-06.jsonl and the harness change that made them (run-review.diff), on claude/work-ledger. Reviewed claude/held-writes at 6dfa74729. No merge (the brief names none).
## Resume
Done 2026-12-06 00:26 UTC. Nothing left to resume. No blocker, so no fix row; M1 and m1-m3 are for whichever row builds the product change (dropping `quiet`), which the coordinator has yet to queue.

## Result

**No blocker.** The verdict stands: holding the writes until quiet no longer pays on today's worker view, by the pre-registered rule, within the run's scope.

What was checked, blind (the brief's four points and the labels):

1. **Protocol date.** Claimed 22:26:44 (d9e38a4ea), protocol fdab5caf9 at 22:29:24, amendment a09c01469 at 22:48:03, first counted row 22:48:27 (`t` of cloud-2026-12-05.jsonl row 1). Pre-registered before any counted row: **holds**.
2. **Interleave.** `lab/order.mjs` gives each round one of the six orders of held/done/AA, the same order across the round's four blocks; rounds 0-5 and 6-11 each use all six once, so every arm sits in every position four times per block. **Holds.**
3. **A/A against the effect.** `summary.mjs`'s medians recomputed independently from the 144 rows: every number of §2's cell-F table matches. Per-round counts: loopback exact fill, done slower than held in 11 of 12 rounds (A/A 5 of 12); two-sided sign test (1+12)×2/4096 = 0.0063, as §2 says ("p ≈ 0.006"). Every A/A under 0.15, so 12 rounds was the protocol's size. **Holds.**
4. **Closed-tab method.** `page.close({ runBeforeUnload: false })` ends the tab and its workers; it does not freeze them; the reopen is a new tab in the same profile. **Sound**, but the count is not (M1).
5. **Labels.** Theory, derived and measured are labelled throughout §1-§2; the scope names one host, CPU-bound on loopback, and nothing for a phone. **Holds.**

**Re-run** (*measured*, 2026-12-06 00:23-00:25 UTC): loopback only, both series, F and C25-C75, 3 rounds (FIRST=100), the branch's harness plus one change (each numbered file's length read on reopen, run-review.diff). The fixtures were rebuilt here from the pins (`dbts_b1-q8-g8` 23 208 296 B, as the run's). Another 4-vCPU cloud host (Xeon 2.10 GHz), headless Chromium, SwiftShader, the browser on cores 0-2; 54 rows, no errors. Cell F: medians for exact fill held 550, done 564, A/A 622 ms; for view fill held 1737, done 1697, A/A 1582 ms. Three rounds cannot size an effect (the A/A is 0.89-1.13), but the medians agree with §2: no difference beyond the A/A. waitingPeak: done 6.5-12.9 MB exact, 0.5-0.9 MB view; held 32.1 and 7.4 MB.

**M1, major: the closed-tab cells count a frame whose write the close cut off.** `cache.js` `store` runs `getFileHandle(String(i), { create: true })` before `createWritable`, so a zero-length numbered file exists while its write is in flight. `keptOnDisk` counts every numbered file. The product's reopen lists that file too, then `read` fails its digest and drops it, so the frame is not kept. In the re-run, 11 of 36 closes counted one more file than had any length: done 15 counted, 14 whole; held 5 counted, 4 whole; held 1 counted, 0 whole. So §2's "every frame heard" for `done` should read "every frame heard, less the one being written when the tab closed, in some closes" (which is H4's own prediction), and loopback exact's held "1-4 kept" is 0-4 whole. The verdict does not change: held keeps none on `LTE` and done keeps all but at most one. Fix in place: count files longer than the 8-byte digest, or read each through its digest as the product does, and correct the C table.

**M2, major, for the row that builds the change.** The one cell that shifted consistently is the CPU-bound one (loopback exact, +6.5 %, 11 of 12 rounds), where writes queue behind decodes. A phone decodes more slowly, so it is closer to that regime than `LTE` on this host. Under the pre-registered rule it is not a slowdown, and the adoption follows the rule. But the product change (dropping `quiet`) should not merge until §3's phone command has run, and that row's review should treat a phone shift beyond the rule as a blocker.

**m1.** §1's amendment reads "Amended 2026-12-05 22:50 UTC", but its commit a09c01469 is at 22:48:03. The order still holds. The status file's `started: 22:48` is the pilot's start; the claim is at 22:26.

**m2.** The arm check's thresholds were loosened after a smoke run saw data (exact loopback queued 8.6 MB). No counted row failed either threshold, so nothing counted changed. In the re-run, done peaked at 12.9 MB, still under half of the 32.2 MB fill.

**m3.** §3's phone command does not work from a fresh clone. It lacks `lab/av1/fetch_data.sh dbts_b1`, `server/scripts/gen_dev_cert.sh` and meson (which `ingest/tools.sh` needs). It also passes the same glob twice to `summary.mjs`, which mixes up its two arguments once there are files from two dates.

Not tested here: a whole-browser kill (the OS ending Chrome under memory pressure, common on a phone), Firefox, the `LTE` cells (not re-run), a reader who keeps the downloader busy past the fill.

**For the owner, in plain words.** The run behind "write each kept slice to disk as soon as it is decoded, instead of waiting for the download to go quiet" was done fairly. The protocol was written before any counted timing. The three variants took turns in every order. The noise, measured by running today's variant twice, was smaller than the bar. I recomputed every number from the raw rows and they match. I also re-ran part of it on another machine and got the same picture.

One count was slightly generous. When a tab closes in the middle of writing a slice, the file for that slice already exists but is empty. The test counted it as kept, while the viewer would reject it on reopen. So "keeps every slice it had" should read "every slice but possibly the one being written". That is still far better than today's none, and it does not change the conclusion.

The one place the new way was a little slower (about 6 %, consistently) is the one where the processor was the bottleneck. A phone is like that more often than this test machine. So the phone run already written for this question should happen before the change goes into the product.
