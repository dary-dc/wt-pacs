# WINDOW-V1-COMMIT: what stands in front of a new ask

**Question** (`docs/queue-2026-11-30.md` §The WINDOW-V1 rows): when the reader's want changes, how much already-sent
data stands in front of the new ask, and what bounds it? Split the wait into the server's send buffer, QUIC's flight,
the link's own queue and the client's reorder; say which of a stream's rank, a send cap, a paced keep part, a smaller
run or an ended run touches each, and by how much on each profile; explain the slower fill after a jump; rank the
levers.

*Theory and the repository's own rows; nothing built, nothing run. Written 2026-12-02 by a session that wrote none of
the rows it reads. Labels: (S) source quoted, (M) measured here before and cited, (D) derived by arithmetic from (S)
and (M), (T) this note's model, untested, (A) assumed. Code read at `claude/eval-release` `8233112a7` (the shared
stream, what ships) and `claude/release-asks-first` `370d55caa` (a uni stream a frame, asks ranked first, PR 473,
held out of the release).*

**Inputs.** `docs/client/evidence/ask-model.md` §12.1 (window v0's rules), §12.14 (its timing: J1 ×3.51 LTE, ×4.59
LOSS), §12.15; `docs/adr/stream-shape.md` §Asks first on `claude/release-asks-first` and its rows
`lab/asks-first/summary-1202{,-deep,-a6}.txt`; `docs/WIRE.md` §An ask during a fill;
`docs/client/evidence/ask-during-a-fill.md` §What sets the wait and §The ask stream, measured;
`docs/transport/link-conditions.md` §Verdicts item 9; quinn 0.11.11 and quinn-proto 0.11.18 (the release's
`Cargo.lock`), read from the published crates.

## 1 · The answer

**An ask waits behind every byte that will reach the link before its own first byte.** On the shared stream (the
release) that is the fill or keep run already written to quinn, bounded by the smallest of Chromium's 6 MiB stream
credit, quinn's 10 MB send window and the run's remainder; window v0 bounds it further to one group, ~3.7 MB of
`dbts_b1`'s view, and that one group is J1's +1.46 s on LTE and +5.5 s on LOSS (§3). With asks ranked first on a
stream a frame, nothing unsent stands in front: only the flight already in the link's queue (0 to 0.8 s on the five
profiles) and one RTT. **The levers rank: (1) the stream's rank, paired with a run that an ask does not end; (2) a send
cap that follows the congestion window, for the shared stream and the fallback; (3) a smaller keep run; (4) a paced keep
part, which alone reaches the link's queue and pays only behind deep FIFOs; (5) the ended run, already in, and under the
rank the cause of the slower fill after a jump.**

## 2 · The wait, split

```
ask → shown  ≈  ½RTT up  +  W/G  +  S/G  +  Q/G  +  ½RTT down  +  F/G  +  C
                 (the ask's message)
   W  the writer: the part of a frame being written to quinn when the ask is read (the planner writes one frame whole)
   S  the server's send buffer: bytes written to quinn, unsent, that quinn will send before the ask's
   Q  the link's queue: bytes already sent, queued at the bottleneck ahead of the ask's first packet
   F  the asked group's own bytes (a view frame needs its group from the keyframe: frame 49 is 48 and 49, ~0.93 MB)
   C  the client: in-order delivery inside a stream, the decode chain from the keyframe, the decoders' queue
   G  the goodput: the line rate on a clean link, less under loss
```

**S, the server's send buffer.** quinn accepts a write while the connection's credit and its send window allow (S):

> `(self.max_data - self.data_sent).min(self.send_window.saturating_sub(self.buffered_data))`
> — quinn-proto 0.11.18 `connection/streams/state.rs`, `write_limit`

and the send window defaults to `8 * STREAM_RWND`, with `STREAM_RWND = 12500 * 1000 / 1000 * 100` = 1.25 MB, so 10 MB
(S, `config/transport.rs`; the release sets none, `server/src/transport/tuning.rs`). Which of those bytes go first is
the streams' priority (S, quinn 0.11.11 `SendStream::set_priority`):

> Every send stream has an initial priority of 0. Locally buffered data from streams with higher priority will be
> transmitted before data from streams with lower priority.

