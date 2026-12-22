# What does a cut cost the frame in flight, and would resuming it by offset save it?

A cut in a download loses the frame in flight: the client re-dials and asks it again, and `request_frame` names a
frame, not an offset ([`../../WIRE.md`](../../WIRE.md) §FoD messages), so its whole bytes are sent again, the part
already received included.

## The decision

*Decides:* whether to design the continuation of a half-received frame — a re-ask that names the bytes already held,
so the server sends only the rest.

*Rule, fixed by the queue's brief before this page (2026-12-22):* resuming by offset is worth a design only if it
would save a **median of more than 100 ms** on a frame size the product really serves; otherwise the candidate is
closed.

* **Saves > 100 ms (median) in a cell on a served size:** the candidate goes to *Open* in [`../design.md`](../design.md)
  with that cell's link and size as its scope, for a design (wire change, server, client).
* **Saves ≤ 100 ms in every cell on every served size:** the candidate is closed, with this page as its evidence.

**Frame sizes the product serves** (*sources*, the repository's own): `pt15_cptac` 31 kB a frame
([`../../client/evidence/spanning-small-gaps-in-the-misses.md`](../../client/evidence/spanning-small-gaps-in-the-misses.md)),
`us_liver` 257 kB, `dbt12_ea1141` 499 kB (same page), `dbts_b1` 2.15 MB ([`stacks.md`](stacks.md)). The three sizes
here — 30 000, 262 144 and 1 000 000 B — sit inside that range.

## Protocol (pre-registered 2026-12-22, by the session that runs it)

**What runs.** The client and server as they are on `claude/release-v0` (`aa8e4958e`), no product change:
headless Chromium, the product's downloader in its worker (`decode: false`), `series-server` release build.
The lab tool [`lab/fill-cut/`](../../../lab/fill-cut/README.md) adds only an observer in the worker that
timestamps every read of a media stream and the session it belongs to.

**The link.** `lab/scripts/link_impair.py`'s UDP relay, each direction: rate 10 or 50 Mbit/s, one-way delay
half of a round trip of 40 or 80 ms, a tail-drop queue of one round trip at the rate (`--queue-ms` = RTT),
`--self-timing`. Four cells: 10M-40, 10M-80, 50M-40, 50M-80. *Not namespaces:* the brief asked for network
namespaces, and this container's kernel has no `netem` (`tc qdisc add … netem` answers "Specified qdisc kind is
unknown"), so no delay can be set there; the relay is the repository's own link and its `cut` is the cut the
session-survival work already uses.

**One try.** A fresh browser context dials through a fresh relay, asks frame 0 (1 000 000 B, so the session is past
its first flight), then asks the measured frame. When the measured frame's reads pass a seeded fraction `u` of its
wire bytes (its bytes + the 8-byte envelope head), the page tells the relay to `cut`: the client's port is
blackholed for good and a session from a new port is not — nothing tells the client. The client as it is notices by
its stall (3 s), re-dials and asks the frame again.

**Arms and order.** Arms = 4 cells × 3 sizes. **15 rounds**; each round runs every arm once in an order shuffled by
`random.Random(20261222)`; `u` is drawn uniform on [0.1, 0.9] from the same generator (`lab/fill-cut/plan.py`). There
is one variant (the client as it is): the resumed transfer is a counterfactual derived from the same try, below.

**Measured per try** (unix ms on the page's and the worker's shared clock):

* `receivedBeforeCut` (`r`): bytes read on the cut session for the measured frame — the bytes **received twice**.
* `redialToFrameMs`: from the re-dial (the `WebTransport` constructor's call) to the frame whole in the page.
* `redialToWholeReadMs`: from the re-dial to the read that completes the frame's wire bytes on the new session.

**Derived per try.** `redialToRestReadMs`: from the re-dial to the read at which the new session's cumulative bytes
first reach `wire − r`. A resume by offset would send exactly those bytes on the same fresh session from the same
moment, so it would be whole then; **`savedMs` = `redialToWholeReadMs − redialToRestReadMs`**. This assumes the
server's pacing and the link's losses depend on the byte position in a fresh session, not on which bytes they are,
and ignores the few bytes an offset would add to the ask.

**Voids.** A try is void when the relay's self-timing says `VOID` (p99 lateness over 1 ms: the host, not the link),
when the frame was whole before the cut landed (`r` ≥ wire bytes), or when no re-dial or no frame follows (90 s).
Voids are counted and reported per arm, not rerun.

**Reported per arm:** median and [min … max] of `savedMs`, `r`, `redialToFrameMs`; the void count.

**Verdict:** the rule above on the per-arm medians of `savedMs`.

### Predictions (*theory*, before any counted run)

`network-change.md` §4 (on `claude/network-change-theory`) puts the saving at `X(F) − X(f)`: the time to deliver the
whole frame from a fresh window against the rest. With a 12 000 B initial window doubling each round trip and each
round capped at the link's rate × RTT, at the median cut (`r` = F/2):

| cell | 30 000 B | 262 144 B | 1 000 000 B |
| --- | --- | --- | --- |
| 10M-40 | ~0 ms | ~105 ms | ~400 ms |
| 10M-80 | ~0 ms | ~65 ms | ~400 ms |
| 50M-40 | ~0 ms | ~40 ms | ~80 ms |
| 50M-80 | ~0 ms | ~80 ms | ~40 ms |

Where the rate binds the saving is `r` / rate (500 kB at 10 Mbit/s = 400 ms); where slow start binds it is at most a
round trip or two, since the first half of a fresh transfer is the cheap half (§4: "Slow start makes the second half
cost almost as much as the whole"). Predicted verdict: **over 100 ms only on ~1 MB frames at 10 Mbit/s**, the 262 kB
frame at 10M-40 on the line. *Refuted* if a 30 kB arm's median exceeds 100 ms, or if the 1 MB arms at 10 Mbit/s fall
below 100 ms.

**Where the host saturates.** The relay is single-threaded Python on a 4-core container; `--self-timing` voids a
try where it fell behind. Nothing is claimed above 50 Mbit/s.

**A run stopped and voided, 2026-12-22, before any result was read.** The first counted run (started 00:39 UTC) was
stopped after 53 of 180 tries: in 2 of them the frame was whole in the page but the new session's reads summed to less
than its wire bytes, because the page stopped collecting the worker's reads when the frame arrived and the last reads
can reach it later. The page now collects for 300 ms after the frame, and a frame whole before the cut is voided as
that and not as "no frame". The run starts again from its first try, same seed, nothing else changed; the stopped
run's rows are kept, void, beside the counted ones.
