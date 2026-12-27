state: done
started: 2026-12-27 05:49 UTC
heartbeat: 2026-12-27 05:51 UTC
by: VkLdUMWS
outputs: claude/cubic-queue-cap, 77ced7c30, PR 1045

## Resume

2026-12-27 05:51 UTC: §7 corrected at 77ced7c30 on claude/cubic-queue-cap (pushed); scripts in docs/queue/CUBIC-QUEUE-CAP-REWORK-FIX/; next: done
2026-12-27 05:49 UTC: claimed. Next: the brief.

## Result

§7 of `docs/transport/cubic-on-a-deep-queue.md` corrected in place on `claude/cubic-queue-cap` at `77ced7c30` (PR 1045), doc only, no rerun; the verdict **none** kept.
(1) B1: the misses binned at the receiver's 10 packets as well (K1 22 of 26 under 10, 8 of 17 at 10–16; R1D 26 of 44 under 10, none of 14 at 8–10, 14 of 24 at 10–32; R2I 34 of 36 at 16–32; WIFI-HELD 11 of 14 at 10–16, 22 of 121 at 16–32). The acknowledgement-delay account is now limited to the reads under 10 packets; the rest are named not explained, with an application-limited round given as an untested reading. The let-go sentence is counted by excess and then by drain size (R1D 7 of 14, K1 4 of 14, R2I and WIFI-HELD all on drains of 10 packets or more). The denser-read leg is restated on the rows: misses at 16–32 and over 32, with no size above which a read passes. The plain words and `design.md`'s line now give the cause as theory, not isolated.
(2) m1: the model's B is stated. m2: the quiche descriptions are quoted whole (verbatim, `211fce416` fetched again), and the server-side ack change is closed by `CLIENTS.md`'s measured Chromium 141 line. m3: NB500 is given as median and range over 24 seeds (A 35.0, built 40.6, `cubic-restart` 47.8), unpaired. The model's −10 points corrected to −9 (six seeds; −7 over 24).
Fixtures: the trial's raw rows `lab/cubic-queue-cap/rows-{viewer,long}-2026-12-27.jsonl` (relay, ≤ 30 Mbit/s, one Chromium build, no phone) and the round model (it ranks, it does not size). Every number was recomputed by this session's own `bins10.py` and `seeds24.py` (`docs/queue/CUBIC-QUEUE-CAP-REWORK-FIX/`); all match the review's.
Checked: comment budget ok; the transport line doc is 12 287 bytes. The rest of the gate was not run (doc only).
For the owner, in plain words: the page no longer says the check's false alarms came from the browser's habit of acknowledging late. That habit fits only the smallest rounds. Many alarms came on larger rounds, and their cause is not known. The decision to drop the fix stands, because beside another download the check itself loses the share.