* *Shared stream (the release).* One stream, so S is every byte written before the ask: min(Chromium's 6 MiB stream
  credit, 10 MB, the run's written remainder) less the flight (link-conditions item 9, (D)). The planner ends the run
  on the ask (`WIRE.md` §An ask during a fill), so the unwritten remainder never stands in front.
* *A stream a frame, asks first.* The ask's stream outranks every fill stream (`link.rs` `take_ask_priority`), and a
  lost fill packet's retransmit is queued at its own stream's rank (quinn-proto `push_pending(id, stream.priority)`),
  so **S = 0 for an ask**. The fill streams rank by write order, earlier above later (`fill_priority`), which matters
  for the fill after a jump (§4).

**W, the writer.** The planner awaits each frame's whole write (`write_frame`, `write_all_chunks`). It blocks only when
quinn's write limit is spent: 10 MB written and unacknowledged, or the peer's credit (T). The release's window cells
never reach it (the view's window is ~7.5 MB); a run of the exact series (107 MB) or a long keep part can, and then an
ask waits up to the rest of one fill frame, F_fill ÷ G, before it is even written: 0.63 s for a 0.47 MB frame at 6
Mbit/s (D). `ask-during-a-fill.md` measured an ask stream waiting ~1.2 s more than its flight and guessed this writer
(not measured there either).

**Q, the link's queue.** The bytes the congestion window keeps in flight beyond one bandwidth-delay product sit in
the bottleneck's buffer: Q = min(buffer, cwnd − BDP), at least 0 (T). Nothing written after them can pass them, in
either shape. On the profiles (relay forms of `lab/asks-first/run.mjs`, (S); 1.45 kB a packet (D), from the F cell's
~7.5 MB in 5 187 packets (M)):

| profile | rate, RTT, buffer | BDP | buffer in bytes and time | Q expected (T) |
| --- | --- | --- | --- | --- |
| CLEAN | 90 Mbit/s, 2 ms, 300 pkts | 0.02 MB | 0.43 MB, 39 ms | up to 39 ms (Cubic fills a loss-free FIFO) |
| LTE | 50 Mbit/s, 38 ms, 3 300 pkts, 0.1 % loss | 0.24 MB | 4.8 MB, 0.77 s | **~0**: random loss keeps cwnd near or below the BDP; A's jump, 914 ms, leaves no room for 0.77 s (§3) |
| LOSS | 20 Mbit/s, 40 ms, 200 pkts, 1 % Gilbert-Elliott | 0.10 MB | 0.29 MB, 116 ms | ~0 to 116 ms, loss-bound |
| DEEP103 | 103 Mbit/s, 46 ms, 360 ms | 0.59 MB | 4.6 MB, 360 ms | up to 360 ms |
| DEEP18 | 18 Mbit/s, 46 ms, 800 ms | 0.10 MB | 1.8 MB, 800 ms | up to 800 ms |

**C, the client.** Three parts. (a) On the shared stream a loss ahead of the ask holds the ask's bytes until its
retransmit lands (head-of-line); that time is inside S ÷ G, since G already counts recovery. On a stream of its own
only the ask's own losses count. (b) A view frame decodes only after its group's earlier frames (`decoderFor`'s chain
rule): F is the group up to the frame. (c) Frames that arrived before the ask are decoded first by the decoders'
rings. On CLEAN, where this host is decode-bound, A's jump is 780 ms against ~0.09 s of link terms (D: ½RTT·2 + 0.93
MB ÷ 90 Mbit/s), so ~0.7 s of the jump is the client's (D, not stamped; WINDOW-V1-KEPT-READ stamps that path).

## 3 · The rows read against it

*Each line: measured (M) difference, then the model's term (D).*

* **Asks first against the shared stream, J1** (a jump to frame 49, 300 ms after frame 0 is shown, during the view's
  fill; `summary-1202.txt`, `-deep.txt`): the difference is S ÷ G, what the rank removes.
  * LTE: 1 599 → 914 ms, −0.69 s (M). S of about 4.3 MB at 50 Mbit/s (D); the remainder then, ~7.5 MB less frame 0
    and ~0.3 s of arrivals, is about that (D).
  * LOSS: 9 972 → 1 463 ms, −8.5 s (M). 6 MiB at G ≈ 6.0 Mbit/s is 8.4 s (D; G from the F cell: ~7 MB from first
    picture to fill, 2 286 → 11 667 ms (M)).
  * DEEP18: 3 385 → 2 183 ms, −1.2 s (M); the bound, 6 MiB less the 1.8 MB queued, is 2.0 s (D). Within it; not
    accounted to the byte (where Cubic's window stands at the jump is not in the rows).
  * DEEP103: 835 → 837 ms, a tie (M). At 103 Mbit/s a full window, 5.2 MB, holds the run's ~3 MB remainder (D: 7.5 MB
    less frame 0 less 0.3 s × 103 Mbit/s): **everything is already in flight, so there is nothing for the rank to
    overtake**, and both arms wait the same Q (T).
  * CLEAN: 798 → 780 ms, a tie (M): C dominates (above).
  * A's own jump is the floor the rank leaves: LTE 914 ms ≈ RTT 38 + F 150 + C ~700 ms (D), so Q ≈ 0 on LTE (D);
    LOSS 1 463 ≈ 40 + F at 6 Mbit/s 1 240 + the rest (D); DEEP18 2 183 against 46 + Q 800 + F 410 + C ~700 ≈ 1 960 (D), 0.22 s unaccounted.
* **Window v0's keep part, J1** (a jump to 49 at 0.5 s after the decode part's fill, `ask-model.md` §12.14): P is idle
  by then, V has a keep run on the shared stream. Rule 2 asks one group a run, so S ≤ one group, 3.7–3.8 MB (M:
  §12.14's 0.465 MB frames, 3.79 MB largest group).
  * LOSS: +5.46 s (M) = 4.1 MB at G 6.0 Mbit/s (D): **one group, as rule 2 bounds it**, plus the flight.
  * LTE: +1.46 s (M) = 3.7 MB at ~20 Mbit/s (D), a goodput between §12.3's derived 6–11 Mbit/s and the 50 Mbit/s line.
    Consistent with one group; the rows do not carry the bytes written ahead at the ask, so not shown.
  * CLEAN: ×0.89, a tie (M): one group is 0.33 s at 90 Mbit/s (D), hidden under C.

So **a smaller run already worked as designed**: it cut S from 6 MiB to one group. What was left, one group at a lossy
link's goodput, is still seconds.

## 4 · Why the fill after a jump was slower with asks first

DEEP18, A against P (M, `summary-1202-deep.txt`): the fill after J1 +402 ms (5 672 → 6 074), after J3 +398 ms (7 038 →
7 436); packets +609 and +601, both ×1.06–1.08 with intervals clear of 1; A6 the same packets.

**The mechanism (T).** On the shared stream the frames written before the ask arrive *before* it, in order, so when
the asked frame's envelope head lands the client has every one of them, and it re-issues exactly the unwritten
remainder (`refill: "head"`, `downloader.js` `ask`). With asks first the ask overtakes them: when its head lands, fill
frames written to quinn but not yet arrived are still `wire` records of an ended run, `forgetEnded` drops them, and
the re-issued run asks them again. The server, which never cancels a written stream (`link.rs` has no reset), sends
them twice: once on their old streams, which outrank the new run (earlier write order), and once in the new run.

**The fit (D).** 605 packets × 1.45 kB = 0.88 MB, ÷ 18 Mbit/s = **0.39 s**, against **+0.40 s** measured on both cells.
0.88 MB is ~1.9 of the view's frames. It happens where cwnd is smaller than the run's remainder, so written frames are
unsent when the ask passes them: at 18 Mbit/s behind 800 ms the window is ~1.9 MB (D). At 103 Mbit/s it holds the
remainder (§3), so nothing is overtaken and nothing re-asked: DEEP103's packets +8 (M), and its J1 fill ×1.062 has an
interval spanning 1 [0.98–1.11] on a host that voided 38 of 189 visits there, so it is not read as this mechanism. On LTE
and LOSS the jump's gain (seconds) dwarfs the same re-ask, and the visit ends at the fill, before stale writes drain:
hence A's fewer packets there (M), a truncation, not a saving (T). The 6 MiB cap does not touch it (the count does not
depend on the window), as A6 showed.

