# Gather 13 and PR 959, run together: what a reader notices

For the owner, 2026-12-27. **Measured** in one 4-core cloud container. Each commit had its own page and its own server.
The protocol was pushed before any counted run ([`protocol.md`](protocol.md)). The rows are on `claude/release-next-whole` `e64156c69`,
`lab/release-whole/rows/{cellular,wifi}.jsonl`, and [`summary-cellular.md`](summary-cellular.md) and [`summary-wifi.md`](summary-wifi.md) are
recomputed from them by `lab/release-whole/summary.py`. Arms: today's release `2c2fc1849` (**v0**), gather 13 `f85ee6319` (**g13**,
which holds 972, 975 and 994), and `claude/release-next` `edf816bd5` (**next** = g13 + PR 959). The PR heads inside each arm are listed in [`ancestry.txt`](ancestry.txt).

**The two words asked.** *Gather 13: yes.* It has no loss against today on any read here, and a server restart costs about 1.3–1.6 s less.
*PR 959: yes, with one named loss:* the first picture of a fresh visit comes about 140 ms later on the cellular link. That loss is already on PR 959's own list
("a fresh session's first flight 12 000 B instead of 240 000 B"). Its fix row, FIRST-PICTURE-UNDER-CUBIC-RESTART, is appended and does not hold the merge.

## What a reader notices, change by change (medians of 5 rounds; cellular 103/19 Mbit/s, 46 ms; Wi-Fi 218 Mbit/s, 10 ms)

| | v0 | g13 | next | who brings it |
| --- | --- | --- | --- | --- |
| first picture, fresh visit (the page's own count, every cell but refused), cellular | 415 ms | 405 | **551** | PR 959: worse by 136 ms against g13 in 5 of 5 pairs (open cell) |
| the same on Wi-Fi | 198 | 220 | 233 | no loss by the rule |
| the server restarts during the fill: its start to the fill's end, cellular | 6.55 s | 4.92 | 4.42 | gather 13 (#991): better in 5 of 5 pairs; 959 adds 0.5 s |
| the same on Wi-Fi | 3.37 s | 2.26 | 1.82 | gather 13, then 959 |
| End pressed during the fill, to frame 64 shown, cellular | 626 ms | 635 | 298 | 959 better at the median, only 3 of 5 pairs |
| the same on Wi-Fi | 123 | 129 | 170 | 959: +35 ms in 5 of 5 pairs, under the 50 ms floor |
| on demand, the first ask after 15 s idle, cellular | 245 ms | 199 | 155 | better each step, not in every pair |
| scrolling at 10 frames/s: steps shown before the next one, cellular (of 63) | 44 | 44 | 63 | 959; on Wi-Fi 63 in every arm; the wait at the stop 3 ms everywhere |
| bytes sent for each byte needed | 1.02–2.01 | 1.02–1.99 | 1.02–1.18 | (*corrected 2026-12-27, RELAY-BYTES-BALANCE*: 1.02–1.18, 1.02–1.17, 1.02–1.11 were bytes delivered past the relay's queue; sent adds what it dropped, derived at 1 452 B a packet, `docs/queue/RELAY-BYTES-BALANCE/page.md`); the most on cellular: v0 restart 2.01, g13 open 1.99 |

No frame was ever not exact: 0 of every frame received, in 89 counted cellular visits and 81 Wi-Fi ones. No visit opened a frame under another frame's number (the page checks each index's digest).
Each restart redialled once (2 sessions). The fill at open is the same in all three arms: 5.2–5.3 s on cellular and 2.4–2.6 s on Wi-Fi.

**The same in all three arms, so no loss against today, but worth knowing.** A reader turned away because the server is full
(`--max-sessions 1`, with a first tab holding the seat) dials six more times. It then says "connect: the downloader failed to start: Opening handshake failed."
and throws an uncaught page error. It does not recover within 30 s after the seat frees. Gather 13's dial-until-it-comes (#979) applies after a drop, not to a first dial refused.

## Every default that changes, its old value, its new value and the way back

| default | v0 | next | the way back |
| --- | --- | --- | --- |
| server congestion controller (959) | `bbr` | `cubic-restart` | `--congestion bbr` |
| first flight of a fresh session (follows the controller) | 240 000 B | 12 000 B | `--congestion bbr`, or `--initial-window-bytes N` |
| the page's re-dials after a drop (979) | at most 5, 1 s apart | every 1 s while frames are owed (5 remain for an idle re-dial) | none for an operator. `docs/defaults.md` row `redialMs, tries` still says "1 000 ms, 5" without the new rule |
| one address's sessions (918) | 16, always | 16 once half of `--max-sessions` is open; any number before | none restores "always" |
| `--congestion cubic-classify` (905) | a lab flag | removed | none |

These change what a reader gets but are not settings: the cache copies a frame after it is shown (#992); an open page learns of a restart at its next request (#991);
the page dials again at a network change (#921), and on iPhone a return counts as one (#924); refusals and failures are named (#903, #930). The last two were **not run here**.

## What gets worse

* Measured here: the first picture, +136 ms on cellular (PR 959). *Derived:* a ~0.97 MB first frame needs about 3–4 more round trips from 12 000 B than from 240 000 B, which is 140–180 ms at 46 ms.
  On Wi-Fi the measured gap is 13 ms (220 to 233).
* PR 959's own list, not rerun here: a fill under random loss is slower (5.0, 15.9 and 50.1 s at 0.01, 0.1 and 1 %, against 2.7 s, *derived*); behind an 800 ms queue a jump takes 2.6–3.7× longer (*derived from measured ratios*).
  This run had no loss and a 100 ms queue, so it says nothing about those cases.

**Limits.** One cloud container, no GPU (software WebGL), headless Chromium only, no phone. The link is a userspace relay on the session's UDP only; the page and metadata came over loopback.
The series is synthetic: 64 frames of 1024×1024 at 12 bits, 0.97 MB each. The host is bound below 2 Gbit/s (17 of 18 edge visits void). At 218 Mbit/s it is near its edge:
9 of 90 Wi-Fi visits were void and not counted, which leaves some Wi-Fi reads with 4 pairs. Five rounds per link. The relay's queue depth of 100 ms is a choice, not a sourced value.

**In plain words.** Taking both changes makes the viewer better at what readers do most after the first picture. A server restart is survived 1.3–2.1 s sooner,
and a fast scroll on cellular keeps up instead of dropping nearly a third of its steps. Every frame stayed exact. The cost is that the very first picture of a visit
shows about a seventh of a second later on a typical phone on cellular. One server flag undoes that cost, at the price of the gains PR 959 brings. A follow-up row tests
whether a larger first flight under the new controller keeps both. A reader turned away by a full server is stuck in every version, today's included.
