state: done
started: 2026-12-06 18:07 UTC
heartbeat: 2026-12-06 18:09 UTC
by: J8w7DgdW
outputs: findings in this file; claude/hardware-table read at e1c20db1e (5c805cabf..e1c20db1e, DBT-HW-VIEW-FIX by bVinA6Ae: 471fd62d2, e1c20db1e); on it only the codecs line updated (d14355c06); no blocker, so DBT-HW-VERDICT's need is met; nothing merged
## Resume
Done 2026-12-06 18:09 UTC. Nothing to resume. DBT-HW-VERDICT is next (its need, this review with no blocker open, is met).
## Findings
Read: `git diff 5c805cabf e1c20db1e` on claude/hardware-table: three files, docs/decode/hardware.md (§20's one paragraph, §20.1,
§20.3, §20.4, §20.5), docs/lines/codecs.md, lab/av1/bytes/view-420/README.md. Nothing else changed.
**B1 closed.** Every ratio is now on frames a second. Re-derived here (*derived*): 3/D = 3/0.178 = 16.85 and 3/0.122 = 24.59;
7 776 000 / 33 280 = 233.65; 273 715 200 / 8 519 680 = 32.13; 233.65 / 16.85 = 13.86 (x14); 32.13 / 24.59 = 1.31 (x1.3);
32.13 / 16.85 = 1.91 (level 5.0's floor x1.3-1.9); the old range, one decoder's 5.62-8.20 frames a second, gives 3.9-41.6
("x4 to x40"); the inverses 4.28 and 31.1 ms. Sources checked at their branch: view-feel.md §5.4 on claude/view-feel reads
"Three decoders paint 3/D frames a second" (the fix cites §5.4 for it, right) and §5.1's "122–178 ms (the opens' means), on 3
decoders". §20.3's new claim that the 256 x 256 times are a time a frame, not a rate, is right: claude/phone-run-2
lab/devices/hwdecode-worker.js `decode()` sends one chunk, flushes, and awaits its output before the next (REPEATS of them).
The latency bullet's floor (a lone frame cannot beat the inverse of the codec's whole rate) is labelled T and holds for a
work-conserving decoder. Both corrections are marked *Corrected 2026-12-06* in place, the old text quoted (CLAUDE.md §Docs).
**M1 answered**: the README drops BUILD; ingest/tools.sh line 8 defaults to `$ROOT/ingest/.build` with ROOT from `pwd`, the
absolute path the review built with. Not rebuilt here.
**N1 addressed** in §20.1 and §20.4 (the form in its own words); the older sections' "row GREY420" stay, as the review scoped.
**N2 addressed**: "median PSNR within 0.004 dB".
**N3 (new, not a blocker; owed before the phone cell runs)**: §20.5's latency prediction reads "under software's 122–178 ms",
which §20.3 itself says was timed with three decoders busy, not alone; the cell already times the `prefer-software` arm at
depth 1 (A B B A), so the prediction and its refutation should be against that arm's depth-1 latency in the same run. As
written, a hardware frame at 100 ms against a lone software frame at 40 ms would pass. Recorded on the codecs line.
check_links (0 unresolved), comment_budget and check_personal_paths green on e1c20db1e; the full gate not run (docs only).
## Result
DBT-HW-VIEW-FIX-REVIEW: no blocker. B1 closed: the hardware gain is set on frames a second, x1.3-x14 (*derived*, re-derived
here), latency named apart as not known; M1, N1, N2 addressed. One new note (N3), not blocking: the phone cell's latency
prediction should compare against the same run's software arm at depth 1. Fixtures and limits: unchanged, dbts_b1 only, Q 8;
the software rates are one Android phone's (Chrome 158, 12 rounds); hardware rates are declarations, nothing decoded in
hardware at this size; this review read and re-derived, it ran nothing on a device.

For the owner, in plain words: the fix is right. The page now compares the phone chip and our software on the same footing,
pictures per second: our three software decoders together do about 17 to 25, the chip promises 32 to 234, so the chip could be
1.3 to 14 times faster, and only slightly faster on the weakest chip that takes this picture size. I redid every division and
checked each number at its source. How long one picture alone takes on the chip is still unknown, and the page says so. One
small thing for later: when the phone test runs, the chip's time for one picture should be compared with the software's time
for one picture measured in the same test, not with the busier software figure from an earlier day. No product decision changes.