**What refutes it.** The server's debug log of each frame written, by stream, during DEEP18 J1 under A: if fewer than
~1.5 frames are written twice, or if the fill's +0.4 s stays with the re-ask turned off (`refill: "none"`, a run that an
ask does not end), the mechanism is wrong.

## 5 · The levers, by component and profile

*"Touches" means the lever changes that term for the ask; the times are the term's size on the profile (D, at the
line rate, or at G ≈ 6 Mbit/s on LOSS), not a prediction of a jump.*

| lever | W writer | S send buffer | Q link queue | C client | cost |
| --- | --- | --- | --- | --- | --- |
| **stream rank** (asks above fill and keep, a stream a frame) | no | **removes it**: CLEAN 0.56 s, LTE 1.0 s, LOSS ~8.4 s, DEEP18 2.0 s, DEEP103 ~0 of 6 MiB; the keep part's group: LTE ~1.5 s, LOSS ~5 s (§3) | no | removes cross-frame head-of-line | the re-ask duplicates (§4): +0.4 s of fill at DEEP18; gone if the ask does not end the run |
| **send cap** (send window = cwnd + M, M two frames; `--send-window-follows-cwnd`, lab) | bounds it (the writer blocks earlier) | bounds it to M ≈ 0.94 MB: LTE 0.15 s, LOSS 1.25 s, DEEP18 0.42 s | no | no | throughput where cwnd lags the link; measured ask ×0.24–1.01 of today, fill +31 to +54 ms at 103 Mbit/s (`ask-during-a-fill.md` QW) |
| 6 MiB cap | no | **nothing on the shared stream**: Chromium's credit is 6 MiB already | no | no | A6: worse in seven cells (M) |
| **smaller keep run** | no | bounds it to the run: one group 3.7 MB → one frame 0.47 MB: LTE −1.3 s, LOSS −4.3 s (D, from §3's goodputs) | no | no | one idle RTT a run, the next at the last one's end (rule 2): a frame's run keeps b ÷ (b + G·RTT) of the rate, CLEAN 95 %, LTE 66 %, LOSS 94 %, DEEP18 82 %, DEEP103 44 % (D); a run of one frame needs groups of one (WINDOW-V1-GROUPS) |
| **paced keep part** (keep sent at ρ·G, ρ < 1) | no | keeps it at about one frame | **the only lever on Q** for keep traffic: empties DEEP103's 0.36 s and DEEP18's 0.8 s; ~0 to gain on LTE and LOSS, whose queue is loss-bound (§2) | no | the keep part takes 1/ρ longer; needs G tracked; a pace above a falling G rebuilds the queue |
| **ended run** (the planner ends a run on an ask: today) | no | already removes the unwritten remainder; touches nothing written | no | no | under the rank, the cause of the re-ask duplicates (§4) |

Nothing on the list touches the RTT, the asked group's own bytes F (WINDOW-V1-GROUPS' question: groups of one make F a
single frame) or the client's decode queue C (WINDOW-V1-KEPT-READ's). Q for the decode part's own fill is the congestion
controller's, next week's link work.

