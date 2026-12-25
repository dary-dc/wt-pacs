# The memory a session holds in its send window, and the window that follows cwnd

*Pre-registered 2026-12-22 16:34 UTC by the session that runs it, before any counted run, at `8e63ccd9e`. Labels:
**measured**, **derived**, **theory**. *transport-waste* is `docs/transport/evidence/transport-waste.md` at `ef6590a62`
(PR 631, `claude/waste-transport`, not yet in this branch).*

## 1 · The decision

Whether the send window that follows the congestion window becomes the product's default, for the memory a session
holds. Today a QUIC session lets quinn hold up to its default `send_window`, 10 MB, of frames written and not yet
acknowledged; a fresh server's session rose 15.3–16.3 MB on the exact series and 8.8–11.3 on the view series, on
loopback and through a lossy 20 Mbit/s relay alike (**measured**, *transport-waste* §6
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

**The session:** *transport-waste* §3's (`lab/transport-waste/session.js`: open frame 0,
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

Both arms are the lab build, so the comparison carries no build difference; *transport-waste*
§6 measured that build's default against the product's within 1 % of memory.

**Forms**, each named by its loss and MTU in §Results (from the server's `session path` line):

| form | path | why |
| --- | --- | --- |
| **fast** | loopback, no relay | the review's: the rise is the same there, the browser is the slow reader |
| **20M** | `link_impair.py --rate-kbit 20000 --delay-ms 20`, its 50-packet tail-drop queue | *transport-waste* §6's form, which dropped 46–77 % |
| **100M-deep** | `--rate-kbit 100000 --delay-ms 20 --queue-ms 750` | the cellular median's rate behind a deep FIFO, loaded round trip up to 0.79 s if the controller fills it |
| **5M-loss** | `--rate-kbit 5000 --delay-ms 20 --loss 1` | a slow link with 1 % random loss |

**Fixtures:** *transport-waste* §3's two synthetic series of random bytes the size of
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

## Amendment 1 · 2026-12-22 17:08 UTC, before any 5M-loss row

The 5M-loss form's first visit (exact, round 0) hit the rig's 180 s limit on a visit and the run stopped with no row
written: the exact series at 5 Mbit/s needs 172 s on the wire alone (*derived*), before loss. The limit is now
`VISIT_TIMEOUT_S` (180 unless set) and the form runs with 900. Nothing else changes; the fast, 20M and 100M-deep rows
were counted before this and stand.

## Results · 2026-12-22 (measured unless labelled)

**Rows** (`lab/transport-waste/rows/`): `window-fast.jsonl` (rig at `8e63ccd9e`), `window-20M.jsonl` (`e415cae94`),
`window-100M-deep.jsonl` (`5a92bc115`), `window-5M-loss.jsonl` (`f41755f9e`), 24 visits each, every median below
recomputed by `lab/transport-waste/window_summary.py`. **Misses:** none; every visit delivered all 50 frames.

**Each form's loss and MTU** (packets the server declared lost ÷ sent, medians of the arms; MTU from `session path`):
**fast** 0–7 % (up to 17 % in a visit), 1 452; **20M** 60–65 %, 1 200 on exact, 1 200 or 1 452 on view;
**100M-deep** 0–1 %, 1 452, round trips at the session's end 50–594 ms, so the queue did build; **5M-loss** 2–38 %
(the 1 % random loss plus the 50-packet queue's drops), 1 200–1 452.

**Where the host saturates.** On **fast** the headless browser is the reader and binds: the fill ran at 1.1–1.6 Gbit/s
with the server on one of four cores. On the relay forms the relay's rate binds: fills at 15–17 of 20 Mbit/s, 78–92 of
100 (so the Python relay does not bind below §2's 80) and 3.8–4.9 of 5 (*derived*: the fill's frames ÷ `fill_ms`).

**The table**, medians over six rounds, the range of rounds in brackets; D the default window, W the one that follows
cwnd. *Memory* is the server's peak RSS above its start (MB); *fill* the fill's time; *far ask* the slower of the two
asks during the fill; **bold** a cell that fails §1's rule.

| form | series | memory D | memory W | fill D | fill W | far ask D | far ask W |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fast | exact | 15.7 (14.3–16.2) | 12.1 (11.2–14.9) | 436 ms (393–526) | 419 ms (383–457) | 82 ms (57–101) | 79 ms (58–89) |
| fast | view | 11.3 (10.6–11.7) | 3.1 (3.0–5.3) | 84 ms (77–96) | 87 ms (81–96) | 25 ms (16–35) | 19 ms (18–22) |
| 20M | exact | 18.5 (16.4–18.7) | 12.4 (12.2–14.9) | 36.2 s (36.2–37.1) | 33.6 s (32.7–33.7) | 2.00 s (1.50–2.87) | **3.16 s (2.80–4.39)** |
| 20M | view | 12.2 (11.9–12.7) | 5.1 (3.8–13.1) | 6.81 s (6.52–7.66) | 7.54 s (7.20–8.40) | 1.00 s (0.95–1.82) | 1.02 s (0.71–3.84) |
| 100M-deep | exact | 17.7 (17.0–18.8) | 14.7 (14.4–22.6) | 6.26 s (6.22–7.30) | 6.75 s (6.54–7.13) | 0.87 s (0.53–1.03) | 0.67 s (0.64–1.26) |
| 100M-deep | view | 12.2 (11.8–12.3) | **12.5 (4.4–12.9)** | 1.36 s (1.34–1.37) | 1.35 s (1.34–1.53) | 0.61 s (0.30–0.85) | 0.82 s (0.19–0.82) |
| 5M-loss | exact | 18.3 (16.3–18.4) | 11.9 (11.8–12.0) | 147 s (147–148) | 130 s (130–134) | 7.29 s (6.23–8.65) | 8.28 s (4.13–9.71) |
| 5M-loss | view | 12.1 (11.9–12.4) | 3.5 (3.3–3.5) | 25.5 s (25.3–25.7) | **28.8 s (28.3–29.1)** | 4.60 s (3.84–4.81) | 1.72 s (1.62–2.26) |

The asks before the fill (each visit's median of 18) are the same in both arms on every form, as theory said: 17 and 5
ms on fast, 0.94 s and 0.31–0.33 s on 20M, 219 and 80 ms on 100M-deep, 3.57 s and 0.80 s on 5M-loss.

**Verdict: not adopted** (§1's rule, on these forms and fixtures). W cuts the memory a session holds on seven of eight
cells, by 3–9 MB, but fails three: on **20M exact** the far ask during the fill waits 3.16 s against the default's
slowest round 2.87 s (+58 % at the median; W's rounds 2.80–4.39 s, D's 1.50–2.87); on **5M-loss view** the fill takes 28.8 s
against 25.7 s (+13 %); on **100M-deep view** the memory does not fall (12.5 MB against the default's 11.8–12.3). So the
product keeps quinn's default window and nothing in `server/` changes. The same lever made the fill *faster* on both
lossy forms' exact series (−7 % and −12 %), so it is not simply slower.

**Each loser re-checked once for losing to its build.** *Theory, from the code, not measured:* the lever as built
(`Link::send_frame`) sets the window only before each frame, from cwnd at that instant, with no upper bound. On
**100M-deep** W's cwnd at the session's end was 1.2–23.5 MB (median 4.4; during the fill it is not recorded), and any
cwnd above 9 MB gives a window above quinn's 10 MB, so W can hold what D holds; a window bounded by today's 10 MB would
never hold more than D, and is not this lever. Why the
far ask waits longer under W on the lossy 20M exact form, where cwnd sat at 0.42–0.48 MB in both arms, and why 5M-loss
view's fill is slower, is not attributed: both are where loss was heaviest, and a 2.1 MB exact frame is four cwnds, so a
window re-set per frame moves in steps far coarser than the path. A cause row is queued for both; its outcome decides
whether a bounded, finer-grained variant is worth a rerun of this protocol.

**Option 1, a smaller fixed window.** Not run. The rows support §1's theory: on **100M-deep** the default's 10 MB did
not bind the fill at 90 Mbit/s and round trips to 0.59 s (*derived*: 10 MB ÷ 0.59 s is 135 Mbit/s), while a window
under about 6.7 MB would have (*derived*: 90 Mbit/s × 0.59 s).

**The predictions** (§4), each against its rows: memory D view 8–12 MB **missed at its edge** on the three relay forms
(12.1–12.2), hit on fast; exact 14–18 **missed** on 20M and 5M-loss (18.5, 18.3), hit on the others; its refutation
(under 5 MB) not met. Memory W view under 5 hit on fast and 5M-loss, **missed** on 20M (5.1) and 100M-deep (12.5); exact
under 13 hit but on 100M-deep (14.7); **refuted** (within 25 % of D) on fast exact (−23 %) and 100M-deep (−17 % exact, +2
% view). The fill within D's spread **refuted** on 5M-loss view. Asks before the fill hit on every form. The far ask
below D on the relay forms hit on 100M-deep exact and 5M-loss view, **missed** within spread on 20M view, 100M-deep view
and 5M-loss exact, **refuted** on 20M exact. cwnd under 4 MB on 100M-deep hit on exact (1.9, 2.5), **refuted** on D's
view (14.0). Misses none, hit.

**Fixtures and limits.** §2's: two synthetic series of random bytes the size of `dbts_b1`'s frames; the product's
downloader without decode, not its viewer; headless Chromium on a 4-core cloud container without a GPU; a Python
userspace relay with tail-drop queues, not a radio, which on 20M and 5M-loss dropped far more than its nominal loss;
one session at a time, so what 5 000 sessions hold is not measured. The 20M form's losses are the fixture *transport-waste*
named; this page found the same on 5M-loss. No time here is a phone's.

**In plain words, for the owner.** Each reading session parks 11 to 18 MB of not-yet-delivered frames in the server's
memory, where about one frame would do. A setting that already exists in the lab build — let the server write ahead
only as much as the connection is currently carrying, plus two frames — cut that to 3 to 15 MB on most of the links
tried. But it did not pass the bar set before the runs: on a slow lossy link with the large lossless frames, a reader
who jumps far ahead during the download waited about a second longer (3.2 s instead of 2.0 s); on a very slow lossy
link the smaller frames finished 3 s later; and behind a deep 100 Mbit/s buffer it saved nothing. So the default stays as
it is and nothing in the server changes. The likely reasons are in how the setting was built — it is re-set only once
per frame and has no ceiling — and a follow-up row finds the cause before anyone tries a better-built version. On the
value statement: memory is what caps how many readers one server holds, and a fix that costs a reader a second on a
far jump is not one to ship.

## The cause of W's three failures · pre-registered 2026-12-22 18:11 UTC (`89f3f8ca7`), before any of its rows

*By the session that runs it. Labels as above.* §Results left two failures unattributed — the far ask on **20M exact**
(+58 %) and the fill on **5M-loss view** (+13 %) — and named the third's likely cause: on **100M-deep view** W's
window has no upper bound.

**The decision.** Whether a bounded, finer-grained window that follows cwnd is worth a rerun of §1–§4 on the same four
forms, or the memory stays at quinn's default with the reason written here. No product default changes in this section.

| cause found | leads to |
| --- | --- |
| (1) **the lever's build**: W's extra time is spent with the server's writer held by the window — a frame waiting for room in a window of cwnd + two frames — or W's window rose past quinn's 10 MB | a variant `min(cwnd + ahead, 10 MB)` re-set as quinn takes each chunk, rerun on the same four forms by §1's rule |
| (2) **the far ask itself**: the ask waits behind fill frames the server has already handed to quinn or is writing when it arrives, by about the same in both arms, and W's extra time is not in the window | no window fixes it; this page says so and the memory stays at quinn's default |
| neither: W's and D's segments differ by no more than their rounds' spread | the +58 % and +13 % are not reproduced at 3 rounds; the page says so and the memory stays at quinn's default until a larger run |

**What is recorded** (`TRACE=1` in `lab/transport-waste/run.mjs`; the lab build with `telemetry` added,
`--features series-server/lab-levers,series-server/telemetry`, in both arms). Per visit: the server's per-frame rows
(`t_serve_us`, `read_us`, `write_us`: until quinn accepted the frame's last byte,
[`../../adr/telemetry-server-pipeline.md`](../../adr/telemetry-server-pipeline.md) §What a row records); its path every
50 ms (cwnd, RTT, packets sent and lost); its `ask written` debug line for every ask (cwnd and RTT as the server starts
writing the ask); in the browser, each frame's arrival and each ask's send and answer, on the wall clock. Server rows
are put on the wall clock by the median offset between each ask's `ask written` line and its row's
`t_serve_us + read_us` (*derived*, to about a millisecond; the host's one clock serves both sides).

**Each ask during the fill, in three segments** (wall clock): **queue**, from the browser's send to the server's
`ask written` (the ask's trip, plus the writer finishing the fill frame in hand, which waits for room in the window);
**admit**, `ask written` to quinn accepting the ask's last byte (the ask's own wait for room); **wire**, from there to
the browser's answer (transmission, behind any bytes quinn sends first, and retransmission). Also: the fill frames the
server handed to quinn, and those the browser received, between the ask's send and its answer.

**The fill, 5M-loss view**: the sum of the fill frames' `write_us` (the time the writer was held by the window), the
bytes sent per second from the path samples, packets lost ÷ sent, and cwnd over the fill.

**100M-deep view**: cwnd's peak over the fill (path samples) against the memory rise, per visit.

**Arms, forms, rounds:** D (`L-on`) and W (`L-cwnd`), a fresh server a visit, alternated by `lab/order.mjs`; **20M exact**,
**5M-loss view** (`VISIT_TIMEOUT_S=900`), **100M-deep view**, each with §2's relay arguments and `FILL_ASKS=2`; 3 rounds.
Fixtures §2's. Misses reported.

**Predictions** (*theory*, written before the rows):

| cell | if (1) | if (2) |
| --- | --- | --- |
| 20M exact, far ask | W's queue + admit exceed D's by most of the gap between the arms' far-ask medians; wire about equal | queue + admit about equal in the arms (both bounded by one fill frame's room, ≈ 1 s at the link's 2 MB/s); W's extra time in wire, with as many or more fill bytes arriving before the ask |
| 5M-loss view, the fill | W's summed fill `write_us` exceeds D's by about the fill's gap (3 s), with W's send rate lower at a like cwnd | — (no ask is in the fill's time); a gap with like `write_us` is the path's draw (loss) |
| 100M-deep view, memory | in the visits where W's memory is D's, W's peak cwnd during the fill exceeds 10 MB − 0.97 MB ≈ 9 MB | — |

Refuted: (1) on 20M exact if W's queue + admit is within D's rounds' range; (2) if W's queue + admit exceeds D's
slowest round by more than half the far-ask gap. On 100M-deep, (1) is refuted if a visit's memory reaches D's with W's
peak cwnd under 9 MB.

*Corrected 2026-12-22, with the results below: this heading said 18:25 UTC; the section was pushed at 18:11 UTC, its first
row written at 18:12.*

## The cause · results · 2026-12-22 (measured unless labelled)

**Rows** (`lab/transport-waste/rows/`): `cause-20M.jsonl`, `cause-100M-deep.jsonl`, `cause-5M-loss.jsonl` (rig at
`89f3f8ca7`), 6 visits each; every number below is in `cause-summary.txt`, from `cause_summary.py` at `6df47570a`, or
is labelled *derived* with how. The path samples' byte counters were added to the rows after the run from the same runs'
path files, matched by their first sample's time; that join is not committed and cannot be reproduced from this branch.
**Misses:** none. On **100M-deep** two W visits made one ask during the fill, not two: the fill was done before the second
was due; their far ask is that one. **Alignment:** each ask is matched to the server row of its frame nearest its `ask
written` line, the offset taken from the asks whose frame has one row (a frame the fill was writing as its ask came is
written twice, and the ask's own row is the later one). Those asks sit within −0.8 to +0.6 ms of their visit's offset
(*derived*, the same rows), so alignment error is about a millisecond; the smallest wire segment is 105 ms.
*Corrected 2026-12-22, after review: the summary at `b81cd4b3a` matched an ask to its frame's first row, which moved
100M-deep's far-ask segments and 5M-loss D's fill `write_us` (13.75 → 13.95 s at the median) and gave a −72 ms wire
segment this sentence once read as 0.1 s of alignment error.*

**All three failures reproduced at 3 rounds**, medians with the range of rounds:

| cell | D | W |
| --- | --- | --- |
| 20M exact, far ask | 1.68 s (1.44–2.66) | 2.88 s (2.75–2.89) |
| 5M-loss view, fill | 25.3 s (25.27–25.29) | 28.3 s (28.3–29.7) |
| 100M-deep view, memory | 11.7 MB (11.5–11.8) | 12.3 MB (7.5–12.3) |

**100M-deep view, memory: cause (1), the window's missing ceiling.** In the two W visits whose memory reached D's (12.3
MB) cwnd peaked at 12.1 MB during the fill; in the one that saved (7.5 MB) it peaked at 7.8 MB. D's peaks were 1.1–4.0 MB.
(1)'s prediction (above 9 MB where W's memory is D's) **hit**. In those two visits the far ask also waited 821 ms against
D's 301–501, with 21 fill frames (about 9 MB) reaching the reader during it while the server handed quinn one: bytes
already in flight in the deep queue, ahead of the ask. In segments, W's far ask waited 427 ms for room in the window and
201 ms on the wire; D's was taken at once (admit 0 ms) and spent 105–305 ms on the wire. *Theory:* a 10 MB ceiling caps the memory at D's by construction,
but still lets about 9 MB sit in flight ahead of an ask.

**20M exact, the far ask: (1) refuted by its test, (2) not refuted.** The far ask in three segments (ms, medians, range):

| arm | queue | admit | wire | MB delivered during the wait | fill frames that reached the reader during it |
| --- | --- | --- | --- | --- | --- |
| D | 426 (183–1 389) | 758 (714–765) | 511 (494–542) | 3.6–5.7 | 0–2 |
| W | 634 (479–744) | 1 148 (1 126–1 153) | 996 (991–1 252) | 6.9–7.2 | 1–2 |

W's queue + admit, 1.63–1.90 s, lies within D's 0.90–2.15 s: by the rule written before the rows, (1) as written is
refuted. W is held in a different place — its admit alone is above D's range, its queue below — but not for longer in
sum. What each segment shows:
* **admit, +390 ms at the median** (W 1 126–1 153 ms, D 714–765, no overlap): the ask waiting for room in W's window.
  That window is cwnd + 0.97 MB ≈ 1.3 MB (*derived*: cwnd at the far ask 0.33–0.35 MB), smaller than the 2.15 MB frame
  asked (*derived*: session bytes ÷ frames), so the ask is taken only as its first bytes leave. It is the window's
  **size** that holds it, not its re-set: cwnd stayed 0.33–0.35 MB over the 3 s before W's far ask, so no window shrank
  under it.
* **wire, +485 ms at the median**: fill bytes beside the ask. During the wait W delivered 6.9–7.2 MB against D's
  3.6–5.7, the link carrying 19.84–19.95 Mbit/s (2.5 MB/s) sent and not lost over the fill in both arms. Why fill bytes go
  out beside an ask ranked above them is not attributed here.
* *Theory, not measured:* the bounded variant `min(cwnd + ahead, 10 MB)` caps the window from above only; at a cwnd of
  0.33 MB it is the same 1.3 MB window, so it would not change the admit.

**5M-loss view, the fill: neither option — the frames written twice.** (1)'s prediction (W's send rate lower at a like
cwnd) is **refuted**: W sent 445–891 packets a second against D's 433–434, at a higher cwnd (0.10–0.21 MB against
0.09). (1)'s other half misses too: W's summed fill `write_us` was 23.57–25.10 s against D's 13.87–13.96 s, +10 s, not
about the fill's 3 s gap. The fill sent 4.96–4.98 Mbit/s not lost in all six visits: the link, not the writer, set its
pace, so the time the writer was held by the window is not fill time. Packets lost ÷ sent over the fill were 0.04, 0.51
and 0.04 in W's rounds against 0.01 in each of D's; *theory, not measured:* W's extra is loss at the relay's queue, W's
cwnd being the higher (W's round 1 sent 891 packets a second at a cwnd of 0.21 MB). The gap is in bytes. W put
25.99–27.00 MB on the wire that were not declared lost, D 24.20–24.22: +1.78 MB at the median, which at 4.97 Mbit/s is
2.9 s (*derived*), about the whole 3.0 s gap. The series' fill is at most the view series' 23.2 MB (§2). The server wrote 22 frames twice in each D visit (10.2 MB) and 5–7 in W's (2.3–3.2 MB): D wrote more twice and sent
less. *Theory, not measured:* a frame written again waits in D's 10 MB queue long enough for the reader's stop to cancel
it, and goes out at once in W's window of cwnd + 0.97 MB. On **20M exact** the same count runs the other way: D wrote 9
frames twice (19.3 MB) and W 6 (12.9 MB), D put 129.3–129.7 MB not lost on the wire and W 123.0–123.1, and W's fill was the
faster by 2.7 s, the time 6.6 MB takes at 2.5 MB/s (*derived*: the medians' difference). On both lossy forms the fill's gap between the arms is the
bytes of frames written twice. That waste is already queued for a fix (the server writing a frame asked again twice,
in the work ledger), so none is added here; these rows are its evidence on two more forms.

**Verdict** (§The cause's table, on these forms and fixtures): a bounded, finer-grained window that follows cwnd is
**not worth a rerun now.** Its ceiling would remove only the 100M-deep memory failure. The 20M far ask is not the window's
re-set (refuted): a third of W's extra wait (admit, +390 ms) is the ask waiting for room in W's window, which is smaller
than the frame asked, and a ceiling does not change that (*theory*); the rest (wire, +485 ms) is fill bytes sharing the
link with the ask, not attributed further. The 5M-loss fill is the frames written twice, which no window removes.
**The memory stays at quinn's default 10 MB**, for the reason that the window that follows cwnd, as built or as a
bounded variant, costs a far ask on a lossy link: by its small size where cwnd is small, which a ceiling does not
change, and by fill bytes beside the ask, which no window change was shown to fix. What would reopen it: the frames written twice removed, then the 20M far ask measured again.

**Fixtures and limits.** §2's, and: the lab build with `telemetry` added in both arms; 3 rounds a cell, not 6; one
series a form; server rows sit on the wall clock to about a millisecond; packets and bytes sent are quinn's counters,
not the relay's; the path bytes' join to the rows is not reproducible from the branch; "the reader's stop cancels a frame written twice" is theory from the byte counts, not traced. No time here is a
phone's.

**In plain words, for the owner.** The earlier test found that a lighter memory setting failed in three places. This
looked at why, with timings for every frame. One failure (no memory saved behind a deep 100 Mbit/s buffer) is the setting
having no ceiling: easy to fix, but fixing it alone does not help. The other two are not the setting's construction.
The slower download on a very slow lossy link is the server sending some frames twice: with the normal setting those
second copies happen to be cancelled before they leave, with the lighter one they go out and use the link. That
duplicate sending is already queued to be fixed elsewhere, and on another link it costs the normal setting 2.6 s of a
36 s download. The longer wait for a far jump on a lossy 20 Mbit/s link is real (about 2.9 s instead of 1.7 s). About a
third of the extra is the jump waiting its turn because the lighter setting holds less than one picture at that speed,
which a ceiling would not change; the rest is other pictures sharing the link with it, not pinned down. So the memory setting
stays as it is; it is worth trying again only after the duplicate sending is fixed.
