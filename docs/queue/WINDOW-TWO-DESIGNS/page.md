# Two designs of the window, side by side

*Row WINDOW-TWO-DESIGNS, 2026-12-03, by a session that wrote neither design. Read: **first design**
`docs/design/window.md` at `claude/window-v1` `562ac5f50` (the page on `ask-model.md` §13), with the §13 passages it cites;
**second design** `docs/queue/WINDOW-BLIND-DESIGN/design.md` at `claude/work-ledger` `f6ad3771a`, written without reading
the first. Also read, to settle the differences: `WINDOW-V1-TAIL/answer.md`, `WINDOW-V1-COMMIT/answer.md`, `docs/WIRE.md`
§Proposed: one queue. **Nothing built, run or timed.** Labels: **(M)** measured in this repository, **(D)** arithmetic on
measured inputs ([`check.py`](check.py) for the one number re-derived here), **(T)** theory.*

## Where they agree, and so are probably right

Both designs keep **the whole series on the device, compressed, and decode only the frames near the reader**. Both stop
fetching only at a cost cap of **30 s of the link**, not at the edge of memory, so no rule depends on a series fitting in
memory. Both show **every slice** in a scroll and leave the exact frame **on request**. Both want **DBT views with every
frame alone** (a turn into a group of 8 costs ~1.1 s on the phone, D in both). Both find that **the first pass over a
slow link is set by the link**: at 20 Mbit/s `dbts_b1`'s view arrives at 5.4 slices a second, slower than a reader's 9.4,
and only fewer bytes or an earlier start helps. Both say **a jump while the background fetch runs waits behind what is
already written**, and both need **an ask that does not end the run** (`--fill-resumes-after-asks`, a lab flag today).
They agree on the times to hold the whole view: 9.3 s at 20 Mbit/s, ~2 s at 100 (D).

One limit on that agreement: the second design saw `?window=v0` in the code before choosing (its §9), so "keep compressed
past memory" is not two independent findings. The rest of the agreement is.

## Where they differ, and which the evidence supports

| question | first design | second design | the evidence supports |
| --- | --- | --- | --- |
| **How to keep a jump from waiting behind the background fetch** | Rank the jump's ask above the fetch, a stream a frame in three tiers: a change of the wire and the server (O4) | Keep little written ahead: the send window follows the congestion window (`--send-window-follows-cwnd`), plus a run an ask does not end, plus a fill that can run downward | **The second, as the first step.** The send cap is built and measured: the ask at ×0.32–0.90 of today in 25 of 28 cells, the fill +14 to +45 ms in two (M, `WIRE.md`). A stream a frame was tried once and failed its rule (PR 473, M); that the third tier and the run would fix it is a fit (T, COMMIT). The cap leaves ~0.94 MB in front of an ask (0.15 s on LTE, 1.25 s on the lossy link, D, COMMIT §5), the rank leaves none: the rank stays the next step if the lossy link still fails. The downward fill has no evidence either way and is not needed: the frames behind a jump are a few asks |
| **How many decoded frames behind a moving reader** | A fixed 6 on `dbts_b1` (WINDOW-V1-TAIL) | By the reader's speed: 3 at 6 slices/s, 4 at 9.4, 7 at 25 | **The first.** Same model (behind ≥ speed × (one decode + the wait for a decoder)); TAIL adds that a scroll is held at the decode rate when frames come from the device, which caps the speed, so a fixed number covers every pace (T). By speed buys ~0.9 s of burst after a rest on a slow link (D, TAIL) at the price of a pace clock. Simpler wins |
| **First pass at 9.4 slices/s, 20 Mbit/s** | "1.2 s of waits from the open, both"; no wait "if the reader starts ~9 s after the open" | 4.0 s waited from the open; none after 4 s of looking | **The second's numbers; the first's are mislabelled, not wrong.** From the open both today and the design wait 4.1 s; 1.2 s is the wait from the moment the opening window is held (2.8 s). With the background fetch, ~4.1 s of looking removes the wait; today waits 1.3 s however long the reader looks (D, `check.py`). So the first page **understates** its own gain: 9 s is when the whole view is held, not when the wait ends |
| **A kept frame that was never decoded** | Stored on arrival, checked at its first decode; a departure from Amendment 2 (a), named for the owner (O5) | Written to the cache on arrival; the check is not discussed | **The first saw it; the second missed it.** Either design needs the owner's yes |
| **The exact frame while the background fetch runs** | Its own connection, sharing the link: up to about twice slower (T) | The fetch pauses until the exact frame lands | **The second, untested.** Simpler and removes the share (T); costs nothing measured |
| **When the background fetch starts** | After the opening window is delivered, paced one group a run, with the link's speed read from runs | In the same run as the opening window | **The first's caution, the second's shape.** v0 read the link's speed on arrivals the decoders paced (11 Mbit/s on 50, M, KEPT-READ) and stopped short; the second design's cap needs the same estimate and did not see that fault. The cap binds `dbts_b1`'s view only below ~6 Mbit/s and its exact series below ~29 (D, §13.4 step 6), so the speed estimate matters only there, and it must be read on runs the decoders do not pace |
| **A thumb drag on the slider** | As today: faster than ~60 slices a second it moves as a jump; trails ~1.1 s on a fast drag (D) | Always a scroll, never a skip; only a tap, Home or End jumps | **Neither:** a reader's judgement, not a measurement. Both are compatible with Amendment 9 |