## 6 · Ranked, and what it changes in the design

1. **Rank the ask above every fill and keep byte, and stop ending the run on an ask.** It removes S, the largest term
   on every lossy or slow profile (seconds on LOSS), for the decode part's jumps and the keep part's alike, so rule 2's
   "one group a run" bound is no longer needed for latency. Ending the run is what makes the rank cost fill (§4); with a
   run that an ask does not end, the planner serves the ask and resumes the run behind it (`WIRE.md` §Proposed: one
   queue), the client drops `refill: "head"` and its hold-and-release, and nothing is asked twice. **The ranks need a
   third tier**: today's fill rank is write order, so keep frames written before a jump would outrank the new decode
   part's run, bounded only by quinn's 10 MB send window (1.6 s at 50 Mbit/s, 13 s at 6, D). So: ask > decode part >
   keep part, which is a wire change (the server must know a keep run from a decode run). Resetting stale streams is
   not the simpler shape: the server finishes each stream as soon as it is written, and quinn says of `reset()` (S):
   "If an attempt has already been made to finish the stream, the peer may still receive all written data."
2. **A send cap following cwnd** (cwnd + two frames), where the rank cannot act: the WebSocket fallback has no stream
   rank, and its TCP buffer plays S (`ask-during-a-fill.md`; not measured). It bounds S, not Q.
