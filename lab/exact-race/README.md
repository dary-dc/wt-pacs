# Option C in the lab: one session, the exact frame ranked first

Queue row EXACT-RACE-C (`claude/work-ledger:docs/queue-2026-11-30.md`): option C of
`claude/work-ledger:docs/queue/EXACT-PATH-OPTIONS/page.md`, built in the lab, held against its own floor stage by stage.
Branch `claude/exact-race`, from `claude/exact-levers` at `2e5918039`, whose runner, stamps and levers it reuses.
**The product is untouched**: no file under `server/`, `client/` or `common/` changes; EXACT-RACE-RUN races it against
A at its best by the page's protocol (§6).

## What it is

```
                         one QUIC connection, one congestion window
 page ─ view downloader (owner) ══ WebTransport ══ relay ── view series' server (4433)  ┐ loopback,
        exact downloader (guest) ─┘ BroadcastChannel  │  └─ exact series' server (4434) ┘ scripts/demo-pair.sh
                                                      └ exact media streams at a quinn priority above the view's
```

| part | what it does | where |
| --- | --- | --- |
| **relay** | the one peer the page dials. At a session's accept it dials both product servers (the view's with the session's query, so the opening fill rides through); each control stream the page opens is joined to a new control stream on the server its first byte names (0 the view, 1 the exact); each media stream a server opens is relayed on a page stream that starts with that byte, the exact one at `--exact-rank` (1; 0 is C unranked) above the view's 0. Its browser-facing connection takes `series-server`'s own tuning flags and defaults | `src/main.rs`, `one-session-relay` |
| **session module** | served in place of `client/transport/ts/dist/session.js` (the runner's route). The view downloader's session owns the WebTransport, reads the view's streams itself and opens the exact control stream when the guest first asks; the exact downloader's session is its guest, the FoD messages one way and the exact stream's bytes the other over a `BroadcastChannel` (a copy each chunk). A dial whose URL query holds `one=exact` is the guest | `one-session.ts`, `dist/session.js` by `build.sh` |
| **runner** | `lab/exact-levers/run.mjs`, its C arms: `C`, `Cunranked`, `Cpause`, `CwarmTile`, `Call`; the pair started as for A, then the relay, then both transport files pointed at it | `lab/exact-levers/run.mjs` |

What a product C would be and this is not: the series named inside the product's wire and one server session holding
both stores (here the relay holds two server sessions); the guest's hop (one worker would hold both series). The
relay's hop to the servers is loopback, outside the shaped link; its cost is a stage of its own (§Floors).

```bash
PATH=$PWD/lab/av1/.venv/bin:$PATH scripts/demo-series.sh OUT dbts_b1
lab/av1/.venv/bin/python lab/exact-levers/warm.py ingest/.build lab/av1/data/dbts_b1 lab/exact-levers/warm
cargo build --release -p series-server && lab/exact-race/build.sh
node lab/exact-levers/run.mjs OUT dbts_b1-q8-g1 --arms base,C,Cunranked --rounds 10 \
  --link "--rate-kbit 18000 --delay-ms 23 --queue-ms 20" --out rows.jsonl
node lab/exact-levers/summary.mjs rows.jsonl
```

## Floors, written before the rows (2026-12-06)

The wire stage, from the downloader's ask to the exact frame's last byte, s (**derived**, `floors.py 2148202 6574218
1878348`, the model and the procedure of `lab/exact-levers/README.md`: one exact frame of 2 148 202 B, a jump's backlog
of 14 view frames, 1 878 348 B of four asks on the wire at the press). C at rest rides the window the view's download
grew (the product's controller restarts slow start only on a loss that closes a silence, `server/src/transport/restart.rs`,
not after idle); during a download, ranked, the bytes in flight stand in front, at most the link's rate times the loaded
round trip; unranked, it shares the link half and half with the backlog, its window grown.

| Mbit/s | RTT ms | queue ms | A rest, first | A during, first | A during, paused | C rest | C during, ranked | C during, unranked |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 | 46 | 20 | 1.10 | 2.11 | 1.98 | 1.00 | 1.02 | 1.98 |
| 18 | 46 | 800 | 1.10 | 7.61 | 7.61 | 1.00 | 1.80 | 3.38 |
| 18 | 46 | 0 | 1.10 | 2.02 | 1.89 | 1.00 | 1.00 | 1.98 |

The 800 ms row's C figures charge every round the full queue, which the view's flow keeps occupied (EXACT-LEVERS'
finding), so 1.80 s is C's floor there with the queue held full; with it empty, the 0 ms row. Two stages C adds and A
does not have, each with its floor: **the relay's hop** (a frame's bytes from the server to the relay on loopback, then
on; ~0, a copy-free hand-over of quinn's chunks) and **the guest's hop** (each chunk of the exact stream copied between
two workers by `BroadcastChannel`, ~1 ms for 2.15 MB, theory). The decode and paint stages are A's (same decoder, same
page).

## Predictions, written before the rows (2026-12-06)

* **During a download, 18 Mbit/s, 20 ms queue**, press 1: C ranked's wire 1.0–1.5 s (its floor 1.02 s, the rule's
  1.5 times), against A's base 3.19 s measured (EXACT-LEVERS): about −2 s. C unranked ~2 s, its floor 1.98 s: still under
  A, as the page's §1 says, because it needs no slow start. Press 2 the same (C's window is never cold).
* **800 ms queue**: C ranked 1.8–2.0 s against A's base 4.27 s and A paused 2.00 s; the pause adds nothing to C ranked
  (the queued view bytes are on the wire already; the unsent ones wait behind the rank anyway).
* **At rest**: C's first press ~1.0 s against A's 1.22 s (no slow start); the second press the same as A's (~1.0 s).
* **The view's refill** ends about where A's base does: the link carries the same bytes either way, and the exact frame
  takes F / R, ~0.95 s of it, in both. **Loopback**: C is the relay's and the guest's copies slower, under 20 ms on a
  press; the initial fill within its spread or a few per cent slower (the relay forwards 17 MB on the same four cores).
* **The first picture**: the relay dials both servers before it accepts the page's session, two loopback handshakes,
  under 10 ms later.

What would show the build at fault rather than C (the protocol's rule): a stage over 1.5 times its floor that the rows
do not explain, as the ask stream of 2026-10-22 was (2.25 s against 1.02 s).

## Fixtures and limits

One exact series (`dbts_b1`, 50 frames, 2560 × 3328 at 10 of 16 bits, one public dataset) and its view at Q 8, G 1.
One 4-core cloud container, headless Chromium, the servers, the relay and the browser on one host; the link is a userspace
relay (`docs/rig-limits.md` §3). No phone, no loss cell, no ultrasound clip; one view series a page.
