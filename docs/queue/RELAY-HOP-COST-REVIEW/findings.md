# RELAY-HOP-COST-REVIEW: findings on `claude/relay-hop-cost` at `269a3f1e5` (PR 611)

Blind review, 2026-12-22, by a session that wrote none of the work. Read against the brief (`docs/queue-measure-2026-12-22.md`
§RELAY-HOP-COST) and §Reviews.

## What holds (checked)

* **Protocol first.** `docs/native/evidence/relay-hop-cost.md` (now `relayed-page-cost.md`) is in `fc9ea8a30`, committed 00:19:26;
  the first counted row is stamped 00:20:09 and the author's beat at 00:19 says pushed. From `fc9ea8a30` to the tip, the protocol's
  sections change only in the renamed paths; `run.sh`, `run.mjs`, `page.js` and `main.rs` change only in names and the link logs'
  file names; `summarize.py` gains only the second rows file and the renamed logs. The rule applied is the one registered.
* **The rows are what the page says.** 4 cells x 20 rounds x 2 arms x 2 loads in `rows.jsonl`, 20 more rounds of 200 Mbit 0 % in
  `rows-more-200000-20-0.jsonl`; each arm first in 10 of 20 rounds in every run; each arm's two loads contiguous; every fill 128
  frames and 33 554 432 B; the arms' checksums agree in every round; no row dropped.
* **Recomputed.** `summarize.py` reprints the page's table exactly; an independent script from the raw rows gives the same medians,
  ratios and intervals (order statistics 6th/15th of 20, 14th/27th of 40, both correct for a 95 % median interval), and the p90s
  the page quotes (136.8 / 157.4 and 112.2 / 128.8 ms). CPU figures: 13–14 s and 7 s over 775.9 MB give 17–18 and 9 ms a MB.
* **The verdict is robust to the rule's reading.** Every interval lies below its bound, so the relay does not lose under the page's
  reading or any stricter one. Host edge stated: every counted link's p99 under 1 ms (0.22–0.70), the 200 Mbit 1 % pilot VOID
  and disclosed.
* **Code.** Only `lab/` and `docs/` change; no product code. The relay is the simplest form (copy, no parse but the envelope
  length, no cache); its whole-envelope wait handicaps the relayed arm, which only strengthens a tie. Comment budget passes.

## Blockers

* **B1 — the first-frame claim comes from the direct arm below its best.** The lab page connects with no `want` and sends it after
  the session opens (`lab/loopback-relay/page.js`, `DownloaderClient.connect(...)` then `client.want(...)`), so the direct arm pays
  QUIC handshake + CONNECT + a `want` round trip. The product's viewer does not: its first want rides the session URL as the opening
  ask (`client/viewer/viewer.js` `firstWant`, `client/transport/downloader.js` `connect()`: "it rides the session URL and is served
  behind the accept rather than a round trip later"). `docs/WIRE.md` §The raw QUIC mapping's table, row *the opening ask*: "the
  client's first FoD message rides its first 1-RTT flight, the flight a WebTransport client's CONNECT rides, so it reaches the server
  when `?ask=` does: a cold fill's first frame ties" (measured 2026-10-28). So the measured −44 to −55 ms (one 40 ms round trip) is
  the missing opening ask, not the relay's path: with the product's dial, theory predicts a tie. The page discloses "the opening ask
  is not used by either arm" but its Results bullet, its verdict ("the first frame comes a round trip sooner") and the owner's plain
  words ("about 45 ms sooner") state it as the relay's advantage. Not judged by the rule, so the verdict stands; the claim does not.
* **B2 — the gate is red on the branch (CI run 50939100036, `gate`, at `269a3f1e5`): `scripts/check_links.py`, 2 unresolved, both
  this branch's:** `lab/loopback-relay/README.md:5` names `scripts/link_impair.py` (it is `lab/scripts/link_impair.py`);
  `docs/lines/native.md:36` names `docs/native/design.md`, not on this branch.

## Minor (fold into the fix)

* **m1.** Results bullet 1: "The fill costs at most 1.6 % (its interval's top 2.1 %)": 200 Mbit 0 %'s interval tops at 1.045
  (1.053 at 20 rounds). The verdict's "the fill ties within 2 %" is about medians; say so.
* **m2.** "The hop's own cost is about 2.2 ms an ask" is the relayed arm's extra over the direct one, which includes quinn against
  Chromium's QUIC as well as the hop (the page splits neither on the clean cells, though it says so for the lossy tail).
* **m3.** The extra 20 rounds reuse seeds 1–20 (rounds restart at 0) and are pooled after an undecided look: disclose both beside
  the 40-round interval.
* **m4.** `summarize.py` reads only `link-200000-20-0.log` for VOID; `link-200000-20-0-more.log` (p99 0.62 ms, not VOID) is not
  checked by it.

## Ends

Not ready to merge. Fix rows: RELAY-HOP-COST-FIX and RELAY-HOP-COST-FIX-REVIEW (appended to the queue file).
Not run here: `scripts/gate.sh` (this container has no `wasm-pack`); CI's gate run read instead.