3. **A smaller keep run**, if the rank is not taken: one frame a run cuts the keep part's S by ~3.2 MB (LTE −1.3 s,
   LOSS −4.3 s, D) at an idle RTT a run (the keep part's rate 44–95 %); with whole groups (rule 1) it needs groups of one.
4. **A paced keep part**, only for deep FIFOs (DEEP103 0.36 s, DEEP18 0.8 s of Q); nothing to gain on LTE and LOSS, and it
   slows the keep part. Not before the profiles show deep buffers on the target links (LINK-PROFILES-MAP's question).
5. **The ended run**: already in; no further gain, and dropped under 1.

**In the design** (`ask-model.md` §12): rule 2's bound becomes Q, the link's queue, instead of a group; the keep part's
J1 cost on LTE and LOSS is predicted to vanish (V ÷ P within the tolerance on J1, T) and to remain behind deep FIFOs
(up to 0.36 and 0.8 s, T); the asks-during-a-fill client path (`refill`, `asksInFlight`) goes. This is §12.15's own
"next week's first v0 cell", now with its mechanism.

**What would refute it.** (a) The rank alone (asks first, the run still ended) timed with v0 on J1: if V ÷ P stays above
the tolerance on LTE or LOSS, something other than S holds the keep part's jump. (b) The relay's queue depth at the
jump on LTE: if near its 4.8 MB, Q ≈ 0 there is wrong and the rank leaves ~0.77 s. (c) The server's `ask written` debug
line (`link.rs` logs `cwnd` at each ask) on DEEP103: if cwnd is under the run's remainder at the jump, §3's "all in flight"
reading is wrong. (d) §4's refutation.

## 7 · Fixtures and limits

Every number here is a reading of rows taken on `dbts_b1-q8-g8` (50 frames 2560 × 3328, ~0.47 MB a view frame, groups
of 8; 23.2 MB) and `dbts_c1-q8-g8-cut`, through the userspace relay's five forms on one 4-vCPU cloud container,
headless Chromium, software decode, decode-bound on CLEAN; DEEP103 at the relay's edge (38 of 189 visits void). One
DBT volume carries the asks-first rows; no ultrasound clip (small frames, where a run holds many frames and S fills
with more of them), no exact series jump, no phone, no real link, no Firefox or Safari, no WebSocket timing. Goodputs on
LTE and LOSS are derived from fill times, not read from the wire. The window, the bytes written ahead and cwnd at each
ask are not in the rows: §3's byte counts are fits, not observations.

## 8 · In plain words

When you jump to another slice while the viewer is still downloading, your request waits behind whatever the server
has already handed to the network. There are three places those bytes can be: in the server's own outbox, on the way
in the network's queues, and already arrived but not yet decoded. Today one ordered pipe carries everything, so a jump
waits behind the whole outbox, up to 6 MiB: a second on the mobile profile, eight on the lossy one. The download-ahead
experiment (window v0) already capped the outbox at one group of eight slices, but on a lossy link that group is still
five seconds, which is why it failed its test. Giving each slice its own pipe and putting your request first empties
the outbox for you: the measured jumps came two to seven times faster. What it cannot skip is what is already in the
network's queue, which on these profiles is next to nothing except on links with very deep router buffers (up to 0.8
s). Its one measured cost, a slower rest-of-download after a jump on one deep-buffer link, is explained here: the viewer
asked again for two slices that were already on their way, and the server sent them twice; 0.88 MB at 18 Mbit/s is
0.39 s, the slowdown measured. Letting the download carry on behind your request, instead of stopping and restarting it,
removes that. So the order of fixes is: your request first, the download kept running behind it with download-ahead
traffic below everything else; a cap on the outbox for the fallback connection; smaller download-ahead steps only if
the first is not taken; and pacing only if real links turn out to have deep buffers.