**What each saw that the other missed.** The first: the measured failure of v0 and its two client faults (the speed
read low, a jump decoded at half speed when the whole window goes to the decoders at once, M, KEPT-READ); the kept
frame's check; the cost in bytes against today (16.2 MB more for `dbts_b1`, D). The second: that **looking time is the
lever** (a reader spends 24–44 s on a volume and scrolls ~5 s of it, S via READER), which makes the background fetch's gain
larger than the first page says; the measured send cap; what the reader sees (a slider mark for what the device holds,
the label naming the frame painted); and that fetching **the next series** in the spare link time is the only way found to
make a slow first pass wait nothing.

## The decisions that remain

1. **The jump guard: send cap first, ranks later.** Recommended: run the existing flags before any wire change.
   *Cheapest test:* re-run WINDOW-V0-TIMED's far-jump cell (J1, LTE and the lossy link) with `?window=v0` against today,
   both with `--send-window-follows-cwnd --fill-resumes-after-asks` on the server. Both flags exist and nothing is built.
   Predicted (T, from COMMIT §5): LTE within tolerance; the lossy link down from +5.5 s to about +1.25 s, perhaps still a
   fail. The send cap as a default is a server setting, not a wire change, but it is still yours to allow.
2. **The kept frame checked at its first decode (O5).** Recommended yes: the alternative decodes every kept frame and
   throws the picture away, ~4.6 s of one phone decoder for `dbts_b1` (D). *Test:* a unit test that a kept frame failing
   its first decode is dropped and asked once.
3. **The exact frame pauses the background fetch.** Recommended yes. *Test:* the exact press during the fetch on LTE,
   paused against not paused, interleaved.
4. **Decoded frames behind: fixed 6, not by speed.** Recommended fixed. *Test:* a turn at 9.4 slices a second and at
   the decode rate on the phone; a first step back later than 100 ms refutes it (TAIL's cell).
5. **The thumb drag.** Recommended: as today, the cheaper. *Test:* the owner tries both on the phone (one switch in
   `slider.js`).

## Fixtures and limits

Every number is the two designs': `dbts_b1`'s view (50 slices, 0.464 MB a slice coded, M; the largest fixture, 107 MB
exact) and `dbts_c1`; one phone's decode rate (one evening, three decoders); one 4-vCPU cloud host with emulated LTE and a
lossy link for the measured jump; 20, 100 and 300 Mbit/s are nominal rates with no slow start, loss or queue. No real
link, no Firefox or Safari, no breast ultrasound clip stored without loss, no multi-gigabyte series. The send cap's rows
are from CT and DBT cells of 2026-10, not from the window's jump cell.

## In plain words

Two sessions designed the window separately and arrived at the same idea: download the whole series in the background
onto the device, compressed, and decode only the few slices around the reader. That agreement is worth something, though
the second session saw the idea in the code first. They differ mainly on how to keep a jump fast while that download
runs. The first design changes how the server sends: each frame gets its own lane, ranked. The second uses a server
setting that already exists and was measured: the server writes little ahead, so a new request does not queue behind
much. The measured setting should be tried first. It needs no new code, only re-running the jump test with two switches
on. The first design also undersells itself: a reader who looks at the first image for about four seconds, which
readers do, never waits on a slow link, not nine seconds as its page says. Four decisions are yours, each with a cheap
test: checking a stored frame when it is first shown rather than when it arrives; pausing the download while the exact
frame is fetched; a fixed number of slices kept ready behind the reader; and whether a fast slider drag jumps or scrolls.
