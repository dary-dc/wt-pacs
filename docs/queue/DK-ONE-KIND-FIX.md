state: done
started: 2026-12-11 16:53 UTC
heartbeat: 2026-12-11 16:54 UTC
by: cuea4Jq7
outputs: claude/dk-simplify 2b4e40335 (docs/design/dk-simplify.md §7 corrected in place, a dated line each, old text kept), ea8de620b (docs/lines/client.md's entry); no PR (the brief asks none); nothing built, run or timed
## Resume
2026-12-11 16:54 UTC: done. Nothing left. scripts/gate.sh not run (docs only); scripts/check_links.py (0 unresolved) and scripts/check_personal_paths.sh (clean) run instead. Next: DK-ONE-KIND-FIX-REVIEW.
2026-12-11 16:53 UTC: claimed. Skipped in table order (queue-2026-12-09): H2-ARM-RUN-REVIEW, TCP-IDLE-CHECK-REVIEW, PHONE-ROUND-SITTING-RANKED-REVIEW (needs not done), BBR-RATE-CAP-BUILD-REVIEW (its row blocked, not done), H2-ARM-EXT and the BBR reviews (needs not done).

## Result

Every finding of `docs/queue/DK-ONE-KIND-REVIEW.md` §Result applied to `docs/design/dk-simplify.md` §7 on `claude/dk-simplify`
(`2b4e40335`, from `d2ab3f1de`), each as a dated "*corrected 2026-12-11 after DK-ONE-KIND-REVIEW …*" note beside the text it
corrects, the old text kept; nothing else changed. Labels as the page's: (D) derived, (T) theory, (M) measured, quoted.

* **B1** (§7.5, §7.9): `WIRE.md` §Proposed's clause "the window alone gave the same asks, so the gain is the window's" quoted
  with the rerun's sentence (+31 ms); §7.5 and §7.9 now say the nearest measurement credits the jump gain to the window (ranked
  streams, already in the release) and charges the queue a fill cost (+45, +14, +31 ms): one kind's case is the code and the
  bug class, the jump a tie to check, the fill a cell.
* **B2** (§7.4, §7.8, §7.9): re-summed from §7.3 and §7.4's parts (D): −157 +37, net about −120 across client and server;
  client alone −129 +31, net about −98; 6b's ~95/~15 stated as the downloader alone against one kind's −78 +16.
* **m1** (§7.4, §7.7): `armWaiter`'s timer and its second-ask refusal named as lost, with `survival: false` the case; a §7.7
  check added. **m2** (§7.4): the goodput sample's low bias under resumed runs. **m3** (§7.4): branches, ~19 out, ~3 in (D, ±3).
  **m4** (§7.3): `--fill-resumes-after-asks` is candidate 1, already in the tree, so the measurement's server arm needs no
  build. **n1** (§7.3): the reader's restarted read-ahead a cell. **n2** (§7.1): rank and order packed in one `i32`, bound stated as owed.

Fixtures and limits: the page at `d2ab3f1de`, its fixture tree `claude/release-v0` `7c5d22c4a`; the review's line citations and
counts taken as the review states them, B1's quote re-read verbatim in `docs/WIRE.md` (lines 228-233); nothing built, run, timed
or measured; no relay, browser, server, phone or lab host.

**For the owner, in plain words**: the page now says what its own numbers and its source say. Making every request a batch
with a priority deletes about 120 lines across browser and server, more than the earlier "60 to 80", and more than the
every-frame-a-request idea. And the October test does not promise faster jumps: there, the speed-up came from a send limit
the release already has (ranked streams), while keeping the old batch running cost it 14 to 45 ms. So expect jumps about
the same, fewer lines and one class of bug gone, with the batch's time to check. The server half can be measured with a lab
switch that already exists. The wire change stays your decision, after that one measurement.
