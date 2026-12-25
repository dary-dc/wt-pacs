# SERVER-WRITE-AHEAD-MODEL-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/server-write-ahead` at `e8c5036e5` (PR 904, into
`claude/list-bounded`), 2026-12-25. The page is theory only, and this review is too, except for one quinn-proto unit test (B1).
Sources: quinn-proto 0.11.19 and quinn 0.11.11 as patched, unpacked by `scripts/patch_crate.sh <crate> DIR`, and
wtransport 0.7.2 as patched with wtransport-proto 0.7.2 (crates.io). The server and the client were read at `e8c5036e5`.

## What holds (read)

* Every quinn statement in §1 matches the source: `write_stream_frames` pops the highest-priority pending stream for
  each STREAM frame and re-pushes it at `stream.priority` (`send_fairness` defaults to `true` and the server leaves it).
  `reset` returns `stream.pending.buffered()` (unacknowledged plus unsent) to the window and queues RESET_STREAM. A reset
  stream is skipped ("should not generate STREAM frames"), and its lost ranges are dropped (`retransmit` returns on
  `is_reset`). `set_priority` writes `stream.priority` only. `send_window` is `8 * STREAM_RWND` = 10 MB. The initial
  window is 14 720 clamped to 12 000. The docs.rs quote is verbatim.
* The page's reading of the code holds too: `take_ask_priority` gives `i32::MAX − n`, `Media::send` awaits
  `write_all_chunks`, `steps` reads the next ask only after `serve` returns, and `in_hand` is FIFO. In the page,
  `serveWant` slices `askDepth() − owed` and `pumpFramedStream`'s catch leaves the waiter armed.
* `lab/write-ahead/table.py` reproduces every cell of §4. The comment budget passes; `docs/lines/transport.md` is
  12 287 B (limit 12 288). The ADR quotes exist. Only files in the brief changed.

## B1 (blocker): a new stream's rank does not reach quinn's queue, so the jump's rank does not take effect

wtransport writes the WebTransport stream header (`OpeningUniStream` → `upgrade_async` → `write_async`) **before**
`Media::send` calls `set_priority`. quinn-proto's `write` pushes the stream onto the pending heap at its priority at
that moment, which is 0 ("Every send stream has an initial priority of 0", quinn 0.11.11 `send_stream.rs`). The frame's
own write then finds the stream already pending and pushes nothing. The entry stays at 0 until it is popped, and it
is popped only once no stream above 0 has bytes pending. quinn's doc comment says so in the sentence after the one the
page quotes: "Changing the priority of a stream with pending data may only take effect after that data has been
transmitted."

**Measured** (a unit test added to quinn-proto 0.11.19 as patched, `streams/state.rs`, kept as
`header_before_priority.rs` here). An old stream at priority 5 has 5 000 B unsent. A new stream at priority 10 writes a
2 B head and then 5 000 B. Head written before `set_priority(10)`: the first STREAM frame comes from the old stream.
`set_priority(10)` called first: it comes from the new stream.

Effect. Today's ranks are unaffected: asks are served in arrival order anyway, and a fill's streams fall to ≤ 0 after
one packet. But (b), (c) and the trial's arms R and LR, as the page and `list-with-a-bound.md` §5 specify them (rank
above every begun frame, "`set_priority` at a stream's open only"), would put the newest want's frame **behind every
paused frame ranked above 0**. Then (c) comes close to L at a jump: r150 2.15 MB, 1.01 → about 1.44 s (+ f·Tf, derived; L 1.59). (b)
waits behind all the paused bytes. The answer's first claim ("a new want's frame given a rank above everything begun is
sent after the bytes already in flight and nothing else", §§ answer, 1, 3, 9, 10 and the drawing) holds only if the rank
is in the heap before the stream's first byte. As built today, it is not.

Fix: the simplest form that gives the order. Either every begun frame ranks ≤ 0, newest want highest, so the header's
0-entry is above all, is popped once and is re-pushed at its own rank. Or a patch to wtransport's open that sets the
priority before the header (the server already patches wtransport). Name what each costs (a 0-entry per new stream
sends one packet ahead of the head: up to cwnd ÷ F + 2 packets), and correct the page and the trial's *Build needed* in
place. Also say what happens to a frame the new want still wants that was begun under the old rank, since a raise does
not take effect. Fix row appended: SERVER-WRITE-AHEAD-MODEL-FIX and its review.

## Three links the page did not choose (derived, `table.py`'s `cells`, f = 0.5; ms)

| link (`link-conditions.md`) | frame | D | A | L | (b) | (c) |
| --- | --- | --- | --- | --- | --- | --- |
| cellular p90 rate, p90 loaded RTT (309 Mbit/s, 52 ms, queue 1.83 s) | 20 kB / 250 kB / 2.15 MB | 16 / 16 / 16 | 1 883 / 1 892 / 1 965 | 1 883 / 1 898 / **2 021** | 1 883 / 1 888 / **2 625** | 1 883 / 1 888 / 1 938 |
| 5G mmWave, stationary (1 467 Mbit/s, 56 ms, queue 0) | same | 16 / 16 / 6 | 56 / 58 / 76 | 56 / 59 / **85** | 56 / 57 / **95** | 56 / 57 / 68 |
| one TCP stream, low quartile (7 Mbit/s, 32 ms, queue 0) | same | 4 / 4 / 4 | 103 / 1 286 / 11 057 | 89 / 493 / 3 750 | 55 / 318 / 3 346 | 55 / 318 / 2 489 |

In the model, (c) is nowhere worse on these links either. L is worse than what ships at 2.15 MB on mmWave (+12 %) and
cellular p90 (+3 %), and (b) at +25 % and +34 %: cells of the kind §4 already names, on two more links. Two limits of
the model these links expose: m1 and m3.

## Minors (no fix row of their own; for the row that gathers minors)

* **m1.** §4's queue term is a single connection's, but `rate × RTT_e` can exceed quinn's 10 MB window. On cellular
  p50 it is exactly 10 MB; on the p90 link above it is 72.7 MB; on mmWave the idle BDP alone is 10.3 MB. One session
  cannot fill such a queue, so those cells assume other traffic fills it. Say so in the scope.
* **m2.** §1: "3.54 ≈ 0.15 + (f + 3) Tf + Tf with f ≈ 0.1" does not compute. At f = 0.1 it gives 3.68 s, and even
  f = 0 gives 3.59 s. The measured 3.54 is just below the formula's range. §4's A at r150 2.15 MB (3 870, f = 0.5) is
  9 % above the one measured cell it can be checked against.
* **m3.** §5 counts the wakes only up to 300 Mbit/s. On mmWave, 20 kB frames are 9 169 a second per session, each a
  write plus about one timer wake under (c), and the newest want's open streams number up to cwnd ÷ F + 2 ≈ 500 against
  the browser's stream credit (not read). Unmeasured; name it.
* **m4.** Brief item 4 asked for frames up to 2.5 MB: the table stops at 2.15 MB. The idle share is given for A only,
  and bytes sent for each byte needed only at 2.15 MB.
* **m5.** The row's Result says "a reset gives back a stream's unsent bytes". quinn gives back `buffered()`: the
  unacknowledged bytes as well as the unsent ones. The page's §1 has it right.

## Verdict

Not ready to merge. B1 changes the design's central mechanism and the trial's build: the fix rows are appended. The
page's other readings of quinn and of our code hold at the patched versions. Theory, apart from B1's unit test; scope:
the page's own, plus three links run through its arithmetic.
