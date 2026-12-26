# Does an ask wait behind the fill's stream headers?

Asked 2026-12-24, when the test of §Asks first's claim (`an_ask_finishes_ahead_of_the_fill_queued_before_it`) failed at its
bound in full-suite runs and passed alone. Researched and fixed 2026-12-25. Labels: **source**, **derived**, **measured**.

## Sources (read 2026-12-25, the crates as `scripts/patch_crate.sh` pins them)

* wtransport 0.7.2 `src/stream.rs`, `OpeningUniStream::new`: the WebTransport header is written by the future that opens
  the stream, `quic_stream.upgrade(StreamHeader::new_webtransport(session_id)).await`, before the caller holds the stream,
  so `Media::send` can rank it only after its header is queued.
* quinn-proto 0.11.19 `src/connection/streams/mod.rs`, `SendStream::set_priority`: `stream.priority = priority; Ok(())`
  (the queue is not touched).
* quinn-proto 0.11.19 `src/connection/streams/state.rs`, `write_stream_frames`: "Pop the stream of the highest priority
  that currently has pending data", and after writing from it, "If the stream still has pending data, reinsert it,
  possibly with an updated priority value"; with fairness on (quinn's default) it goes behind the streams of its priority.
* wtransport 0.7.2 `src/driver/mod.rs`: `let mut ready_uni_h3_streams = mpsc::channel(4);`, and a slot of it is held
  by each accepted uni stream until its header is read, so its client accepts no stream past four whose headers are
  missing.

**Derived.** Every stream's header is queued at quinn's default, 0, and keeps that place until quinn first sends from it.
An ask opened while fill streams are still waiting for their first packet queues behind all of them: one packet of
each before the ask's first byte, whatever its rank. `docs/client/evidence/exact-frames-as-further-indexes.md` §J1 traced
found the same mechanism under the lab's exact band and judged the release unaffected; it is not.

## Measured before the fix (`claude/exact-own-file` at `5ada02cb4`)

One 4-vCPU cloud container; the test's fixture: 64 frames of 65.5 to 128 KB on loopback through the test's relay,
which drops the server's datagrams for 600 ms while the fill and then the ask for frame 63 are made; `bbr`, a 64 MiB
send window; the client is wtransport's. A scratch print of the ask's place among the 65 frames finished.

| run | the ask's place (0 = first) | runs |
| --- | --- | --- |
| alone | 7 to 12 | 10 |
| in the full `cargo test -p series-server` | 7 to 13 in 17, 17 in 1, 22 to 30 in 12 | 30 |

None of the 30 crossed the test's bound (32), against three of five in the runs that asked this question. **The ask was
never first**: it waited for 7 to 30 fill frames.

**The trace** (one alone run, quinn-proto's `STREAM` trace, every frame the server wrote on a uni stream): before the
ask, the server had written 245 KB on 10 fill streams; between the ask's write and its first byte it wrote one STREAM
frame on each of the other **54** fill streams, 74 KB, none a retransmit. Then the ask went at once, as its rank says.
The wait is the header's place, as derived.

**What a reader pays** (derived, not measured on the product's viewer): an ask waits for one packet of each fill stream
open and not yet begun, up to the streams the client allows open (100 for a quinn client); 74 KB is about 33 ms at
18 Mbit/s. The same order gives every open fill stream one packet before frame 0's rest.

## The fix (2026-12-25)

`patches/quinn-proto-0.11.19-requeue-on-priority.patch`: `set_priority` on a stream already queued moves it to its new
rank, behind the streams queued there. Nothing else in the server changes; the header still goes at 0, and is moved
when `Media::send` ranks the stream. The lab's exact band no longer needs to sit under 0 for this reason (not changed
here).

**The test.** `an_ask_finishes_ahead_of_the_fill_queued_before_it` read the order on wtransport's client. With the fix
the ask is sent first, and that client still finishes it about 60th of 65: it cannot accept the ask's stream until 60
fill streams' headers have come (`channel(4)` above), and in rank order they come one frame after another. The order
it measured was the client's; it is replaced by
`a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank`, on a quinn client that accepts every stream at once:
48 fill streams and then an ask, each a 3-byte header, then its rank, then 64 KB, queued while the server's datagrams
are dropped; when the ask has ended, how many fill streams hold a byte.

| build | fill streams with a byte when the ask ended (of 48) | runs |
| --- | --- | --- |
| the patch left out (the mutation) | 38 to 40, the test red | 3, alone |
| the fix, alone | 1 to 3 | 5 |
| the fix, in the full `cargo test -p series-server` | 1 in 29, 2 in 1 | 30 |

In one of those 30 runs another test failed, `a_goodbye_right_after_the_asks_still_gets_every_frame`: a known one
(wtransport's client drops streams it has not handed on when the session closes), fixed by `574c88dc9` on another branch,
not in this one's base.

**Not measured:** the ask's wait on the product's viewer (Chromium's client accepts streams its own way: not read here),
and the fill's time under strict rank order. The raw rows: `claude/work-ledger:docs/queue/ASK-AHEAD-TEST-TIMING/`.
