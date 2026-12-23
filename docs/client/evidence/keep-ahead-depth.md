# How deep the keep part should go by default

*The owner's question, 2026-12-22:* is K = 0, *nearby*'s, the best default; downloading everything is not, for a large
series. *Decides:* the default preset's K (`keepMs` in [`client/view/presets.js`](../../../client/view/presets.js)), and
whether it depends on the series. Labels: (T) theory, (D) derived from code or cited rows, (M) measured here, (N) not
measured. Written 2026-12-22 by the row that runs it; the protocol (§3, §4) pushed before the first counted visit.

## 1 · The decision and its outcomes

| outcome | what it means | leads to |
| --- | --- | --- |
| **Z** | no candidate removes a wait of 100 ms or more in a cell a reader meets, or each that does costs a jump more than 50 ms | K = 0 stays the default; the page says where a K > 0 would earn its MB |
| **K** | a candidate removes such a wait and costs no jump more than 50 ms | proposed to the owner as the default, its extra MB beside it, for the owner to judge (a phone pays for them) |
| **S** | it passes only on series or links of one kind | a K that depends on the series (by n − W or by MB), proposed with its scope |

*The rule, fixed by the brief:* a new default must remove a wait of 100 ms or more in a case a reader meets, cost no
jump more than 50 ms, and show its extra MB beside it. No product change here.

## 2 · Theory first

**What K is in the code** (D, `claude/release-v0` `55da266aa`). The want is one order around the reader; its first D
frames are decoded and held (D at most the memory window W, `memoryWindow`: the whole decoded frames that fit in
256 MiB); past them `keepMs` of the measured goodput is fetched one group a run and kept coded (`downloader.js`
`serveKeep`), only once the decode part owes nothing, and only while `budget < n` (`Controller`, `#keepAhead`): **where
the series fits its memory window K moves nothing**. A kept frame is fetched, not decoded: it hides the link's wait,
not the decoder's.

**What D alone hides** (T). Once D is held and the reader moves one way, about three quarters of it lies ahead
(`AHEAD_PER_BEHIND`, [`ask-model.md`](ask-model.md) §15): a silence of the link shorter than A ÷ pace is hidden, A the
frames held ahead. While the reader moves no faster than the link refills D, D stays full. K earns only (a) when the
reader outruns the link, (b) when a silence lands while D is refilling, (c) on a jump into what is kept.

