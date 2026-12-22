# The memory a session holds in its send window, and the window that follows cwnd

*Pre-registered 2026-12-22 16:55 UTC by the session that runs it, before any counted run; the commit that pushed this
section is cited in §Results. Labels: **measured**, **derived**, **theory**.*

## 1 · The decision

Whether the send window that follows the congestion window becomes the product's default, for the memory a session
holds. Today a QUIC session lets quinn hold up to its default `send_window`, 10 MB, of frames written and not yet
acknowledged; a fresh server's session rose 15.3–16.3 MB on the exact series and 8.8–11.3 on the view series, on
loopback and through a lossy 20 Mbit/s relay alike (**measured**, [`transport-waste.md`](transport-waste.md) §6
*Memory held*), against a floor of one frame plus the path's bandwidth-delay product.

The options, simplest first:

1. **A smaller fixed `send_window`.** *Ruled out by theory, not run:* a window below the loaded path's
   bandwidth-delay product caps the fill there, and at the cellular median's 100 Mbit/s and 0.7–0.8 s loaded round
   trip that product is about 9 MB ([`../link-conditions.md`](../link-conditions.md) §1, *derived*), so a fixed window
   that keeps that fill is today's 10 MB. Recorded here: the cwnd each session ended with, per form, which says how
   much of a window each form used.
2. **The window that follows cwnd** (the lab lever `--send-window-follows-cwnd`, `server/src/transport/link.rs`
   `Link::send_frame`): before each frame, the window is cwnd plus two of the series' largest frames.

| outcome | leads to |
| --- | --- |
| memory falls on every form, and neither the fill nor an ask is worse beyond the arms' spread on any form | adopted: the default flipped in `server/src/transport/`, a test that fails without it (mutated), the gate green; the merge waits on the owner's word on T3 ([`../design.md`](../design.md)) |
| memory does not fall on some form, or the fill or an ask is worse on any | not adopted: this page says why, and nothing changes |

## 2 · The session, the arms, the forms

**The session:** [`transport-waste.md`](transport-waste.md) §3's (`lab/transport-waste/session.js`: open frame 0,
scroll 1–15, jump to 25 then 12, fill every frame, close), with two **asks during the fill** added (`fillAsks=2`):
when a third and two thirds of the fill's frames have arrived, an ask for the highest-numbered frame not yet arrived, as
a reader's far jump. Each ask's wait is recorded (`asks`, the 18 before the fill; `fill_asks`, the two during it), and the
fill's time from its `want` to its last frame (`fill_ms`). The client is the product's downloader
(`client/transport/consumer.js`, `downloader.js`, `decode: false`) in headless Chromium; the server is the product's
`series-server`. *What it lacks:* the viewer's own asks, decode and paint, so a wait here is the transport's, not a
reader's.

**Arms**, one build (`--features series-server/lab-levers`, `target/levers`), a server started for each visit
(`FRESH=1`), alternated in a Williams square by round (`lab/order.mjs`):

* **D**: the build as it is, quinn's default `send_window` (the rig's `L-on`);
* **W**: the same with `--send-window-follows-cwnd` (the rig's `L-cwnd`).

Both arms are the lab build, so the comparison carries no build difference; [`transport-waste.md`](transport-waste.md)
§6 measured that build's default against the product's within 1 % of memory.

**Forms**, each named by its loss and MTU in §Results (from the server's `session path` line):

| form | path | why |
| --- | --- | --- |
| **fast** | loopback, no relay | the review's: the rise is the same there, the browser is the slow reader |
| **20M** | `link_impair.py --rate-kbit 20000 --delay-ms 20`, its 50-packet tail-drop queue | [`transport-waste.md`](transport-waste.md) §6's form, which dropped 46–77 % |
| **100M-deep** | `--rate-kbit 100000 --delay-ms 20 --queue-ms 750` | the cellular median's rate behind a deep FIFO, loaded round trip up to 0.79 s if the controller fills it |
| **5M-loss** | `--rate-kbit 5000 --delay-ms 20 --loss 1` | a slow link with 1 % random loss |

**Fixtures:** [`transport-waste.md`](transport-waste.md) §3's two synthetic series of random bytes the size of
`dbts_b1`'s frames: **exact** (50 frames, 107 407 602 bytes) and **view** (50 frames, 23 206 924 bytes). Six rounds a
series a form, exact then view. A 4-core cloud container with no GPU; the relay is Python in user space on the same
host, so on **100M-deep** it may bind before the link does: the fill's rate there is reported, and if it is under
80 Mbit/s the form is named as the relay's, not 100 Mbit/s.

## 3 · Counted

Per visit: **memory**, the server's peak RSS above its RSS before the visit (`hwm_rise_kb`); **the fill's time**
(`fill_ms`); **each ask's wait** (`asks`, `fill_asks`); the server's `session path` line (MTU, RTT, cwnd, packets sent
and lost). Medians over rounds per form, series and arm, with the range of rounds as the arm's spread. A visit that does
not deliver every frame is a miss, reported, kept out of the medians. Times are quoted only between the two arms on the
same form; none is a phone's.

## 4 · Predictions, and what refutes them

*Theory:* D holds quinn's bound on every fill longer than it (both series are), so its rise is the same on every form;
W holds cwnd plus two frames plus what the read path holds, so it falls most where cwnd is smallest. An ask before the
fill has no fill ahead of it, so W changes nothing there; an ask during the fill waits behind what is written ahead of
it, which W shrinks.

| count | prediction | refuted by |
| --- | --- | --- |
| memory, D | view 8–12 MB, exact 14–18 MB, on every form | under 5 MB on any form |
| memory, W | view under 5 MB, exact under 13 MB, on every form | within 25 % of D on any form |
| the fill's time, W against D | within D's spread on every form | W's median above D's slowest round on any form |
| an ask before the fill (the median of a visit's 18), W against D | within D's spread | W's median above D's slowest round on any form |
| an ask during the fill (the slower of a visit's two), W against D | W below D on the three relay forms (×0.3–0.9, [`../../client/evidence/ask-during-a-fill.md`](../../client/evidence/ask-during-a-fill.md)); within spread on **fast** | W's median above D's slowest round on any form |
| cwnd at the session's end, **100M-deep** | under 4 MB (*theory*: the product's BBR keeps the queue short) | above 9 MB |
| misses | none | any |

The decision follows §1's table on the counted rows, whatever the predictions' hits.

## Amendment 1 · 2026-12-22 18:20 UTC, before any 5M-loss row

The 5M-loss form's first visit (exact, round 0) hit the rig's 180 s limit on a visit and the run stopped with no row
written: the exact series at 5 Mbit/s needs 172 s on the wire alone (*derived*), before loss. The limit is now
`VISIT_TIMEOUT_S` (180 unless set) and the form runs with 900. Nothing else changes; the fast, 20M and 100M-deep rows
were counted before this and stand.
