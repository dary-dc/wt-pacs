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

The relay, `lab/loopback-relay/`, is the simplest that could work: it copies FoD messages both ways unparsed, reads each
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
`lab/loopback-relay/run.sh OUT_DIR 20`, summarised by `lab/loopback-relay/summarize.py OUT_DIR/rows.jsonl`.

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
  comparable. Not judged. *Corrected 2026-12-22, on review:* the round trip this predicts is the opening ask's, not
  the relay's. Neither arm used it, so the direct arm paid CONNECT and then a `want` a round trip later; with the
  product's dial the `want` rides the CONNECT as `?ask=`, and `docs/WIRE.md` §The raw QUIC mapping's table (row *the
  opening ask*, measured 2026-10-28) has a raw QUIC client's first message arrive when `?ask=` does: theory predicts
  a tie.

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

## Results, 2026-12-22 (measured)

Protocol pushed at `fc9ea8a30` before the first counted round. Rows:
[`lab/loopback-relay/rows/2026-12-22/`](../../../lab/loopback-relay/rows/2026-12-22/) (`rows.jsonl`, the four cells, 20 rounds each;
`rows-more-200000-20-0.jsonl`, the 20 rounds the rule asked for on the one undecided cell; each link's tally and the
relay's CPU time). Summary: `lab/loopback-relay/summarize.py rows.jsonl rows-more-200000-20-0.jsonl`. No round dropped: every
load delivered every frame and the arms' checksums agreed in every round. Arms interleaved as `lab/order.mjs` gives, wt
first in round 0.

| cell (rate · one way · loss) | rounds | fill wt · ws, ms | fill ws/wt [95 %] | ask wt · ws, ms | ask ws−wt [95 %] | first frame ws−wt [95 %] | verdict |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| 50 Mbit · 20 ms · 0 % | 20 | 5 602 · 5 680 | 1.016 [1.012, 1.021] | 84.7 · 87.0 | +2.4 [+2.2, +2.8] | −46 [−50, −39] | **ties** |
| 50 Mbit · 20 ms · 1 % | 20 | 5 630 · 5 689 | 1.012 [1.007, 1.018] | 112.6 · 120.0 | +7.5 [+0.8, +9.5] | −49 [−73, −41] | **ties** |
| 200 Mbit · 20 ms · 0 % | 20 + 20 | 1 650 · 1 649 | 1.000 [0.968, 1.045] | 52.5 · 54.7 | +2.2 [+2.1, +2.3] | −44 [−50, −40] | **ties** (undecided at 20: [0.950, 1.053]) |
| 200 Mbit · 20 ms · 1 % | 20 | 1 759 · 1 665 | 0.955 [0.917, 1.020] | 89.7 · 92.0 | +2.3 [+1.5, +3.0] | −55 [−71, −26] | **ties** |

Medians over rounds; an ask's figure is the median of medians of each load's 20. 200 Mbit 0 %'s 20 more rounds reuse
the first 20's seeds and order (1–20; rounds restart at 0) and are pooled with them after the undecided look; the
40-round interval does not correct for that look.

* **The relay ties on every cell; both predictions on the rule's terms hold.** The fill's median costs at most 1.6 %;
  its intervals top at 1.8–2.1 % on three cells and 4.5 % at 200 Mbit 0 % (5.3 % at 20 rounds), the ask 2.2–2.4 ms on a clean link and 7.5 ms at 50 Mbit and 1 % loss, inside the 10 ms bound
  but with an interval reaching 9.5.
* **The relayed arm's extra is about 2.2 ms an ask (measured, this host):** the clean cells' ask difference, tight at
  both rates, is the same 2.2–2.4 ms at 50 and 200 Mbit, so it does not scale with the wire time: a fixed cost a
  256 KiB frame. It holds the hop (the relay's whole-envelope wait plus the page's WebSocket path) and the difference
  between the relay's QUIC stack, quinn, and Chromium's; not split here. Inside `local-link-cost.md` §3's 0.1–7 ms band
  for a phone (theory), at its desktop end.
* **First frame: ws earlier by 44–55 ms** (about the 40 ms round trip), from the direct arm run without the
  product's opening ask, not from the relay's path. *Corrected 2026-12-22, on review:* this said the relay's raw QUIC
  session gives the round trip; the direct arm's `want` went a round trip after its CONNECT, which the product's dial
  does not do (§Predictions' correction). With the opening ask in both arms theory predicts a tie; not measured here.
  Not judged by the rule; in an app the native part may hold its session before the page asks, which this does not
  model.
* **Seen, not judged: a longer ask tail under loss on ws.** Asks' p90 over all loads, wt · ws: 136.8 · 157.4 ms at
  50 Mbit 1 %, 112.2 · 128.8 at 200 Mbit 1 %; the clean cells' p90s tie or favour ws. The arms differ there in more
  than the hop: the relay's QUIC stack is quinn, the page's is Chromium's, so their acknowledgements, and the server's
  recovery from a loss, differ. Not split here.
* **The relay's CPU (measured, coarse):** 13–14 s at 50 Mbit and 7 s at 200 Mbit for each cell's 775 MB (20 rounds of
  a fill and 20 asks, both bytes), so 17–18 and 9 ms of one desktop core a MB, by `ps` to the second. At the
  2026-12-10 LTE goodput of 32.5–39.4 Mbit/s that is about 9 % of a desktop core (derived). It includes QUIC's
  receive and decryption, which in candidate A the native part does in place of the page's network service; the hop's
  share of it is not split.
* **Where this host saturates:** every counted cell's link held its own timing (p99 0.22–0.70 ms late, under the 1 ms
  guard); the pilot at 200 Mbit 1 % did not (1.44 ms, `VOID`), so 200 Mbit is this link's edge, and nothing is claimed
  above it.

**Verdict, scoped (measured):** on one desktop-class container, in headless Chromium on Linux, through a userspace link
of 50 and 200 Mbit/s with a 40 ms round trip and 0 or 1 % loss, a page relayed through a native part over a loopback
WebSocket loses nothing the rule counts against the page's own WebTransport session: the fill's medians tie within 2 %
(every interval below the 5 % bound), an ask costs about 2 ms more (7.5 under loss, its interval below 10). The first
frame came a round trip sooner only because the direct arm ran without the opening ask (*corrected 2026-12-22*; with
it, theory predicts a tie, not measured).

**What this machine cannot show.** A phone's CPU is slower and its WebView is not this Chromium: the relayed arm's
2.2 ms an ask and the relay's 9–18 ms a MB grow with the core's slowness, by a factor this run does not measure. At
50 Mbit and 1 % loss the ask already sits at 7.5 ms of the 10 ms bound: if that 2.2 ms scales with the core, a core twice as slow adds
about 2 ms and reaches the bound there (derived). `local-link-cost.md` §5's W1t on the Android probe is the run that decides it.

## In plain words, for the owner

The question was whether putting the viewer page inside an app, with the app's own network part fetching the pictures
and handing them to the page through a local socket, slows the viewer compared with the page fetching for itself. I
built the simplest such go-between (it takes each picture from the server and passes it on unchanged) and timed the
real viewer code both ways, alternating, 20 to 40 times each, over a simulated network at 50 and 200 Mbit/s with a
40 ms round trip, with and without 1 % packet loss. A whole 34 MB series took the same time both ways, within 2 %
at the median. Asking for one picture took about 2 ms longer through the go-between, and 7.5 ms longer on the lossy
50 Mbit network, under the 10 ms the test allowed. The first picture arrived about 45 ms sooner through it, but that
was my test's doing, not the go-between's: the direct page asked for its first picture after connecting instead of
with the connection, as the real viewer does; done as the viewer does it, theory says they tie (not measured;
corrected after review). So on this computer the extra hop costs nothing that matters. A phone is slower than this machine, so the 2 ms grows there; the timed check on the Android test app would show by how much.
**Owner's decision:** none.