**One table** (T; coded frame bytes from the bundles where named, else assumed; paces assumed: reading 1 frame/s, scroll
3/s, cine 15/s; "+ s" is the extra silence hidden at scroll pace; K's frames are `goodput × keepMs ÷ b̄`, capped at n − W):

| series kind | Mbit/s | D, MB | D full, s | silence D hides, s (read / scroll / cine) | K = 2 s of link adds | K = 10 s adds | the rest of the series |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cine that fits (`usb_cine`, 64 fr, ≈0.05 MB, W ≥ n) | 5 / 20 / 100 | 3.2 | 5.1 / 1.3 / 0.3 | all: held whole | **nothing** (K clamped to 0) | nothing | 0 |
| DBT of W 27 (2457×1996, n 60, ≈0.27 MB assumed) | 5 | 7.3 | 11.7 | 20 / 6.8 / 1.4 | 5 fr, 1.3 MB, +1.5 s | 23 fr, 6.2 MB, +7.7 s | 9 MB, 14 s |
| | 20 | 7.3 | 2.9 | 20 / 6.8 / 1.4 | 19 fr, 5.0 MB, +6.2 s | 33 fr (all), 8.9 MB, +11 s | 9 MB, 4 s |
| | 100 | 7.3 | 0.6 | 20 / 6.8 / 1.4 | 33 fr (all), 8.9 MB | all | 9 MB, 1 s |
| `dbts_b1-q8-g8` (2560×3328, n 50, W 15, 0.463 MB, §12.14) | 5 | 6.9 | 11.1 | 11 / 3.8 / 0.8 | 3 fr, 1.2 MB, +0.9 s | 13 fr, 6.2 MB, +4.5 s | 16 MB, 26 s |
| | 20 | 6.9 | 2.8 | 11 / 3.8 / 0.8 | 11 fr, 5.0 MB, +3.6 s | 35 fr (all), 16 MB, +12 s | 16 MB, 6 s |
| | 100 | 6.9 | 0.6 | 11 / 3.8 / 0.8 | 35 fr (all), 16 MB | all | 16 MB, 1 s |
| several GB (n 2 000, 2 MB coded, W 64, assumed) | 5 | 128 | 205 | 48 / 16 / 3.2 | 1 fr, 1.2 MB, +0.2 s | 3 fr, 6.2 MB, +1 s | 3.9 GB, 1.7 h |
| | 20 | 128 | 51 | 48 / 16 / 3.2 | 2 fr, 5 MB, +0.8 s | 12 fr, 25 MB, +4.2 s | 3.9 GB, 26 min |
| | 100 | 128 | 10 | 48 / 16 / 3.2 | 12 fr, 25 MB, +4.2 s | 62 fr, 125 MB, +21 s | 3.9 GB, 5 min |

Read off the table (T): at reading and scroll pace D alone hides a 1.7 s or 3 s silence on every kind, once full; at
cine pace it does not on a DBT, but there the decoder, not the link, bounds a software decode (§2 above), so kept coded
frames help a cine less than the table says. K's gain is largest on a volume between W and a few W on a fast link,
where 10 s of link is the whole rest; on a series of several GB, 10 s of link is a few frames, so no K of seconds
downloads "everything" and the owner's worry is met by the seconds' cap itself.

## 3 · Candidates, and the survivors

| candidate | kept or not | why (label) |
| --- | --- | --- |
| K = 0 (*nearby*) | the reference, arm **N** (and **N2**, its A/A) | today's default |
| a number of seconds of link (*wider*: 10 s) | arm **W** (as refused on 12-02) and **WS** (with the stop) | the existing preset; its K scales with the link |
| a fixed number of frames or MB | not a separate arm | at one link rate it is a number of seconds (D): 2 s at 20 Mbit/s is 5 MB, 11 frames, which **K2S** carries; they differ only across rates (§2's table), which one link cannot show |
| the rest of the series when under a size | not a separate arm | on `dbts_b1` at 20 Mbit/s the rest, 16 MB, is under 10 s of link (25 MB): it is **WS** (D) |
| K = 2 s of link | arm **K2S** (with the stop) | the smallest K that covers a group in flight past D at 20 Mbit/s |
| K only while the reader moves one way | not run in §6 or §7; run once in §9 | *Corrected 2026-12-22 (review, B1):* culled here as "on every cell below the reader moves one way or jumps, so it equals its parent K" (T), which is wrong: on JUMP the reader is still from the open to the jump (`run.mjs` `JUMP: { afterMs: 500, path: [N - 1], dwell: 0 }`), so a K gated on a one-way move has nothing kept in flight there and equals N (T); no sourced hard constraint eliminates it |

**The stop** is `claude/jump-wait`'s client change at `16f37f70d` (`a-jump-during-a-fill.md`, PR 632, not merged): on a
want that leaves its run, the frames in flight the new want dropped are stopped. It is in every arm whose name ends in
S, applied to `claude/release-v0` `55da266aa` unchanged; **NS** is K = 0 with it, so its effect on the default is
read apart. K2S needs a preset the product lacks: the arm's tree only gains `keep-2s` (`keepMs: 2000`) in `presets.js`.

## 4 · Protocol

**Rig** (`lab/keep-ahead-depth/run.mjs`, from `lab/window-v0/jump.mjs`): the product's viewer, worker view, a fresh
headless Chromium each visit; one series server pair and one static host per tree; both planes through
`lab/scripts/link_impair.py` on its own core: 20 ms one way, 20 Mbit/s, a 170-packet queue, no loss; a **silence** is
the relay's `blackout <ms>` (both directions dropped), sent when the cell's step is shown. Series `dbts_b1-q8-g8`
(n 50, W 15, groups of 8). Arms per §3: N, N2, W, NS, WS, K2S, in `lab/order.mjs`'s Williams order, one order a cell a
round. Eight rounds, 6 arms × 5 cells = 240 visits.

**Cells** (from the decode part held; a step's wait is input to the frame shown, the paint included):

| cell | what the reader does | reads |
| --- | --- | --- |
| SCROLL | 3 s still, then frame 1 to 49, a step 100 ms after each frame is shown (past the memory window, faster than the link) | summed wait, steps over 100 ms |
| SIL17, SIL30 | 3 s still, then 1 to 49 at 300 ms a step; a silence of 1.7 s / 3 s once step 8 is shown | summed wait, steps over 100 ms |
| JUMP | 0.5 s after the decode part is held, to frame 49 (a jump while the keep part is in flight) | the jump's wait |
| RETURN | 3 s still, 1 to 30 at 100 ms, then back to frame 3 (seen, outside D) | the return's wait |

**Reported, per arm and cell:** medians of the waits the reader sees, and the bytes that reached the downloader
(`arrivals.bytes`, read from the view worker's telemetry 1 s after the last step) against N's; "fetched and never
shown" is that minus the distinct frames the path shows × their mean (D).

**Run.** The driver and the browsers on cores 0 to 2 (`taskset -c 0-2`), the relay alone on core 3; a visit whose relay
timed itself late (`--self-timing`, p99 over its bound) is void and left out. *Amended 2026-12-22, after the smoke, pushed as round 1
began* (its first counted visit started about 9 s before the push; the decision, outcomes and predictions were pushed
17 minutes earlier, and the amendment states only the pinning the run used): the smoke (round 0, `rows/smoke.jsonl`, not counted) ran the driver unpinned, so its browsers
shared the relay's core and 4 of its first 20 visits were void; the counted run is rounds 1 to 8. The smoke's SCROLL,
SIL and JUMP rows were seen before this amendment; §5's predictions were not changed after it.

**Noise.** The larger of 30 ms and N2's gap to N on the same cell is the floor under which a difference is a tie.

## 5 · Predictions, per cell (T, written before any counted visit)

* **SCROLL**: N refills each frame past D on the link while the reader outruns it (6/s against 5.4/s, §2) and on the
  decoder; W, WS and K2S hold 3 s of fetched frames ahead, so their summed wait is **lower by 100 ms or more** than N's.
  K2S's gain is smaller than WS's. W ≈ WS (no jump). NS ≈ N. *Refuted* if no K arm is 100 ms lower.
* **SIL17, SIL30**: at 300 ms a step D holds about 4 s ahead; every arm hides the silence: **a tie** (within the noise),
  no arm with a step over 100 ms caused by it. *Refuted* if N's summed wait exceeds a K arm's by 100 ms or more.
* **JUMP**: N has nothing in flight (D held, K 0): the jump waits a round trip, two frames and a decode. W has a keep
  group in flight (up to 3.7 MB, 1.5 s of link) and waits behind it: **later than N by 500 ms or more**. WS and K2S stop
  it, but what is already in the relay's queue and quinn's send window still arrives first: **later than N by 50 to
  400 ms**, failing the rule's 50 ms. NS ≈ N. *Refuted* (in the K arms' favour) if WS or K2S is within 50 ms of N.
* **RETURN**: the cache keeps a decoded frame's coded bytes under every preset (D, `downloader.js` `toCache`), so frame 3
  is read from the device in every arm: **a tie**. *Refuted* if N is later by 100 ms or more.
* **Bytes**: N ≈ NS ≈ the frames shown plus D; W and WS the whole series (about 23 MB) on cells of 3 s or more; K2S
  about 5 MB more than N.

So the prediction, overall: **outcome Z** on this series and link, the K arms gaining on SCROLL but failing JUMP, unless
the stop clears the jump to within 50 ms.

## 6 · Results (M, 2026-12-22, rounds 1 to 8)

Run on `claude/keep-ahead-depth` from `7da6f9951` (the page's commit before the first counted visit), trees
`55da266aa` and that with `stop-arm.patch`; rows `lab/keep-ahead-depth/rows/rows.jsonl`, 240 visits, 237 kept (3 void
by the relay's self-timing, none failed); summary `rows/summary.txt` by `summary.py`. Medians of 8 (7 where a visit was
void); a cell's wait is the summed steps (SCROLL, SIL) or the one step (JUMP, RETURN); MB is what reached the downloader.

| cell | N | N2 (A/A) | W | NS | WS | K2S | prediction (§5) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SCROLL, ms | 4 556 | 4 424 | **3 596 (−960)** | 4 179 | 4 119 (−438) | **3 710 (−846)** | K arms 100 ms+ lower: **met**; W ≈ WS: **missed** |
| SIL17, ms | 2 006 | 2 275 | 1 642 (−364) | 2 068 | 1 656 (−350) | 1 538 (−467) | a tie: **refuted** |
| SIL30, ms | 2 826 | 2 739 | **1 582 (−1 244)** | 2 894 | **1 544 (−1 282)** | **1 574 (−1 252)** | a tie: **refuted** |
| JUMP, ms | 595 | 628 | 694 (**+98**) | 1 076 (+482) | 1 387 (+792) | 1 032 (+436) | W +500 or more: **missed** (+98); WS, K2S +50 to +400: met in sign, past it in size |
| RETURN, ms | 888 | 906 | 546 (−342) | 830 | 544 (−344) | 558 (−330) | a tie: **refuted** |
| MB, JUMP / RETURN | 11.0 / 18.7 | 11.0 / 18.7 | 12.4 / 23.2 | 11.9 / 18.7 | 13.1 / 23.2 | 13.8 / 23.2 | W the whole series on cells of 3 s: met on RETURN |

On SCROLL and SIL every arm fetched the whole series (23.2 MB) because the path shows every frame: K moves no byte there,
only when it arrives. The noise floor: N2's gap is 133 ms (SCROLL), 270 (SIL17), 87 (SIL30), 32 (JUMP), 18 (RETURN).

**Why D did not hide the silence** (D from the rows, refuting §2's "three quarters ahead" at this series): at groups of
8 and W 15 the decode part is two groups, and it moves a whole group at a time, so when the silence starts at frame 9
only frames 10 to 15 are held ahead; the reader reaches 16 about 2.3 s later, and the next group (3.7 MB, 1.5 s of
link) starts only then. Every N and NS visit on SIL waited at frame 16 to 18, 0.2 to 1.4 s; no K arm had a step over
100 ms on SIL. §2's A ≈ ¾ W holds at groups of 1, not here.

**The jump is bimodal** (M): every arm's jumps fall near 0.6 s or near 1.1 to 1.9 s. In the slow mode: N 1 of 8, N2 3,
W 3, NS 6, WS 5, K2S 4. The three arms with the stop, 15 of 24; those without, 7 of 24 (Fisher, one-sided
p = 0.02). In the fast mode W is about 80 ms behind N (674 against 594 ms, medians of the
jumps under 900 ms): the asks are ranked, so what is ahead of the jump's frames is what already sits in the bottleneck,
the relay's standing queue, which the product's BBR sender keeps standing ([`transport-conclusions.md`](../../transport/transport-conclusions.md),
the congestion controller's line: "it stands 27–294 ms of queue"); this relay holds 170 packets, 82 to 102 ms at 20 Mbit/s for packets of 1 200 to 1 500 bytes (D). *Corrected 2026-12-22 (second review, n2): it gave 102 ms, which takes 1 500-byte packets without saying so.* So the 80 ms is the
fixture's queue depth filled by the keep part, not a property of K: on a phone link it is that link's standing queue,
longer behind a deep radio buffer, shorter under queue management (T). *Corrected 2026-12-22 (review, m1); it was given as
"the keep group in flight".* On 12-02 the same jump waited ×3.5 ([`ask-model.md`](ask-model.md) §12.14, LTE). Not diagnosed: what
sends a jump to the slow mode, and why the stop sends it there more often on the product's viewer, while on the
stand-in page it made the jump sooner (`a-jump-during-a-fill.md` on `claude/jump-wait` `16f37f70d`).

**The return** (M, not diagnosed): frame 3 is in the device's cache in every arm, yet N waits 0.9 s and the K arms
0.55 s. Read in the rows only; the K arms' cache holds the frames of the whole series, N's those it decoded.

**Where the host saturates** (M): the browsers have three cores and decode AV1 in software; on SCROLL every arm has
steps over 100 ms (median 4 to 9 a visit), so the decoder, not the link, bounds much of that cell; the smoke on four
unpinned cores (not counted) showed W and K2S about 2.5 s lower than N there. SCROLL's gain is a floor on this host.

**By the rule** (§1): each K arm removes a wait of 100 ms or more in four cells a reader meets (SCROLL, both silences,
the return), and each costs the jump more than 50 ms beyond the noise: W +98, K2S +436, WS +792. **No candidate
passes.**

## 7 · The stop under a keep part, re-checked once (pre-registered 2026-12-22, before its counted visits)

*Found reading the code while §4's run ran* (D, `stop-arm.patch` on `downloader.js` `serveWant`): the stop spares every
frame in `keepOrder`, and under any K > 0 `keepOrder` is the whole want past D, every frame of the series not decoded
(the controller sends the order whole when K > 0, [`ask-model.md`](ask-model.md) §14.4); `goodput × keepMs` cuts it
only in `serveKeep`. So **under K > 0 the stop stops nothing of the keep part**, and WS and K2S test the stop only on the
decode part's frames. A K arm may lose JUMP to this, not to K: the losers are re-checked once (`CLAUDE.md` §Measurement).

**The arm's change** (`cap-arm.patch`, on top of `stop-arm.patch`, lab only, not proposed here): one function,
`keepReach()`, the keep order's head that `goodput × keepMs` covers, used by `serveKeep` as before and by the stop,
which now spares only the decode part, the whole groups of that reach, and what an ask waits on. Arms **WC** and **K2C**
are W's and K2S's presets on it.

**Protocol.** As §4, `CAP=` the third tree; arms N, N2, NS, K2S, K2C, WC; cells JUMP and SCROLL; rounds 11 to 18,
Williams order over the six; rows `rows/recheck.jsonl`.

**Predictions** (T). WC = WS on JUMP within the noise: at 20 Mbit/s the reach of 10 s is the whole rest of `dbts_b1`, so
it spares what WS spares. K2C's jump is sooner than K2S's by 150 ms or more (the keep group in flight, up to 3.7 MB,
is stopped), but still later than N's by 50 to 150 ms (what already sits in the relay's queue and the path, about 0.35 MB,
arrives first), so it fails the rule's 50 ms narrowly. K2C's SCROLL is within the noise of K2S's (the cap changes
nothing while the reader moves one way). *Refuted* if K2C's jump is within 50 ms of N's (then K2C passes), or no sooner
than K2S's (then the keep group in flight is not the jump's cost).

### 7.1 · Results (M, 2026-12-22, rounds 11 to 18)

From `7c30a56df` (§7 pushed before its first visit); rows `rows/recheck.jsonl`, 96 visits, none void or failed; summary
`rows/recheck-summary.txt`. Medians of 8.

| cell | N | N2 | NS | K2S | WC | K2C |
| --- | --- | --- | --- | --- | --- | --- |
| SCROLL, ms | 3 841 | 4 140 | 3 814 | 3 292 (−548) | 3 449 (−392) | 3 466 (−375) |
| JUMP, ms | 817 | 839 | 1 120 (+304) | 1 050 (+234) | 1 120 (+302) | **782 (−35)** |
| JUMP, in the slow mode | 4 of 8 | 4 | 5 | 4 | 5 | 3 |
| JUMP, the fast mode's median (jumps under 900 ms) | 584 | 601 | 585 | 682.5 | 653 | 671 |
| MB, JUMP | 11.5 | 11.5 | 11.9 | 13.4 | 12.4 | 12.4 |

Against §7's predictions: WC = WS **met** in sign (+302 here, +792 there, both in the slow mode more often than N);
K2C sooner than K2S by 150 ms or more **met** (−268); K2C later than N by 50 to 150 ms **refuted by the median**
(−35 ms, so by the letter of §1 K2C passes); K2C's SCROLL within the noise of K2S's **met** (N2's gap 299 ms).

**Why the letter is not the reading** (M, both runs): the jump is bimodal in every arm, and N itself went to the slow
mode 1 of 8 times in §6 and 4 of 8 here, so a median of 8 counts modes. Within the fast mode, where the two runs agree,
every K arm is later than N by 69 to 99 ms (W 674, WS 684, K2S 674 and 682.5, WC 653, K2C 671 against N's 594 in §6 and 584 here;
medians of the jumps under 900 ms, the split no jump falls near: none between 877 and 1 028 ms), the capped stop
included: what the keep part has put in the relay's standing queue (§6) costs about 80 ms whatever the stop. *Corrected
2026-12-22 (review, m2): it gave the upper middle of an even count (K2S 697, N2 611, N 585) as the median, and 60 to 110 ms.* *Corrected 2026-12-22 (second review, n1): it gave 52 to 99 ms against "N's 584 to 601", where 601 is N2's.*
Pooled over both runs the arms with a stop of any kind reach the slow mode 32 of 56 times with K2C (one-sided Fisher
against 15 of 40 without a stop, p = 0.045) and 29 of 48 without it (p = 0.027). *Corrected 2026-12-22 (review, m3): it
gave 29 of 48 as "any kind", which leaves K2C out.* The slow mode follows a slower fill (median 3.97 s against 3.67 s),
and in every one of the 96 jumps of both runs it comes with the relay's queue overflowing (4 040 to 16 857 datagrams
dropped a visit) while no fast-mode jump overflowed more than 730 (M): a lead for its own row, not a diagnosis.

## 8 · Verdict, with its scope

*Updated 2026-12-22 by §9.2.1:* with the far jump's slow mode removed (`--congestion cubic-restart`) and no stop in
the K arms, the one-way K passes the rule (−800 ms on the scroll, no cost on either jump) and is **proposed to the owner
as the default (outcome K)**, scoped to that controller; under today's `bbr` the reading below stands.

**Outcome Z, provisional**: K = 0 stays the default. On `dbts_b1-q8-g8` at 20 Mbit/s and 40 ms, on this host, every K
tried removes waits a reader meets, 0.35 to 1.3 s on a scroll past the memory window, a 1.7 s or 3 s silence while
scrolling and a return to a seen frame, at no extra byte where the reader goes on to see the series and 1 to 4.5 MB where
not; and every K costs a far jump while it keeps about 80 ms in the jump's usual (fast) mode, past the rule's 50 ms: the
relay's standing queue the keep part fills, so the size of that cost is this link's queue depth (§6), not K's.
K2C (2 s of link, the stop capped at the keep reach) passes by the median of the re-check, and only by fewer visits
in the slow mode; it is not proposed on that. The one-way K (§9, run once after the review) fails by the same letter,
+97 ms on the still jump through one more slow-mode visit than N, while in the fast mode it is N's on both jump cells
(+17 and +23 ms, 2 visits each). Provisional because the jump's slow mode, which every arm reaches and today's default
too, decides the median more than K does, and is not explained.

**What would change it** (T, from §6 and §7): a K whose keep group yields to a jump within 50 ms, which needs the keep
part's frames in flight to stop being in the jump's way (the stop does not do it: §7.1's fast mode), or a rule that
weighs a 1 s scroll wait against an 80 ms jump wait, which is the owner's. Whether K depends on the series (outcome S)
is theory here: on a cine that fits K moves nothing (§2), and on a series of several GB 10 s of link is a few frames.

**Found on the way, each with its action** (this file's rule, appended to `claude/work-ledger:docs/queue-measure-2026-12-22.md`):
the stop of `claude/jump-wait` spares the whole keep order under K > 0 (§7), and on the product's viewer the jump goes
to its slow mode more often with the stop than without (§6, §7.1; PR 632 measured it on the stand-in page, sooner).

**Scope.** One series, `dbts_b1-q8-g8` (50 frames of 2560×3328, W 15, groups of 8, 23.2 MB); one link through the
relay (20 Mbit/s, 40 ms round trip, a 170-packet queue, no loss; silences as the relay's drop of both directions);
one 4-vCPU cloud container, browsers on three cores, software AV1 decode, headless Chromium, a fresh browser and empty
cache each visit; 8 rounds a run, three runs (the third a rebuilt bundle, §9.1); no phone, no radio, no reader data. The TypeScript client only.

**In plain words, for the owner.** Downloading a little ahead of the frames held in memory (*wider*, or even two
seconds' worth) makes scrolling through a big tomosynthesis volume and riding out a short network drop clearly
smoother, often by a second, and costs no extra data when the reader goes through the whole volume anyway. Its price is
that a jump to a far frame, made while it is downloading ahead, shows about a tenth of a second later. The rule written
before the test said no jump may get more than a twentieth of a second later, so *nearby* stays the default for now.
A third setting, which downloads ahead only once the reader has moved two frames the same way, was tried after a
review: it removes as much waiting, and when the far jump is quick it is as quick as today's, but it lost the rule by
one slow jump in seven, so it is not proposed until the slow jump is fixed. Two things surfaced that matter more than
the setting: a far jump sometimes takes twice as long in every setting,
today's included, and the "stop what is no longer wanted" fix waiting in PR 632 made that happen more often on the
real viewer. Both are queued to be fixed. If you would trade a tenth of a second on such a jump for a second less waiting
on scrolls and drops, the setting to choose is *wider*, at up to 4.5 MB more on a volume like this one when the reader
does not look at all of it.
*Added 2026-12-22 (§9.2.1):* with the server's earlier sending pace (`cubic-restart`) the slow far jump never happened,
and the setting that downloads ahead only once the reader moves one way then cost no jump anything while still saving
0.8 s on the scroll; it is proposed as the default if the server's pace is switched, at up to 3.7 MB more when the reader
jumps away mid-move.

## 9 · The one-way K, run once (pre-registered 2026-12-22, before its counted visits)

*Why* (§3, corrected): the candidate "K only while the reader moves one way" was culled on a wrong derivation and is
owed one run, as §7's arms were. Its fair cells are the still jump (JUMP), where theory says it has nothing kept in
flight, and a jump made during a one-way move, where it keeps as its parent does.

**The arm** (`one-way-arm.patch`, on top of `stop-arm.patch` and `cap-arm.patch`, lab only, not proposed here): **K2O**,
a lab preset `keep-2s-one-way` (`keepMs: 2000`, `oneWay`); the controller sends the keep part only after two steps of
one frame the same way, and a turn or a jump drops it (the want falls back to the decode part, so the capped stop stops
the keep frames in flight). Its opening want is N's. Its parent is K2C (2 s of link, the capped stop), the best K of §7.1.

**Protocol.** As §4 and §7, `ONEWAY=` the fourth tree; arms N, N2, K2C, K2O in `lab/order.mjs`'s Williams order over
four; cells SCROLL, SIL17, JUMP as §4, and **JUMPMOVE**: 0.5 s after the decode part is held, frames 1 to 12 at 300 ms a
step, then to frame 49; it reads the jump's wait (the last step), the move's summed wait beside it. Rounds 21 to 28, 128
visits, rows `rows/one-way.jsonl`; one smoke round (round 0, `rows/one-way-smoke.jsonl`) first, not counted. The noise
floor and voids as §4; the rule as §1, on all four cells, by the median; the fast-mode medians and slow-mode counts
(`summary.py`, a jump of 900 ms or more) reported beside, and a pass carried by fewer slow-mode visits named as such (§7.1).

**Outcomes.** K2O removes a wait of 100 ms or more (SCROLL or SIL17) and costs neither JUMP nor JUMPMOVE more than 50 ms
over N: outcome **K** for it, proposed to the owner with its MB, and `design.md`'s line moves. It fails only on JUMPMOVE:
**Z** stands, and the one-way K's price is scoped to a jump made while moving. It fails on JUMP: against theory, so its
patch is read once for a loss to its implementation before any verdict.

**Predictions** (T):
* **JUMP**: K2O has nothing kept in flight (the reader is still), so its fast-mode median is within 30 ms of N's; it
  carries the stop, so its slow-mode count is an arm-with-a-stop's (NS 6 and 5 of 8), and its median may be set by modes.
* **JUMPMOVE**: K2O keeps from the second step on, as K2C keeps from the open: both have keep frames in the relay's queue
  at the jump, so both are later than N in the fast mode by 50 to 110 ms (§6's standing queue), K2O within the noise of
  K2C. *Refuted* if K2O's fast-mode jump is within 50 ms of N's.
* **SCROLL**: K2O within the noise of K2C (its keep starts 0.2 s into the scroll), both 100 ms or more below N.
* **SIL17**: K2O keeps for 2.1 s before the silence (steps 2 to 8), enough for the group after the decode part
  (3.7 MB, 1.5 s of link): 100 ms or more below N, within the noise of K2C. *Refuted* if within 100 ms of N.
* **Bytes**: K2O as N on JUMP (11.0 to 11.5 MB), as K2C on SCROLL and SIL17 (the whole series, 23.2 MB).

So the prediction, overall: K2O passes JUMP and fails JUMPMOVE, **outcome Z stands**, with the one-way K's cost scoped to
a jump made while the reader moves.

### 9.1 · Results (M, 2026-12-22, rounds 21 to 28)

From `9a7fffc2a` (§9 pushed 18:51 UTC; the first counted visit began 19:02); trees `55da266aa` (N, N2), with the
three patches (K2O) and without the last (K2C); rows `rows/one-way.jsonl`, 128 visits, 114 kept, 14 void by the relay's
self-timing (none failed; 4 of 16 in the smoke too, against 3 of 240 in §6), so some medians are of 5 to 7; summary
`rows/one-way-summary.txt`. The series rebuilt for this run by `scripts/demo-series.sh` (23 208 296 bytes against §6's
23 206 924: the encode is not byte-identical across builds; 50 frames, the total within 0.01 %).

| cell | N | N2 (A/A) | K2C | K2O | noise floor |
| --- | --- | --- | --- | --- | --- |
| SCROLL, ms | 4 102 | 3 881 | 3 160 (−942) | **3 379 (−723)** | 221 |
| SIL17, ms | 2 566 | 2 376 | 1 626 (−940) | **1 600 (−966)** | 190 |
| JUMP, ms | 999 | 1 075 | 700 (−299) | 1 096 (**+97**) | 76 |
| JUMP, slow mode; fast-mode median | 4 of 7; 593 | 4 of 7; 602 | 2 of 5; 670 | 5 of 7; 610 | |
| JUMPMOVE, the jump, ms | 1 113 | 888 | 1 224 (+112) | 1 118 (+5) | 226 |
| JUMPMOVE, slow mode; fast-mode median | 4 of 7; 574 | 4 of 8; 649 | 7 of 8; 619 | 5 of 7; 597 | |
| JUMPMOVE, the move's summed wait, ms | 378 | 379 | 411 | 390 | |
| MB, JUMP / JUMPMOVE | 11.5 / 15.7 | 11.9 / 15.7 | 12.0 / 23.2 | 11.9 / 19.5 | |

Against §9's predictions: JUMP, K2O's fast mode within 30 ms of N's **met** (+17, on 2 visits), its slow-mode count an
arm-with-a-stop's **met** (5 of 7), and its median set by the modes **met**; JUMPMOVE, K2O and K2C later than N by 50 to
110 ms in the fast mode **refuted** (+23 on 2 visits, +45 on 1: too few to carry either way); SCROLL within the noise of
K2C and 100 ms or more below N **met**; SIL17 100 ms or more below N and within the noise of K2C **met**; bytes **met**.

**By the rule** (§1, the median): K2O removes 723 ms (SCROLL) and 966 ms (SIL17) and costs JUMP +97 ms over a floor of
76: **it fails**, on JUMP. §9 says a loss on JUMP is read once for its implementation: on JUMP the reader takes no step
before the jump, so K2O's want is N's want throughout (the patch sends the keep part only from a second step); what
differs from N is the capped stop, which NS also carried and which §6 and §7.1 saw reach the slow mode more often. Its
fast mode is N's (+17 ms); its median is one more slow-mode visit than N's (5 of 7 against 4 of 7). So it loses to the
slow mode, not to its keep. K2C passes by the median again (−299 ms) and again by fewer slow-mode visits (2 of 5, with 3
void), and on JUMPMOVE it goes to the slow mode 7 of 8 times: its keep from the open is what the jump meets. By the letter K2C passes all four cells (JUMPMOVE +112 inside its 226 ms floor), but its JUMP pass rests on the voids: its three voided JUMP visits were all slow (1 065, 1 143, 1 201 ms). The void rule is not independent of the mode here (5 of the 8 voided jumps were slow, each overflowing the relay's queue); with the voids kept, as a sensitivity only, K2C costs JUMP +292 ms and K2O +256, both fail, and Z holds either way. JUMPMOVE's floor (226 ms) is wider than the rule's 50 ms, so by the median that cell cannot show a 50 ms cost at 7 visits. *Corrected 2026-12-22 (second review, m1): it left K2C's reading by the rule unstated and read its JUMPMOVE slow-mode count as a loss.*

**The slow mode and the relay's queue** (M, all three runs): of the 56 jumps here, every one at 900 ms or more came with
the relay's queue overflowing (4 707 to 31 146 datagrams dropped a visit); of the fast ones, two (N2 on JUMPMOVE, 724 and
748 ms) overflowed and none other dropped more than 316. With §7.1's 96 that is one lead for the slow mode's own row:
the jump is slow when the sender has overflowed the bottleneck and is recovering lost packets, not when K is deep.

### 9.2 · The one-way K on the slow mode's fix, run once more (pre-registered 2026-12-22, before its counted visits)

*Why* (M, §9.1): K2O failed the rule on JUMP by one more slow-mode visit than N, and every slow jump came with the
relay's queue overflowing. Since then `claude/jump-slow-mode:docs/client/evidence/far-jump-two-modes.md` (PR 661,
reviewed blind) found that slow mode to be the link's: under the server's default `bbr` a session either never
overflows the relay's queue or overflows it from 0.8 s after the dial; `--congestion cubic-restart` took JUMP's slow
mode from 5 of 8 to 0 of 8 and made no cell slower (M there). And `claude/stop-keep-reach:docs/transport/evidence/a-jump-during-a-fill.md`
§8 (PR 664) ends by its rule's letter in **DROP**: the stop is not proposed for the
product's viewer. So the one thing §9.1 found between K2O and N on the still jump is gone from both sides.

**What changes from §9, and nothing else:** (1) every arm's two servers run `--congestion cubic-restart`
(`run.mjs`'s `CONGESTION=`, recorded in each row); (2) K2C and K2O carry **no stop**: their trees are §9's with
`no-stop-arm.patch` on top, which removes the `stopFrames` call (so K2C is the plain 2 s keep part; the label is kept
for the run's continuity). N and N2 are §9's base tree, which has no stop. Rig, cells (SCROLL, SIL17, JUMP, JUMPMOVE),
Williams order, noise floor, voids, slow-mode split (900 ms) and summary as §9. Rounds 31 to 38, 128 visits, rows
`rows/one-way-rerun.jsonl`; one smoke round first (round 30, `rows/one-way-rerun-smoke.jsonl`), not counted.

**Outcomes** (§9's, by §1's rule on the median): K2O removes a wait of 100 ms or more (SCROLL or SIL17) and costs
neither JUMP nor JUMPMOVE more than 50 ms over N past the floor: outcome **K** for it, and `design.md`'s line moves.
Otherwise **Z** stands, and is no longer provisional if N reaches the slow mode on neither jump cell (none of N's
kept JUMP and JUMPMOVE visits at 900 ms or more); if N still does, Z stays provisional and the slow mode is named
as not removed by the fix on this rig.

**Predictions** (T):
* **The slow mode**: none in any arm on JUMP (the fix's 0 of 8); on JUMPMOVE, where the keep part runs for 3.6 s
  before the jump, none either, since the mode is set in the session's first second (far-jump §5).
* **JUMP**: K2O's want is N's throughout and it now carries nothing else: within the floor of N (a tie). K2C, which
  keeps from the open, later than N by about §6's 80 ms of standing queue, if `cubic-restart` keeps a queue standing;
  within 50 ms of N if it does not. *Refuted* if K2O is more than the floor from N.
* **JUMPMOVE**: K2O keeps from the second step, so at the jump it has keep frames queued as K2C does: both later than N,
  K2O within the noise of K2C. *Refuted* if K2O is within 50 ms of N there.
* **SCROLL, SIL17**: both K arms 100 ms or more below N (N is sooner under `cubic-restart` too, far-jump §4: the gain
  may shrink, but §9.1's 723 and 966 ms are far past the floor).
* **Bytes**: as §9.1.

So the prediction, overall: K2O ties N on JUMP and loses JUMPMOVE by more than 50 ms if the link keeps a queue standing
under `cubic-restart`; then **Z stands, no longer provisional**, with the one-way K's price scoped to a jump made while
the reader moves. If `cubic-restart` keeps no standing queue, K2O passes both and outcome **K** follows.

#### 9.2.1 · Results (M, 2026-12-22, rounds 31 to 38)

From `42e39aa23` (§9.2 pushed 20:12:07 UTC; the first counted visit began 20:16:18); trees `55da266aa` (N, N2), with
`stop-arm.patch`, `cap-arm.patch` and `no-stop-arm.patch` (K2C) and `one-way-arm.patch` on top (K2O); every server
`--congestion cubic-restart`; rows `rows/one-way-rerun.jsonl`, 128 visits, **all kept** (none void, none failed; the
smoke's 16 as well); summary `rows/one-way-rerun-summary.txt`. Medians of 8.

| cell | N | N2 (A/A) | K2C | K2O | noise floor |
| --- | --- | --- | --- | --- | --- |
| SCROLL, ms | 2 930 | 2 926 | 1 905 (−1 026) | **2 130 (−800)** | 30 |
| SIL17, ms | 1 400 | 1 348 | 1 358 (−43) | 1 326 (−75) | 53 |
| JUMP, ms | 554 | 554 | 633 (**+78**) | **554 (−0)** | 30 |
| JUMPMOVE, the jump, ms | 553 | 550 | 633 (**+80**) | **550 (−2)** | 30 |
| JUMP and JUMPMOVE in the slow mode | 0 of 8, 0 of 8 | 0, 0 | 0, 0 | 0, 0 | |
| MB, SCROLL and SIL17 / JUMP / JUMPMOVE | 23.2 / 11.0 / 15.3 | the same | 23.2 / 12.4 / 22.3 | 23.2 / 11.0 / 19.0 | |

The slow mode is gone: no jump of the 64 at 900 ms or more, and no session overflowed the relay's queue by 1 000
datagrams (the most 815, the median 366 in every arm; §9.1 had 4 707 to 31 146 in each slow jump).

Against §9.2's predictions: no slow mode in any arm **met**; JUMP, K2O within the floor of N **met** (−0), K2C later
by about 80 ms **met** (+78: `cubic-restart` keeps a queue standing too); JUMPMOVE, K2O later than N with K2C
**refuted** (−2, against K2C's +80); SCROLL, both K arms 100 ms or more below N **met**; SIL17, both 100 ms or more
below N **refuted** (−43 and −75: under `cubic-restart` N rides out the 1.7 s silence nearly as well, 1 400 ms against
§9.1's 2 566); bytes **met**.

**By the rule** (§1, the median): K2O removes 800 ms on SCROLL and costs neither jump anything (−0, −2 against a
30 ms floor): **outcome K for K2O**. K2C removes 1 026 ms on SCROLL and costs both jumps about 80 ms: it fails, as in
§6, by the standing queue its keep part fills. Why K2O's jump made while moving finds no such queue is not measured
here; theory (T): by step 12 the keep reach (2 s of link, about 10 frames) lies mostly inside the decode part the
steps already fetched, so little of K2O's keep part is still in flight when the jump drops it, while K2C keeps the whole
reach from the open.

**Its scope.** The pass holds under `cubic-restart`, which is not the server's default today (`bbr`, the transport's
open question T1); under `bbr` the same arm failed by the slow mode (§9.1). It holds on this series, this lossless
link and these paces; the silence's gain, large under `bbr`, is within 100 ms here. Its MB: none where the reader goes
on to see the series, none on the still jump, 3.7 MB more than N on the jump made while moving (19.0 against 15.3).

## Where it holds

One tomosynthesis series (`dbts_b1-q8-g8`, 50 frames, W 15), one link (20 Mbit/s, 40 ms round trip, no loss), one
4-vCPU cloud container without a GPU (software decode and paint, headless Chromium), a fresh browser and an empty cache
each visit; paces fixed by the cells, no reader data. No phone, no radio; the "phone's silence" is the relay's drop of
both directions for 1.7 s and 3 s. The table in §2 is theory beyond `dbts_b1`.
