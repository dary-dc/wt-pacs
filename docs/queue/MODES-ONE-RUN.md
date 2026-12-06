state: done
started: 2026-12-06 02:46 UTC
heartbeat: 2026-12-06 07:29 UTC
by: 1insMNc3
outputs: claude/modes-one 0cc0ff82f (lab/modes/run.mjs, summary.mjs, headfirst.patch, rows-1206.jsonl, rows-1206-h.jsonl, summary-1206*.txt; docs/client/evidence/one-mode.md; modes.md and lines/client.md pointers); MODES-ONE-RUN-REVIEW appended; no PR (PR 497 carries the branch)
## Resume

Claimed 2026-12-06 02:46 UTC. Next: read docs/design/modes.md §6 at f9d5f9be6 (and MODES-ONE-FIX-REVIEW's n1-n4), set up the rig (server, lab/order.mjs,
jump.mjs, link_impair.py), port H by hand, run cells in the pre-registered order, pushing rows per cell to claude/modes-one.

2026-12-06 02:59 UTC: harness lab/modes/run.mjs pushed on claude/modes-one (bd91858b8). Rig: P tree = worktree of claude/release-2026-12-07
972b5fe3b; meson pip-installed for ingest/tools.sh; server/scripts/gen_dev_cert.sh run; fixtures building with
scripts/demo-series.sh /home/user/demo-series dbts_b1 usb_cine_long uscine_crc1. If resumed: redo that setup, then run cells in
§6.6's short-time order (C, RT g1, B, X, RT g8), rows to lab/modes/rows-1206.jsonl on claude/modes-one, pushed per cell.

2026-12-06 03:06 UTC: fixtures built (15 min), smoke run of RT, B, X, C on CLEAN passed (one visit each). The full run started 03:05 UTC with
/tmp driver: blocks in §6.6's order (C on both clips, RT g1, B, X, RT g8), LTE+LOSS 15 runs, CLEAN 9, each block committed
and pushed as lab/modes/rows-1206.jsonl. C arms P,AA,F (V added on CLEAN as the check); DBT arms P,AA,F,V. If resumed: the
blocks already in the rows file are done (git log of claude/modes-one names each); rerun the rest with lab/modes/run.mjs
(its header's command), then node lab/modes/summary.mjs lab/modes/rows-1206.jsonl. Estimated 3-4 h.

03:48 UTC: block 1 (uscine_crc1 C, LTE+LOSS) done, 90 rows pushed; ~22 s a visit, so the whole run ends near 08:30 UTC.

04:23 UTC: blocks 1-3 done (uscine_crc1 C all forms, usb_cine_long C LTE+LOSS), 216 rows pushed; block 4 running.

05:04 UTC: C done on both clips; RT g1 LTE+LOSS done (F better on LOSS R and T: §6.5.1's H re-check owed after the main blocks, H tree = 972b5fe3b + lab/modes/headfirst.patch). 373 rows.

06:22 UTC: main run done 06:19 (876 rows, every block of §6.6 run, pushed). Phase 2 running: §6.5's re-runs of
unresolved cells into the same rows file (FIRST continues the rounds), and §6.5.1's H-against-F re-checks (9 runs) into
lab/modes/rows-1206-h.jsonl, on every cell and form where F came out better (g1 RT LOSS and CLEAN, g1 B LOSS and CLEAN, g8 RT LTE and
CLEAN, usb_cine_long C CLEAN). If resumed: compare git log of claude/modes-one with that list, run what is missing, then summarise.

2026-12-06 07:29 UTC: done. Nothing left to resume; MODES-ONE-RUN-REVIEW is due.

## Result

* **On demand (`?fill=0`): removal not proposed.** By §6.5.1 the claim is wrong in two cases on this host:
  * `dbts_b1-q8-g1` on LOSS: on demand beats the default on read-through (-1.4 s), turn (-0.7 s) and bursts (-2.3 s).
  * Two decode-bound CLEAN cells: `g1` bursts (-0.39 s) and `g8` read-through (-0.32 s).
  * The head-first re-check (H) is worse than on demand on all four.
  * On demand loses a turn on LTE (x2.6-2.95) and cine on LTE and LOSS (30-35 of 250 frames skipped on the long clip;
    the default skips 0-1).
  * X ties on every form, so X adds nothing and no pause row is owed.
* **R3 (`?window=v0`): stays off.** V is worse on `g1` read-through (+0.39 s LTE), turn (CLEAN) and bursts (+1.05 s LTE,
  +0.43 s CLEAN). It ties on `g8` and both clips.
* **Theory, not measured**: on LOSS the default's queued fill and asks are ahead of the reader on a 3-5 Mbit/s link. That
  is the wire's ask bound (O4, ASK-BOUND), not a mode. On CLEAN, neighbour decodes compete for three software cores.
* **Found beside the question**: 3 of 30 default visits on `g8` LOSS RT failed with "frame 18 of its group did not
  decode". F and V had none. No row owns it yet.
* **Fixtures and limits**: `dbts_b1` (`g1`, `g8`, exact), `usb_cine_long-q8-g8` (lossy-sourced), `uscine_crc1-q8-g8`
  (liver). One 4-vCPU cloud host with SwiftShader and software decode; CLEAN is decode-bound, so CLEAN gives this host's
  order only. A userspace relay, LTE without its blackout. 1 194 visits (10 void, 3 failed), interleaved, with an A/A
  arm. H has 9 runs a side. No phone, no real link, no far jump.
* No owner decision is asked: nothing was adopted or removed.

**For the owner, in plain words.** We tested whether the viewer can drop its "on demand" setting, which fetches only the
slice you are looking at, and keep just the scroll window. On the simulated phone link, on demand is clearly worse when you
scroll back and forth or play a clip: it waits a round trip for every slice and skips about one frame in eight in cine. On
the lossy link, though, when you read straight through a volume of separately coded slices, on demand gets you to the slice
you stop on 0.7 to 2.3 seconds sooner. The likely reason is that the default has already queued the slices around you on a
slow link, and your slice waits behind them. The fix we already had in mind for decode order did not help, so this looks
like a wire question: how many asks may be outstanding. It is not a reason to keep two modes forever, but until that is
fixed, removing on demand would make the lossy-link case worse, so nothing is removed. Downloading the rest of the series
ahead (R3) made reading slower at single-frame groups, so it stays off. One bug turned up along the way: under heavy loss
the default viewer failed a frame in 3 of 30 visits.
