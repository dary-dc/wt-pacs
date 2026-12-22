# SHORT-TRANSFER-GAP-REVIEW: findings (2026-12-22, blind; this session wrote none of the work)

Reviewed: `claude/short-transfer-gap` at `3f531a58c`, draft PR 610 into `claude/release-v0`, against the row's brief
(`docs/queue-measure-2026-12-22.md` §SHORT-TRANSFER-GAP) and §Reviews.

## Checked and holding

* **Pre-registered.** The page at `6d2538a4a` (commit 00:36:12) precedes stage 1's first row (00:38:33); stage 3's addendum
  `64db478f5` (00:46:49) precedes stage 3's first row (00:47:01). The protocol text is unchanged after it: the only line
  removed from the page after `6d2538a4a` is "*Not yet run.*". Stage 3 is labelled as added after reading.
* **Rows are what the page says.** 51 / 68 / 68 / 68 rows = 17 rounds × 3, 4, 4, 4 arms; round 0 dropped; no void row.
* **Numbers recompute.** `read.py` over the committed rows gives every figure of the Results table to the printed digit
  (stage 1 S÷W−1 −17.9 % [−18.0, −17.7], A/A +0.2 % [−0.2, +0.4]; stage 2 WP÷W−1 −4.8 % [−4.9, −4.6], S÷WP−1 −13.6 %,
  WB÷W−1 −41.1 % [−50.9, −33.7]; stage 3 WI −9.9 % [−10.1, −9.6], WIP −18.7 %, S÷WIP−1 +1.1 % [+1.0, +1.1]; the unpatched
  stage 2 WP÷W−1 −0.0 % [−0.3, +0.5]); frame 0 medians S 245, W 511-512.
* **The controller traces** (`rows/traced/cc-W.jsonl`, `cc-WP.jsonl`) start at window 12 000 B and hold no loss.
* **Mutant redone** (build.sh's check). Inside a work tree, `patch_crate.sh quinn-proto` with the first, git-style patch
  (`dee89ed29`) exits 0 and leaves `pacing.rs` unpatched, so build.sh's final `grep` fails (exit 1); with the current patch it
  passes; with the patch file removed `patch_crate.sh` fails (128). The check catches the instrument bug it was written for.
* **Scope.** Only `lab/short-transfer-gap/` and three docs files change; `check_links.py` 3 unresolved (pre-existing,
  none in this diff), comment budget, personal paths and lab-absent checks pass here. No CI check run is recorded on
  `3f531a58c` (gate stops at prerequisites in the worker's container, its log on the ledger).

## B1 (blocker): the "first flight" cost is the S arm's page-warmed connection, not a setting of our server

*Source, nginx 1.29.8, `src/event/quic/ngx_event_quic.c` lines 315-317, verbatim:*

```
    qc->congestion.window = ngx_min(10 * NGX_QUIC_MIN_INITIAL_SIZE,
                                    ngx_max(2 * NGX_QUIC_MIN_INITIAL_SIZE,
                                            14720));
```

with `#define NGX_QUIC_MIN_INITIAL_SIZE            1200` (`ngx_event_quic.h:41`): nginx starts at 12 000 B, the same as W
(*source read*). Slow start grows it by each acknowledged packet (`ngx_event_quic_ack.c:396-397`, `cg->window += f->plen`).

*Measured, the page's own net log* (`rows/traced/bursts.txt`): each S session carries the page first (bursts `0:3 138:11
243:4`), then the MP4's first flight of **16 kB of stream data**, more than a 12 000 B window can hold; W's session, dialled
only, starts at 10 kB. `run.mjs` makes S's GET on the connection that just served the page, as the protocol states. So the
16 kB is the page's warming (*derived* from the two above; nginx's own debug log would measure it), which the page lists
as
"Not shown ... no cold S arm" and then contradicts in the verdict ("two costs of our server ... a first flight of 10 kB
against nginx's 16 kB"), the plain words ("starts by sending 10 kB where nginx sends 16 kB ... These are settings"),
`docs/transport/design.md`'s new line and `docs/lines/transport.md`.

It also cuts against the real path the row was opened for: `claude/h3-host-build:docs/transport/evidence/h3-fetch.md`,
corrected 2026-12-10 (H3-HOST-RUN-REVIEW B1), reads C1f's tied frame 0 as ruling out "a page-warmed starting window as
the cause there". On this rig frame 0 does not tie (S 245 ms, one flight; W 511 ms), so the rig reproduced the gap's
**size** through a mechanism the real path's reading excludes. The page's sentence that the real path's frame-0 tie "is
consistent with it" does not hold once S's 16 kB is the warm-up.

What stands: pacing is W's own measured cost on this rig (WP÷W−1 −4.8 %, 38 ms); WI's −9.9 % is real as "W given a
larger first window", not as "W given nginx's setting". What W loses against a cold nginx is not measured.

*Fix:* a cold S arm (the MP4 as the first request of a fresh connection, its page from another origin) interleaved with
W, S, WP and WIP under a dated pre-registered section; then the verdict, the plain words, the design line and the
transport line restated on its result, corrected in place.

## Minor

* **m1** Frame 0: the protocol predicted "WP and WB should not change it"; WB's frame 0 is 168 ms (ahead of S's 245),
  WP's 491 (−21 ms). The Results say "unchanged by WP" and omit WB: state both, and the prediction refuted for WB.
* **m2** "The gap appears ... at the real path's size" should say the size, not the shape, reproduced (frame 0 differs; B1).

Not ready to merge: SHORT-TRANSFER-GAP-FIX and its review appended to the queue file.
