state: done
started: 2026-12-10 20:38 UTC
heartbeat: 2026-12-10 22:04 UTC
by: qHTyFV4j
outputs: claude/ranked-deep-cause e01d4b480 (docs/adr/stream-shape.md §The levers after a jump, on the five relay forms, and two dated corrections in §Why ranked streams cost; docs/lines/release.md; lab/ranked-deep-cause: run.mjs (arms PB, AWB, cell K, the page left before the browser closes), levers.py, rows-levers-1210.jsonl (525 visits), levers-1210.txt); no PR (none named), not merged; product code untouched; gate not run (lab and docs: check_links 0 unresolved, comment budget ok, session_test green)
## Resume
2026-12-10 22:04 UTC: done. Nothing to resume.
2026-12-10 22:02 UTC: 525 rows pushed (claude/ranked-deep-cause d9f49d082); the run continues.
2026-12-10 21:52 UTC: 474 rows pushed (claude/ranked-deep-cause 9d91468a8); the run continues.
2026-12-10 21:42 UTC: 395 rows pushed (claude/ranked-deep-cause cf89ad82e); the run continues.
2026-12-10 21:32 UTC: 320 rows pushed (claude/ranked-deep-cause 90f6c613b); the run continues.
2026-12-10 21:22 UTC: 247 rows pushed (claude/ranked-deep-cause 47da0c9b6); the run continues.
2026-12-10 21:12 UTC: 159 rows pushed (claude/ranked-deep-cause 0b47fc4b4); the run continues.
2026-12-10 21:02 UTC: 71 rows pushed (claude/ranked-deep-cause 777620cbc); the run continues.
2026-12-10 20:52 UTC: built (fixtures 2 min; P, A, AW servers); smoke of PB, AWB, A on CLEAN K and J1 (not counted, rows in /home/user/smoke only) found each visit waiting ~27 s for the server's idle timeout after the browser closed: the rig now leaves the page first (a visit ~5 s), every arm alike; the counters no longer include the idle tail's probes. Counted run started: `bash /home/user/run.sh` = `PARENT_BIN=/home/user/tgt-p/release/series-server AF_BIN=/home/user/tgt-a/release/series-server AFLAB_BIN=/home/user/tgt-aw/release/series-server TREE=/home/user/raf DIR=/home/user/demo-series NODE_PATH=$(npm root -g) FORMS=CLEAN,LTE,LOSS,DEEP103,DEEP18 CELLS=J1,J3,K ARMS=P,AA,PB,A,AB,AW,AWB RUNS=5 OUT=lab/ranked-deep-cause/rows-levers-1210.jsonl taskset -c 0-2 node lab/ranked-deep-cause/run.mjs` in /home/user/raf, rows pushed as they land; a resume rebuilds as the 20:41 entry and continues with FIRST= the next round. Then `python3 lab/ranked-deep-cause/levers.py lab/ranked-deep-cause/rows-levers-1210.jsonl`, the verdict by the rule, the ADR section.
2026-12-10 20:41 UTC: theory and rule written below, before any row. Building: fixtures dbts_b1, dbts_b1-q8-g8 into /home/user/demo-series; servers P = d5def12b7 + log.patch, A = 83d56fb8c + log.patch, AW = A with --features lab-levers (each its own CARGO_TARGET_DIR), on worktree /home/user/raf = claude/ranked-deep-cause. Next: run.mjs extended (arms PB, AWB; cell K under ?window=v0; all five forms), a smoke, then the counted rows.
Claimed. Next: read RANKED-DEEP-CAUSE's verdict and review on claude/ranked-deep-cause, write the theory and rule before any row.

## Theory (written 2026-12-10 20:41 UTC, before any row)

**What is already measured** (RANKED-DEEP-CAUSE, its review and fix, `claude/ranked-deep-cause` `eba62b178`,
`lab/ranked-deep-cause/summary-1210.txt`, DEEP18 only, one DBT volume): with one stream per frame (A) the server begins 16
opening-fill frames before the jump, the release's one stream (P) 14; under Cubic every byte begun crosses (delivered /
written 1.019); under `bbr` (AB) 69 % (J1) and 80 % (J3) of it does. W (`--send-window-follows-cwnd`) begins 9. Fill after
the jump x P: A 0.998 and 1.032 (noise), AB 0.619 and 0.704, AW 0.776 and 0.838. P under `bbr` was never run, so how much
of AB's gain is the controller's alone is unread.

