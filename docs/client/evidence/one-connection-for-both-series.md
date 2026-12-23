# One connection for both series: can the exact downloader go?

Row ONE-CONNECTION-TRIAL (`claude/work-ledger:docs/queue-measure-2026-12-22.md`), 2026-12-23, branch
`claude/one-connection-trial` from `claude/exact-pauses-fill` at `c79063c68`. It runs the smallest trial that
`docs/client/evidence/one-downloader.md` (`claude/one-downloader` `e5015c2c8`, PR 672; cited *O:§*) names, as written.
Labels: **measured** (this run's rows), **read** (code at `c79063c68` unless another commit is named), **derived**
(computed here, the arithmetic shown), **theory** (argued, untested). Words are the [glossary](../../glossary.md)'s.

**This page down to §Results is pushed before the first counted visit**; the commit is cited in §Results.

## The decision

Whether the exact series' downloader can go: one connection carrying the view and the exact frames, the exact frame
first in line (O:§2's option (b)). The pause measurement ([`exact-frame-behind-the-fill.md`](exact-frame-behind-the-fill.md),
same branch) left *P with R* (the fill paused and its owed streams stopped, the lab key `pause: stop`) as the owner's
choice; O:§4 orders (b) to be tried only against that winner.

| outcome (by O:§5's rule, below) | leads to |
| --- | --- |
| C passes: faster than P with R beyond its interval on two of LOSS, DEEP18, LTE, slower nowhere | a product design of one session naming the series, proposed to the owner before any build (a structural change: wire, server and client) |
| C ties P with R, or passes against the release only | two downloaders stay; P with R stays the owner's choice, now with C's bytes and CPU beside it |
| C slower beyond its interval on any cell, or the first picture or a jump slower | two downloaders stay, tuned by P, B or R (O:§5) |

## 1 · Theory, before any run

### What goes away, and what does not (read)

| part | today | one connection |
| --- | --- | --- |
| **a worker** | two downloader workers a pair: the view's, and the exact's from `View.connectExact` (`client/view/view.js:83-90`, `new Worker(…downloader.js)`) | one; its heap is not measured by any row (O:§2) |
| **a session** | two WebTransport sessions, two QUIC connections, each with its own handshake, controller and idle timer; the exact one dialled at the pair's check (`client/viewer/viewer.js:111`) | one; no second dial, no second slow start |
| **a decoder** | the exact downloader's one OpenJPH decoder (`viewer.js:367`, `decoders: 1`) | **does not go**: the exact series is HTJ2K, the view AV1, so one downloader holding both still needs it. Making it lazy is a separate setting (`claude/idle-decoders` `823a5b45f`, O:§3 (c)) |
| **an admission place** | 2 a page against `--max-sessions-per-address` 16 (`server/src/transport/admission.rs:9`): 8 pages behind one address | 1 a page: 16 pages |
| **code removed** | `viewer.js` `connectExact` (19 lines, 360-378), `View.connectExact` (8), `view-worker.js` `connectExact` (3): 30 lines | replaced by a series in every message to and from the downloader, so the net is an addition (theory) |

**What it adds** (theory; the lab's stand-in is no measure of it): on the **wire**, a series named in `request_frame` and
`stream_frames` and on each media stream (the lab: one leading byte, `lab/exact-race/src/main.rs`); in the **server**, one
session over two `FrameStore`s, the planner ranking the exact series' asks above the view's fill (today it ranks asks above
fills inside one series: `docs/WIRE.md` §Media streams), one admission; in the **client**, `downloader.js`'s module state
(989 lines, one series a module) made one state a series, and the cache's two keys in one worker. The URL naming one
series a session (`docs/WIRE.md` §Naming the series) is the design fact that made two sessions; it would change.

### What changes on the wire, in the server, in the client (theory)

One connection has one congestion controller, so the exact frame no longer competes with the fill as a second flow
(O:§1's cause 2) nor starts its own window cold (cause 3). Inside the connection quinn sends "Locally buffered data from
streams with higher priority will be transmitted before data from streams with lower priority" (quinn 0.11 `set_priority`, as quoted in O:§3),
so the fill's bytes still in the server's buffer go after the exact frame, as P with R gets by stopping them. What one
connection cannot move is the fill's bytes already in flight and in the bottleneck's queue (cause 1): the exact frame waits
for them as it does under P with R. So the gain over P with R is bounded by what cause 2 and 3 still cost P with R once its
fill is stopped (theory): small where the stop already empties the link, larger where the second connection's slow start
is the wait. Against the release, C should gain about what P with R gains.

### Over the WebSocket: one ordered stream (theory, read)

The WebSocket carries a session's frames as "one ordered stream" (`docs/WIRE.md` §The WebSocket mapping, the table), each
frame's 64 KiB messages in send order. Both series on one socket would put the exact frame behind every fill byte the server
has already written to it and behind TCP's own retransmissions (head of line): worse than two sockets, where the exact socket
waits only on the shared link. So one connection over QUIC keeps, on the fallback, a socket a series as today (O:§2's
correction); the WebSocket path gains nothing and loses nothing, but carries the two-series code beside it.

### Bytes sent twice at a press (theory)

By design **none**: C stops no stream and re-asks no frame; the fill goes on at the lower rank. P with R sent 4.2-4.6 MB
twice a press on LOSS and DEEP18 (measured, the pause page), the frames of the stopped streams asked again. That is what
C is predicted to save in bytes, beside the press.

## 2 · The trial (O:§5, as written)

* **Arms**, interleaved in a Williams order (`lab/order.mjs`) inside each cell: **REL** the release (two connections, no
  pause); **PR** P with R (`opts={"pause":"stop"}`); **C** the lab's one connection (`lab/exact-race`, ported here from
  `claude/exact-race-run` `6941f78f6`): a relay the page dials once, carrying both series, the exact series' streams at
  quinn priority 1 over the view's 0; the page's session module replaced by `lab/exact-race/one-session.ts`, the exact
  downloader a guest over a `BroadcastChannel`; no pause.
* **BBR on every leg**: both servers at the release's default (`--congestion` default `bbr`, `server/src/transport/tuning.rs`);
  the relay's browser-facing connection with `--congestion bbr` (O:§5: its default at `6941f78f6` was `cubic-restart`);
  the relay's connections to the servers send only FoD messages, server to relay is the servers' BBR on loopback.
* **Forms** on the link relay (`lab/scripts/link_impair.py`), the pause run's: CLEAN 90 Mbit/s, 1 ms, 300 packets; LTE 50,
  19 ms, 3 300 packets, 0.1 % loss; LOSS 20, 20 ms, 200 packets, Gilbert-Elliott mean 1 %; DEEP18 18, 23 ms, 800 ms queue.
  Under C the link carries one UDP flow, under REL and PR two; C's relay sits behind the link, on loopback to the servers.
* **Cells**: nearby **X** (the press 1 s after frame 0 shown, during the window's fill: O:§5's cell) and nearby **XJ** (the
  press, then J1 to the last frame 100 ms later: O:§5's "a jump slower"). The wider preset is left out: O:§5 names the
  window's fill only.
* **Readings**, the pause run's: the press to *✓ Lossless*; J1; the first picture; the refill end; bytes the view server
  wrote twice (`lab/ranked-deep-cause/log.patch`). Added, as the brief asks: **bytes on the link** (the relay's tally of
  server-to-page bytes on every UDP port of the visit), **bytes sent twice** as above (C's relay re-sends nothing: it
  forwards each server stream once, read), and **the servers' CPU** (user + system time of both server processes over
  the visit, from `/proc`; under C also the relay's, reported apart: a product C has no relay).
* **Rounds**: 12 of each cell, form and arm (three arms repeat their Williams order every 6 rounds, so 12 balance it); a visit with an error or a void link relay is dropped and counted.
* **The interval**: each arm's Δ against REL and against PR, round-paired, median and 95 % bootstrap interval over rounds
  (`lab/exact-pauses/summary.py`, `REF=PR` for the second); "beyond" means the interval excludes zero.

### Predictions (O:§5, quoted) and what refutes building (b)

> C's press during the fill at or under A-with-the-winner's on LOSS and DEEP18, since it removes cause 2 for the whole
> transfer; on CLEAN a tie (the excess there is ≤ 170 ms, mostly the decode, the predictions' inputs). Under 1 % random
> loss, BBR's window is not cut per loss (theory), so C's Cubic-era loss should not repeat.

> **What refutes building (b):** C not faster than A-with-the-winner beyond its interval on at least two of LOSS, DEEP18,
> LTE; or C slower beyond its interval on any cell, the lossy one included; or the view's first picture or a jump slower
> under C. Any of these and two downloaders stay, tuned by P, B or R.

*A-with-the-winner* is PR here.

Added after the pilot, before the counted run (derived): **C slows J1** on XJ, by design as briefed. The exact frame is "first
in line" at `i32::MAX`, so a jump asked 100 ms after the press waits for the rest of it: about its 2.11 MB over the link's
rate, 0.94 s on DEEP18, 0.85 s on LOSS, 0.34 s on LTE, 0.19 s on CLEAN (2 113 277 B × 8 / rate, the series' frame 0; the
pilot's: 1.6 and 3.4 s against REL's 0.9 and 1.0 on DEEP18). Under two connections the jump shares the link with the exact frame
instead. A product C would rank the shown slice's ask above an exact frame the reader left; this stand-in does not, and the
rule reads it as written. **The first picture**: C's relay adds a hop this page cannot separate; if the first picture is
C's only refuting term, the verdict says so. Added by this row before the run (theory): bytes sent twice under C 0 on every cell;
bytes on the link under C under PR's by about PR's twice-sent 4.2-4.6 MB on LOSS and DEEP18; the servers' CPU within noise
of REL's (the same frames sent once).

### The advocates, before any run (2026-12-23)

One advocate for C and one for two connections, each a session that wrote none of the arms, read the port, the runner and
this page. What each required, and what was done:

* **For C: the relay flattened the view server's ranks.** Since 2026-12-02 the server sends a stream a frame, fill frames
  ranked `-seq` and asked frames `i32::MAX - n` (`server/src/transport/link.rs`); the relay of `6941f78f6` relayed every view
  stream at 0, harmless when it was written (one shared stream then), so quinn shared the link among all of them in turn: frame 0
  late, the jump's ask behind the fill. The pilot showed it (DEEP18, one round, not counted: C's first picture 4.7 s against
  REL's 1.8 s). **Fixed**: the relay ranks the view's streams as the server does: fill frames `-seq` in the order the server
  opened them, a frame the page asked by name (`request_frame`, read from the view's control stream) above every fill frame,
  earlier asks first, and the exact series' streams at `i32::MAX` above both; the page's streams opened in the server's order,
  so stream credit goes to the earlier frame first. A frame both recited and asked is ranked as asked (the server ranks it by
  which path sent it): a difference that can only favour C's jump.
* **For C: the relay's send window.** quinn's default send window shared among a hundred relayed writers lets view bytes take
  window the exact frame would need. **Fixed**: the relay's `--send-window-bytes 67108864`, above the pair's bytes; what is in
  flight stays BBR's.
* **For two connections: CPU like with like.** Under C the lossy leg's work (acknowledgements, retransmissions) is the relay's,
  so the servers' CPU alone flatters C and the relay terminates QUIC twice. **Ruled**: CPU is read both ways, the servers'
  alone (C's lower bound) and the servers' with the relay (its upper bound); if neither bound clears REL, the CPU question is
  not decided.
* **For two connections: link bytes on X only.** An XJ visit ends at the jump's paint, so a faster arm sends fewer bytes.
  **Ruled**: link bytes are read on X cells, the fill done and the refill not capped (`summary.py`).
* **For two connections: the rule's terms, fixed now.** Passing is read on the nearby X press against PR. *Slower* is against
  PR on the X press, J1 (XJ) and the first picture (both cells), and the first picture against REL too, each by
  `summary.py`'s interval. Under C the refill reading's port carries the exact series' bytes too (one UDP flow), against C;
  the refill is reported for C, not ruled on.
* **Found by the pilot, the rig's:** a Playwright route (how `6941f78f6` served C's module) slowed the first picture by itself:
  the release with routes on, 2 823 and 2 680 ms against 1 866 and 1 848 without (DEEP18, two rounds, not counted). **Fixed**:
  C's page comes from a static host of its own (`TREE_ONE`, the same tree with C's module as `dist/session.js`), no route.
  After the three fixes the pilot's C first picture was 2.0 s against REL's 1.8 s on DEEP18 (two rounds, not counted): what is
  left is read as the stand-in's relay hop (theory), not separated by any arm here.
* Not fixed, named: a guest re-dial after a 3 s stall could take the rest of a stream another guest began; no visit here
  re-dials unless it fails, and a failed visit is a miss.

The counted run: `TREE=… DIR=… ARMS=REL,PR,C CELLS=nearby:X,nearby:XJ FORMS=LOSS,DEEP18,LTE,CLEAN RUNS=12 OUT=rows.jsonl
NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/exact-pauses/run.mjs`; `python3 lab/exact-pauses/summary.py rows.jsonl` and
`REF=PR python3 lab/exact-pauses/summary.py rows.jsonl`.

## Fixtures and limits

* `dbts_b1-q8-g8` (50 frames, 2560 × 3328, 10-bit) and its exact series `dbts_b1`, coded by `scripts/demo-series.sh`
  here; one series.
* Headless Chromium (Playwright's), software decode, one 4-vCPU cloud container: browser and servers on CPUs 0-2, the link
  relay on CPU 3 at FIFO priority, C's relay on CPUs 0-2. Times are this container's, between arms interleaved on it.
* **A stand-in**: C adds a loopback hop (the relay terminates the page's QUIC and re-sends each stream) and a
  `BroadcastChannel` hop to the guest downloader (`lab/exact-race/README.md`, "What a product C would be and this is not").
  Its number is the mechanism's, never a reader's wait. No phone, no radio, no lab host.

## Results

**Measured** 2026-12-23 14:20 to 14:48 UTC, after this page was pushed at `af399a59a`; the trees ran were `af399a59a` with
`log.patch` and the lab-levers build (`TREE`), and the same commit with C's module as its `dist/session.js` (`TREE_ONE`).
288 visits, 12 rounds of each cell, form and arm: **no error, 73 void** (the link relay's `--self-timing` p99 over its bound),
dropped. The voids fall on every arm, most on LTE: REL 19, PR 33, C 21 of 96 each. PR voids most, but its voided presses do
not differ from its kept ones (LOSS X: 1 212-1 320 ms voided against a kept median of 1 259; measured), so no sign the voids bias
it. LTE X kept 6, 4 and 3 visits of 12 (REL, PR, C), and a top-up of six more
LTE rounds, run after the count and not in the rule, voided 20 of 36 more. **LTE X is not read**: two paired rounds. The pause run on
the same rig had none; this run's link relay also counts its bytes (`link_impair.py`, one sum a delivery), checked after the run, LTE X, the release
alone, six visits each: 4 void with the count, 2 without (measured): not the whole cause; this container voids where the pause
run's did not. Rows: [`one-connection-1223.jsonl`](../../../lab/exact-race/rows/one-connection-1223.jsonl), the top-up
[`one-connection-1223-lte-topup.jsonl`](../../../lab/exact-race/rows/one-connection-1223-lte-topup.jsonl); summaries
[against REL](../../../lab/exact-race/rows/one-connection-1223-vs-REL.txt), [against PR](../../../lab/exact-race/rows/one-connection-1223-vs-PR.txt),
[LTE with the top-up](../../../lab/exact-race/rows/one-connection-1223-with-lte-topup-vs-PR.txt). Each figure: the median Δ in ms,
round-paired, its 95 % bootstrap interval, n paired rounds; negative is faster. Fixtures and limits below.

**The press, nearby X** (the rule's cell):

| form | C against PR | C against REL | PR against REL |
| --- | --- | --- | --- |
| LOSS | +375 [−93, +656], n 7 | **−659 [−1 171, −573]**, n 10 | **−1 314 [−1 402, −1 244]**, n 7 |
| DEEP18 | +3 [−395, +109], n 10 | **−664 [−855, −571]**, n 11 | **−662 [−901, −506]**, n 10 |
| LTE | not read (n 2) | not read | not read |
| CLEAN | −19 [−133, +13], n 8 | −53 [−189, +1], n 9 | — |

**J1, XJ** (the jump 100 ms after the press): C slower against PR on every form, DEEP18 **+821 [+760, +1 329]**, LOSS **+1 346
[+1 013, +1 506]**, LTE **+116 [+95, +327]** (n 4; with the top-up +134 [+95, +327], n 5), CLEAN **+127 [+6, +206]**; against REL +811 DEEP18,
+896 LOSS, +378 LTE, CLEAN a tie. Against the derived 0.94, 0.85, 0.34 and 0.19 s: inside the measured interval on DEEP18 (0.82)
and CLEAN (0.13); under it on LTE (0.12, the interval excludes 0.34); over it on LOSS (1.35), the exact frame's losses
retransmitted first.

**The first picture**: C slower than PR on X DEEP18 **+102 [+11, +298]** and X LOSS **+182 [+25, +291]**; than REL on X LOSS **+134
[+21, +293]** and X CLEAN **+54 [+6, +175]**; ties in every XJ cell. Before any press C acts on nothing but the relay's hop (read).

**The refill end**: C sooner than PR on LOSS −603 [−1 181, −199] and DEEP18 −542 [−878, −380], later on CLEAN +822 (its port
carries the exact frame's bytes too under C, as written above: not ruled on); against REL later, +484 LOSS, +170 DEEP18.

**Bytes sent twice**: C **−4.18 MB** against PR on LOSS and DEEP18 (PR 4.18 MB, C 0 in the median). Against REL C ties but is not
the predicted 0: view frames were written twice in 23 of C's 36 kept X visits (LOSS 7 of 11, DEEP18 9 of 12, CLEAN 6 of 10,
LTE 1 of 3), one to three frames, up to 1.39 MB, a visit (measured; theory: a fill frame ranked
under the exact frame waits past its deadline and is asked again; not traced). **Bytes on the link** (X, fill done): C ties PR on
LOSS and DEEP18 (−0.71 and −0.36 MB, intervals across zero) and REL on DEEP18 and CLEAN; +0.70 MB [+0.00, +1.18] over REL on LOSS.

**CPU** (s of user and system time a visit): the servers alone, C lower than REL on every X cell (LOSS −0.24 [−0.28, −0.20],
DEEP18 −0.06, CLEAN −0.03); the servers with C's relay, higher on DEEP18 +0.13 and CLEAN +0.10, a tie on LOSS. One bound below,
one above: **the CPU question is not decided**, as ruled.

### The predictions against the run

* Held: C ties PR on CLEAN; C's press beats the release on LOSS and DEEP18 by about what PR does on DEEP18; bytes sent twice fall
  from PR's 4.2 MB; C slows J1 by about the exact frame's transfer (derived after the pilot, before the count).
* Refuted: **C at or under PR on LOSS and DEEP18** (O:§5): a tie on both, LOSS's median 375 ms behind; **bytes sent twice 0** under
  C (view frames, up to 1.39 MB, in 23 of 36 kept X visits); **link bytes under PR's by its twice-sent bytes** (ties); **the servers' CPU within noise of
  REL's** (lower without the relay, higher with it).

### The verdict, by O:§5's rule (scope: this container, the link relay, `dbts_b1`, a stand-in)

* **Building (b) is refuted on the press alone.** The rule's first term: C is not faster than PR beyond its interval on
  LOSS (+375 [−93, +656], n 7) or DEEP18 (+3 [−395, +109], n 10) (measured); LTE is not read, and even a gain there would be one
  of three, the rule asks two. "Any of these and two downloaders stay, tuned by P, B or R" (O:§5).
* **Still a tie without the relay's hop** (derived): taking the hop's cost as C's first-picture cost against PR on the same cell
  and subtracting it, interval shifted by that median, LOSS +375 − 182 = +193 [−275, +474], DEEP18 +3 − 102 = −99 [−497, +7].
  Both cross zero.
* **J1 is the briefed design's further cost**, not the verdict's ground: C slower than PR beyond its interval in every form,
  because the exact frame holds "first in line" after the reader leaves. A product ranking the shown slice's ask above that frame
  would remove it, and owes no trial: X has no jump, so no ranking of a later ask changes the press term, which alone refutes (b).
* **The first picture is the stand-in's**: +0.10-0.18 s against PR in two X cells, before any press, where C acts on nothing but
  the relay's hop, which a product (b) would not have (theory, not separated here). Not counted against (b).
* **What the trial shows of the mechanism**: one connection, the exact frame ranked first, takes the press about as far as the
  pause that stops its streams (PR), without PR's 4.2 MB sent twice, and costs every jump made while the exact frame is in flight
  as much as the exact frame's transfer, because "first in line" holds whatever the reader does next.
* **Re-checked for losing to its build** (CLAUDE.md §Measurement): the three build defects the advocates and the pilot found were
  fixed before the count. J1's cost is the briefed design, not the build, and not the verdict's ground (above). The hop's possible
  cost on the press is subtracted above (derived): the verdict stands without it.

### For the owner

The question was whether the lossless picture could come faster if the view and the lossless series shared one connection, with
the lossless frame always first in line, so the separate lossless downloader could go. On the emulated links, one connection does
make the lossless press faster than today's release, by about 0.65 s on the lossy and the deep-buffered link. But it is no faster
than the fix already measured, pausing the view's download and cancelling its queued streams, and that stays true after allowing
for the extra hop the trial's stand-in adds. That alone settles it. As built to the brief it also makes the reader's next move
slower: a jump to another slice right after pressing *Lossless* waits about 0.1 s longer on the clean and LTE-like links and 0.8
to 1.3 s on the deep-buffered and lossy ones, because the lossless frame keeps its place at the front even after the reader has
left it. Letting the jump go first would remove that cost but could not make the press faster, so it would not change the answer.
It does save the 4 MB that the pause re-downloads per press. So the two
downloaders stay; the choice in front of you is still the pause with its streams stopped against the release, now with this
beside it: one connection is not a better route to the same gain. Measured in one cloud container on an emulated link with a
stand-in relay, not on a phone.

## Fixtures and limits (the run)

As §Fixtures and limits above, and: Playwright's Chromium 159.0.8154.112 (the pause run's); 73 of 288 visits void, LTE X not read;
the top-up is outside the rule and changes no term of the verdict; C's relay on CPUs 0-2 beside the browser and the servers.
