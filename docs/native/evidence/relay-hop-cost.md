# Does a page relayed through a native part lose time against the page's own session?

*Protocol written 2026-12-22 by one session, before any counted run, and pushed first (its commit is cited in §Results).
Theory on file: [`local-link-cost.md`](https://github.com/dary-dc/wt-pacs/blob/claude/release-studies/docs/native/evidence/local-link-cost.md)
(on `claude/release-studies`, PR 597), which predicts that no local link binds on the measured network.*

## The decision

Candidate A of [`candidate-discovery.md`](https://github.com/dary-dc/wt-pacs/blob/claude/release-studies/docs/native/evidence/candidate-discovery.md)
puts the page in an app and its frames through a native network part on the same device. Its first local link is a
loopback WebSocket: the native part holds the server session and the page reads the server's WebSocket mapping from it
(`local-link-cost.md` §The answer). This asks whether that hop costs the download anything against the page holding
its own WebTransport session.

| outcome | what it leads to |
| --- | --- |
| **ties** on every cell the host can carry | the hop is not a reason against candidate A on a desktop CPU; the loopback WebSocket stays first; what is left is a phone's CPU (§Limits) |
| **loses** on a cell | the cost is the hop or the page's WebSocket path; candidate A's link must cut it before it is built (envelopes relayed as they arrive, or another link), and the cell names the regime |
| **undecided** | more rounds on that cell, nothing else changed |

## The arms

* **wt** — the product's downloader in headless Chromium, its own WebTransport session to the server.
* **ws** — the same downloader and page, its WebSocket transport (`client/transport/ts/ws-session.ts`) dialling
  `ws://127.0.0.1` on the relay; the relay holds one raw QUIC session (`docs/WIRE.md` §The raw QUIC mapping) to the
  server per page, opened when the page's WebSocket arrives.

The relay, `lab/relay-hop/`, is the simplest that could work: it copies FoD messages both ways unparsed, reads each
media stream's envelopes whole and writes each as 64 KiB binary messages (the server's own split), and caches
nothing. An envelope is forwarded only once whole, so a frame's last bytes reach the page one loopback copy of the frame
later than they reach the relay (theory: under a millisecond for 256 KiB here). Its receive windows are the native
client's, which are Chromium's.

Both arms dial the server through one `lab/scripts/link_impair.py --udp` link: the same rate both ways, the one-way
delay each way, iid loss each way, a tail-drop queue of twice the one-way delay at the rate, `--self-timing` on. The
server is the release's `series-server`, BBR (its default), `--raw-quic`; the opening ask is not used by either arm.

## The fixture and the loads

A seeded, incompressible series of 128 frames of 262 144 B (33.5 MB): `local-link-cost.md` §1's frame and, within
2 %, its 34 MB fill. Each **round** runs both arms in the order `lab/order.mjs` gives (a Williams square: each arm
first in half the rounds), each arm as two page loads in fresh browser contexts:

* **fill**: connect, then `want` the whole series; *fill* is from the `want` to the last frame, *first frame* from
  navigation to the first frame delivered.
* **asks**: connect, then 20 asks one at a time, 100 ms apart, of frames in a seeded order the round shares between
  the arms; an ask is from `requestFrame` to its bytes. The round's figure for an arm is its median ask.

Each load checks its bytes: a sum of per-frame checksums that must be equal across the arms of a round.

**Cells**: 50 and 200 Mbit/s, 20 ms each way (a 40 ms round trip), loss 0 and 1 %. 20 rounds a cell. Run:
`lab/relay-hop/run.sh OUT_DIR 20`, summarised by `lab/relay-hop/summarize.py OUT_DIR/rows.jsonl`.

## The rule, fixed before the runs (the brief's)

Per round, the fill ratio *ws / wt* and the ask difference *ws − wt* (medians of the round's 20). Over a cell's rounds,
the median of each and its distribution-free 95 % interval (order statistics of the binomial, 6th to 15th of 20).

* The relay **loses** a cell if the fill ratio's interval lies wholly above 1.05, or the ask difference's wholly
  above +10 ms ("beyond the pairs' 95 % interval": the brief's rule, read so).
* It **ties** a cell if both intervals lie wholly below those bounds.
* Otherwise the cell is **undecided**.
* First frame is reported with its interval; the rule does not judge it.
* A cell whose link reports `VOID` (its `--self-timing` p99 over 1 ms late) is past what this host carries: reported,
  given no verdict.

## Predictions (theory)

* **Fill: ties on every cell.** `local-link-cost.md` §3 puts the loopback WebSocket's work at most 12 % of a frame's
  wire time at a phone's slow end and binding only above about 1.1 Gbit/s; a desktop core is faster than that band.
  Refuted by a loss on any cell the host carries.
* **Asks: ties.** One extra loopback copy of a 256 KiB frame and a hop between processes, well under 10 ms (§3's band,
  0.1–7 ms a frame on a phone). Refuted by a loss.
* **First frame: ws earlier**, by about a round trip: the relay's raw QUIC session opens in one round trip with no
  HTTP/3 CONNECT after it (`docs/WIRE.md` §The raw QUIC mapping), and the loopback WebSocket's open costs nothing
  comparable. Not judged.

**Disclosed before the runs:** one pilot round on 50 Mbit 0 % and one on 200 Mbit 1 % while building the tools, not
counted. At 200 Mbit 1 % the link reported `VOID` (p99 1.44 ms late), and ws's fill was 2.28 s against wt's 1.74 s;
at 50 Mbit 0 % 5.70 s against 5.65 s.

## Limits, stated before the runs

* **This machine is not a phone.** One cloud container, 4 cores, Chromium headless on Linux, the relay a separate
  native process. A phone's CPU is slower: the relay's copies and the page's WebSocket receive path cost more there,
  so a tie here is an upper bound on a phone's speed, not a phone's result; Android's WebView and iOS's WKWebView are
  not this Chromium. The relay's CPU time per cell is recorded so its cost per byte can be scaled by theory.
* Loopback TCP carries 64 KiB segments (`docs/rig-limits.md` §3): the page's WebSocket gets fewer, larger reads than
  a phone's loopback would give it.
* The link is a userspace relay on one core; its own ceiling is where `--self-timing` fails.
* Times are quoted only between the arms interleaved on this machine (the queue's rule).