**Two queues** (*theory*, the mechanism this row is about). (1) **The server's own send buffer**: quinn takes what the
session writes until the send window is full, then holds it until the congestion window lets it out. The writer
begins frames as fast as that buffer accepts them, so what lies there at a jump is what a jump wastes, unless something
takes it back. (2) **The router's queue** (the relay's FIFO here): a loss-based controller (Cubic, the release's default
`CubicRestart`) grows its window until that queue overflows, so on a deep FIFO the bytes already sent sit there for up to
the queue's length (800 ms at DEEP18, ~760 ms at LTE: 3 300 packets of ~1 440 B at 50 Mbit/s, 360 ms at DEEP103, ~115 ms
at LOSS, ~40 ms at CLEAN; *derived* from `run.mjs` FORMS). A controller that paces to the measured bottleneck rate (BBR)
keeps that queue near empty, so the jump's frames wait behind less, and fewer of the stale bytes have left quinn when
the jump's frames (ranked above them) arrive. W shrinks queue (1); `bbr` shrinks queue (2); ranks (A) decide the order
inside queue (1), not its size.

**Predictions, per lever, each read from its own pair of arms:**

| lever | pair | where it should help | where it should tie or cost | why (*theory*) |
| --- | --- | --- | --- | --- |
| ranks | A / P | jump time on every form (asks overtake the fill) | fill after a jump: tie (DEEP18's 98 % of extra bytes is 2 frames, ~0.4 s at 18 Mbit/s, inside the noise) | measured on DEEP18; the other forms read here first |
| `bbr` on the release | PB / P | fill and jump on the deep FIFOs (DEEP18, LTE, DEEP103); LOSS (bursty loss is not its signal) | CLEAN (no queue to drain) | queue (2); predicts PB/P near AB/A, so ranks/`bbr` (AB / PB) near 1 |
| `bbr` on ranks | AB / A | as PB / P | as PB / P | queue (2) |
| W | AW / A | DEEP18 and LTE (fewer frames begun, fewer lost to the FIFO) | CLEAN, DEEP103: tie; LOSS: a small cost possible (each loss halves cwnd and so the writer's allowance; margin 2 frames) | queue (1) |
| W under `bbr` | AWB / AB | few bytes: AB's stale bytes already mostly stay unsent | a tie in time; fewer bytes begun | queue (1) once (2) is short |
| a stream reset | not built | theory gives it a chance (under Cubic the stale frames rank lowest of the fill, so at the ask most are still unsent in quinn: a reset would drop them; P cannot do it, its one stream carries the wanted frames too) | | the server learns the new want only as `StreamFrames` ranges and `RequestFrame`s (`common/fod/src/lib.rs`), so "frames that left the want" needs a server rule of its own: a design change, proposed as a row, not built here (`CLAUDE.md`: propose before structural) |

**Cells.** J1 (to the last frame) and J3 (to frame 20), 300 ms after frame 0 is shown, as RANKED-DEEP-CAUSE; **K**, the
window's own case: `?window=v0` (dbts_b1's 50 frames past its memory window, so the keep part runs), the jump to the last
frame issued at the progress event that carries `fillMs` (the decoded part held, the keep part running, the last group
the farthest from frame 0 and so not yet held). Forms: CLEAN, LTE, LOSS, DEEP103, DEEP18 (`run.mjs`, unchanged).

**Arms**: P (the release, `d5def12b7`), AA (P again: the noise floor), PB (P `--congestion bbr`), A (`83d56fb8c`), AB
(A `--congestion bbr`, kept so `bbr` on ranks is read from its own pair), AW (A `--send-window-follows-cwnd`, a
`lab-levers` build), AWB (AW `--congestion bbr`); each with `log.patch` and nothing else changed.

**The rule, before any row.** Williams order (`lab/order.mjs`) per form and cell, 5 rounds. Per form and cell, for each
pair above: the ratio of medians (fill after the jump `fillMs`, and the jump `jumpMs`) with a bootstrap 95 % interval, as
`summary.py`; timings from kept visits only (the relay's guard), bytes from all, as RANKED-DEEP-CAUSE decided; the noise
floor the larger of 30 ms, 5 % and |AA / P - 1| for that form and cell. A lever **helps** where its ratio is below
1 - floor and the interval's top under 1; **costs** where above 1 + floor and the bottom over 1; else a **tie**. Fewer
than 4 kept visits for an arm: its verdict there is **provisional**. **The rule that follows the link** (the owner's
ask: no fixed cap): the recommended arm is the one that **costs nowhere** against P (no form, no cell, fill or jump),
and among those the one that helps in the most form-cell readings; a tie broken by fewer bytes on the wire. Bytes per
arm reported beside it: frames begun ahead, tx, lost, relay overflow.

**Never claimed here**: a real link, a phone, a radio, hardware decode, the lab host; one DBT volume; the container's
userspace relay and its CPU.

## Result

1. **The rule that follows the link (*measured*, by the rule written before the rows)**: AB, ranked streams under `bbr`,
   costs against P in none of 30 readings (5 forms x J1, J3, K x fill, jump) and helps in 18 (4 provisional): DEEP18 fill
   x0.64, x0.71, x0.65, jump x0.22-0.38; LOSS fill x0.16-0.24; LTE x0.26-0.63. AW costs nowhere, helps 14; AWB helps 18,
   costs once; A costs twice (DEEP18 fill x1.074, x1.081, §Asks first's cost now firm); PB costs once.
2. **Prediction refuted**: `bbr` on the release alone (PB/P) barely moves DEEP18's fill (x0.978, x0.989) while on ranks
   (AB/A) it gives x0.59-0.67: ranks skip the server's send buffer, `bbr` shortens the router's queue; they pay together.
3. **W (send window at cwnd) is not the rule**: helps A only behind the 800 ms FIFO; costs under bursty loss (LOSS K fill
   x1.27, jump x2.06) and on top of `bbr` in all three DEEP18 cells (predicted a tie: refuted, cause unread).
4. **Trade-offs of AB**: on the shallow lossy queue `bbr` overflows it (LOSS J3 AB 25.9 MB sent, 11.1 lost; P 14.4, 0.16);
   quinn marks its BBR "Experimental! Use at your own risk."; ranked arms alone failed 7 of 120 visits on LTE and LOSS
   ("frame N of its group did not decode"; P, AA, PB 0 of 90), cause unread.
5. CLEAN and DEEP103 tie everywhere: the container's client (software decode, ~30 Mbit/s fill) bounds them, not the link.
6. A stream reset of frames that left the want: theory gives it a chance, not built (the server knows the want only as
   ranges; a design of its own). Under Cubic on LTE/LOSS A and AW send less than P: DEEP18's "every byte crossed" is its own.
7. Fixtures and limits: `dbts_b1-q8-g8` with `dbts_b1` (one DBT volume, 50 frames, groups of 8); the userspace relay's
   five forms; one 4-vCPU container, headless Chromium, software decode; 5 rounds Williams, 525 visits, 31 void (timings
   from kept), 7 failed (left out); the rig change (page left before close) applied to every arm. No phone, no real link.
8. **Owner** (a trade-off, so brought, not adopted): whether ranked streams under `bbr` go forward as the release's
   candidate, given (4). Proposed rows for the next queue, not appended: the ranked-only decode failure's cause; AB
   against P on the lab host over the PROFILES-OF-INTEREST profiles; a design for resetting streams that left the want.

*For the owner:* when you jump, the frames you now want wait in two queues. The first is inside our server: it has
already handed several megabytes of the old position's frames to the transport library. The second is in the network's
router, which a default (Cubic) sender fills until it overflows. Giving each frame its own stream with a rank lets the
jump's frames skip the server's queue; the BBR sender keeps the router's queue short. Measured on the relay, either alone
helps little on a deep router queue (the release under BBR: fill x0.98), but together they cut the wait after a jump to
a quarter or a third and the fill by a third, and never lose to the release on any of the five link shapes. Holding the
server's queue to the congestion window (W) sounded like the gentler rule, but it hurts on lossy links and on top of
BBR. Before adopting the pair: BBR sends a lot of lost data into a shallow lossy queue, quinn calls its BBR experimental,
and seven visits with ranked streams failed to decode a frame on the lossy links, which the release never did. The
fast links say nothing here: this container's decoding was the limit there.
