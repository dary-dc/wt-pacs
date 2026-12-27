# RELAY-FORWARD-AS-READ-REVIEW: findings (2026-12-27)

Blind review of `claude/relay-forward-as-read` `1f27e25e1` (PR 1017, into `claude/relay-first-picture`) against its brief
and plan. The reviewer wrote neither the change nor its study.

## Checked, no finding

* **Tests rerun** (*measured*, this container, `cargo test -p loopback-relay`): 3 of 3 pass at `1f27e25e1`.
* **Mutants redone.** The whole envelope read before the socket is taken fails both new tests (the first's page never
  gets a message while the server holds the rest; 5 s timeout). The socket taken per message fails
  `two_streams_envelopes_never_interleave_on_the_page` alone. As the Result states.
* **Protocol before the run.** `49144fc2d` committed 18:23:16 UTC; run 51989314751 started 18:23:28 at `fb13e22ac`, run
  51991858629 18:44:34 at `2931c4b34` (`gh api .../actions/runs/<id>`), both success.
* **Rows recompute** (`run-51991858629/first-picture.jsonl`): tail 8, 13, 4, 12 ms; `dial` to last byte (a) − (b) −36,
  −139, −108, +177 ms, mean −26.5; first picture (a) − (b) +517, −603, +144, −98 ms. All as §Rerun 2. 8 of 8 counted;
  `order` alternates own/relay by round, one job, one emulator, so the arms are interleaved on one machine.
* **Workflow** per §Rules *CI machines*: push to its own branch only, `contents: read`, no secret, actions pinned by commit.
* **Nothing outside the brief**: the diff is the relay crate, its lock entries, the job, the evidence file, its rows and
  the line doc. The comment budget's one file over is `lab/viewer-shell/serve.sh`, over on the parent too.

## B1 (blocker): an ask that lands while a fill is mid-envelope now waits for the fill's last byte

**Order before and after** (*measured*, behaviour only, loopback in this container; `probe.rs` here, appended to the
crate's tests on each tree): the server opens stream one (frame 0, 200 000 bytes), sends its head and 1000 bytes, opens
stream two (frame 1, 50 000 bytes) and sends it whole, then after 1 s the rest of stream one.

| tree | what the page gets first |
|---|---|
| parent `claude/relay-first-picture` `471d87fbf` (whole read, then the socket) | frame 1, the stream that ended first |
| this change `1f27e25e1` | frame 0 whole, then frame 1, about 1 s later |

The change's own test `two_streams_envelopes_never_interleave_on_the_page` asserts the second order as the intended one.

**Why it matters** (*theory*, sourced). The server ranks every ask above every fill: `server/src/transport/link.rs`
`take_ask_priority`, "Above every fill's rank (≤ 0), earlier asks above later ones", and `docs/WIRE.md` §The WebSocket
mapping, media streams over QUIC: "one uni a frame, asks ranked first". A reader's jump during a fill is an ask during a
fill: quinn sends the ask's frame first, the relay has it whole, and it waits on the page's socket for the rest of the
fill frame, which the server sends only after it. The added wait to that ask is the fill's remaining bytes at the link's
rate: up to one fill frame's wire time, a mean of half (*derived*, assuming jumps uniform over a fill). For `dbts_a1`
(1.21 MB frames) that is up to about 80 ms at the rate rerun 2's runner filled (56 frames in 4.3 to 5.1 s, *derived*),
and up to about 0.5 s at 20 Mbit/s (*theory*), on every jump during a fill, against 25 to 46 ms saved once per opening.
The parent relay and the direct page keep the server's order here. The evidence's *Limit, theory* paragraph names only
the credit stall of the waiting stream, not this wait.

**Not reachable today, checked:** a stream reset mid-envelope would leave the page a cut envelope (the head already sent),
but the server never resets a frame's stream outside its tests (`git grep reset\( server/src`), only the peer stops one.

## m1 (minor): a FoD message now waits behind the rest of an envelope on the wire

`server_fod` takes the same lock, so a FoD message (a refusal, a reply) that lands while a frame is mid-envelope goes
after that frame's last byte arrives, not after its last byte was read. Same cause as B1; the fix row's form decides it.

## Fix rows

RELAY-ASK-BEHIND-FILL-FIX and its review, appended to `docs/queue-measure-2026-12-22.md`.
