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

## Under the new goal: one downloader for its simplicity (theory, 2026-12-23)

Row EXACT-ONE-DOWNLOADER-THEORY (`claude/work-ledger:docs/queue-measure-2026-12-22.md`), 2026-12-23, nothing built or run.
*The owner, 2026-12-23:* "One downloader is wanted for its simplicity: the exact frame usually sooner, the frames behind it
later, and that delay is accepted; shortening the exact frame's wait once it is asked for may be worth more still." The
verdict above was given by a rule about speed alone, under which a tie loses; under this goal **a tie with less to run
wins**. The rows above stand; only the verdict is judged again here. *Decides:* the design to trial next. Labels as at the
top; **read** is code at `d3d7d3a6d`. Corrected before the trial row by its two advocates (below).

### 1 · What is simpler, counted honestly

Five shapes. (E) is the one not studied before: the exact frames served as **further indexes of the view's own series**,
`N..2N−1` beside the view's `0..N−1` (N the frame count), on the view's URL and session. The client already has one such
grammar: a level series' rests at `index ≥ F` (`downloader.js:269-283`, `cfg.levels.frames`); it is another delivery
(`?delivery=level`, its own series), never paired, so the two grammars do not meet.

| at run time (read; C and E theory) | today (REL) | two connections, the fill's streams stopped (PR) | one connection naming both series (C as a product) | one worker, two connections | **E: exact frames as further indexes** |
| --- | --- | --- | --- | --- | --- |
| downloader workers | 2 | 2 | 1 | 1 | 1 |
| sessions = QUIC connections = congestion controllers | 2 | 2 | 1 | 2 | 1 |
| admission places a page (16 an address, `admission.rs:9`) | 2: 8 pages | 2: 8 pages | 1: 16 pages | 2: 8 pages | 1: 16 pages |
| decoders | the AV1 pool + 1 OpenJPH | the same | the same | the same | the same: the exact frame is HTJ2K, the view AV1 |
| server sessions; bundle files open | 2; 2 | 2; 2 | 1; 2 | 2; 2 | 1; 2 under one name |
| caches of coded frames | 2 keys | 2 | 2 in one worker | 2 in one worker | 1 key, indexes `0..2N−1`; where OPFS refuses, one `MEMORY_BYTES` (256 MiB) for both: half today's room, the exact frames (2.11 MB each) taking it from the view's (a cost, below) |
| a series on the wire | no (the URL) | no | yes: every message and media stream | no | no: `request_frame` names `N+i` |
| what keeps the exact frame first | nothing: two flows fight | the pause, and the fill's streams stopped | the server's ranks, one controller | nothing: two flows fight | the server's ranks, one controller (§4) |
| over the WebSocket | a socket a series | the same | a socket a series (§1 above) | the same | a socket a series: the same URL dialled twice, two sessions there (§4) |

**Code** (read where a count is given, else theory). Today's second downloader is 30 lines (`viewer.js` `connectExact`,
`View.connectExact`, `view-worker.js` `connectExact`: §1 above); the pause is about 35 lines across `downloader.js`,
`controller.js`, `view-worker.js` and `viewer.js` beside `frame-session.ts`'s `endStream({ stop })` (a grep, an indication).
**PR** keeps both and moves the lab key `pause: stop` into the product. **C** removes the 30 and adds a series to the FoD
messages, the envelope, `wire.ts`, the WASM and native clients, a server session over two stores and `downloader.js`'s state
made one a series: a net addition (§1 above). **One worker, two connections** removes a worker and nothing on the wire: the
press still needs PR's pause, so it is PR plus a refactor, dominated. **E** removes the 30 and the pause, adds no field to
any message, and changes these (each read against what it holds today; sizes theory, counted by the build row):

| part | today (read) | under E |
| --- | --- | --- |
| **ingest** | writes the exact bundle and, beside it, `<stem>-q<Q>-g<G>[-cut].sbnd` with `exactSeries` its stem (`docs/av1/payload-format.md` §Optimal quality) | no new bundle; it writes the **pair's digest** (below) |
| **the store** | `FrameStore` is one file and one index (`frame_store.rs:27`); the io_uring reader and the read-ahead advice take one `store.file()` (`read_path.rs:239,268`); a bundle carries its metadata (`series-bundle` `ParsedLayout.metadata`) | opened on the view's bundle, reads `exactSeries` there, opens the exact bundle beside it once; an index `N..2N−1` into the second file; the readers and the advice take the file of the index; the bundle opened at the session's start, as today's exact session opens it at the pair's dial |
| **the pair's check** | `checkPair` in the page (`pair.js`) | also at the server's open: the same fields, once |
| **the series' identity** | two URLs, two `?digest=`; `pairs` checks one bundle (`series_tree.rs:205`); the view's own id under the serving grammar is open (`docs/lines/metadata.md` item 7) | one URL and one `?digest=` defined over both bundles: a new definition, written at ingest, and WIRE §Naming the series changed |
| **the planner** | `fill_range` reads an absent `to` as the last frame (`planner.rs:154-158`); `{}` is the whole series (WIRE §FoD messages) | a fill capped at `N−1` on a paired series, so `{}` keeps meaning the view; `request_frame` reaches `2N−1` |
| **the ranks** | asks `i32::MAX − n`, earliest first, above every fill (`link.rs:215`) | a band for asks `≥ N` between the view's asks and the fill (§3) |
| **the send** | `Media::send` opens a frame's stream, ranks it and awaits its whole write before the session takes the next ask (`link.rs:130-135`); a task a frame then awaits its finish (`:141-148`) | an ask's write moved into that task, so the next ask's stream opens while an exact frame waits for room (§2); a fill's write still awaited, the planner's bound; about 6 lines changed, none removed (theory). Its test, for the build row: on a loopback quinn pair with a send window smaller than a frame, a second ask's stream opens and its bytes arrive before a first ask's write has returned; fails with the write awaited |
| **the memory cache** | `MEMORY_BYTES` a series (`cache.js:5`): 512 MiB for the pair where OPFS refuses | one key's 256 MiB for both, or the bound doubled for a paired series (one line); either is counted by the build row |
| **the envelope** | "the series' metadata names the codec" (WIRE §The envelope) | the codec by index range: `≥ N` HTJ2K |
| **digests** | the exact series' `digests.frames[i]`, the view none | frame `N+i` checked against `digests.frames[i]` |
| **the downloader** | one decoder kind; `isKey`, `wholeGroups` and `cfg.frameCount` group every index (`downloader.js:125-142`); `owedAsks()` counts every ask against `askDepth` (`:454,475`); the ask ends the fill and the rest is asked again at the head (`:462`) | the decoder by index (`≥ N`: the one OpenJPH decoder, started with the downloader); indexes `≥ N` kept out of the groups and of the owed count; an ask `≥ N` does not end the fill (§4) |
| **the controller** | `exactClient.requestFrame(i)` (`controller.js:423`), `#pauseFill` | `client.requestFrame(N + i)`; no pause |
| **design.md §Rules** | "A frame is (series, index, metadata version)"; "the controller asks the exact series' downloader itself" | both rewritten |

So E is the one-downloader shape with no new field on any message: one worker, one session, one admission place, no pause.
It is not a small build: the store over two files, the pair's digest, the planner's cap, a rank band, an ask's write out of the session's
loop and the downloader's index ranges (theory). Whether that is less than PR's pause, kept, is what a tie in the trial would leave to the owner, with
both counted.

### 2 · The exact frame's wait once asked, part by part

Fixtures: `dbts_b1`'s frame 0, 2 113 277 B exact, on the four forms (§2 above); this container's rows. The PR and REL press
medians, nearby X: the pause run (`lab/exact-pauses/rows-1222.jsonl`) / this trial (`one-connection-1223.jsonl`), measured.

| part | CLEAN 90 Mbit/s, 2 ms | LTE 50, 38 ms | LOSS 20, 40 ms, 1 % | DEEP18 18, 46 ms | label |
| --- | --- | --- | --- | --- | --- |
| the request's trip and the first byte's (one base round trip) | 2 ms | 38 | 40 | 46 | derived (the link relay's delay, each way) |
| its own bytes over the rate | **188** | **338** | **845** | **939** | derived (2 113 277 B × 8 ÷ rate) |
| decode, one OpenJPH decoder | 42 (phone 70-144) | 42 | 42 | 42 | measured, cloud, `dbts_b1` ([`exact-unasked.md`](exact-unasked.md) §3.1); the phone's derived ([`a-slice-asked-exact.md`](a-slice-asked-exact.md) §1) |
| the floor: the three above | 232 | 418 | 927 | 1 027 | derived |
| the standing queue (the view session's smoothed round trip at the visit's end less the base) | about 20 | 15-25 | 70-80 | 100-125 | measured (`rtt_us`, median), derived |
| what is left over the floor under **PR** (bytes ahead, repair of a loss, slow start, the check, the paint) | 93 / 122 | 188 / 150 | 344 / 332 | 365 / 459 | derived: PR 325 / 354, 606 / 568, 1 271 / 1 259, 1 392 / 1 486 |
| the same under **REL** | 171 / 144 | 181 / 181 | 1 681 / 1 670 | 1 265 / 1 071 | derived: REL 403 / 376, 599 / 599, 2 608 / 2 597, 2 292 / 2 098 |

* **The largest part on every link, once the fill is out of the way, is the frame's own bytes over the rate**: 53-67 % of
  PR's press (derived). Under REL the bytes ahead and the second flow's fight are larger still on LOSS (1.7 s) and DEEP18
  (1.1-1.3 s); on CLEAN and LTE REL is within −0.01 to +0.08 s of PR (derived from the medians; measured ties). On a phone
  the decode is 70-144 ms, under a fifth of the floor on every form but CLEAN.
* **Not separated by any row**: the check (XXH3 of 17 MB of samples), the paint and slow start sit in CLEAN's 93-122 ms;
  repair of a loss in LOSS's ~260 ms above its queue (theory: about 1 % of ~1 700 packets, ~17 losses, each at least a round
  trip when it falls at the tail). Neither is quoted as a part.
* **A part one session adds: the serial send** (read; corrected 2026-12-23 by the page's review, which found it holds J1 as
  well as the press). `Media::send` awaits the whole `write_frame` before the session takes the next ask (`link.rs:130-135`),
  and quinn takes a write only while there is room: "Returns the maximum amount of data this is allowed to be written on the
  connection … `(self.max_data - self.data_sent).min(self.send_window.saturating_sub(self.buffered_data))`" (quinn-proto
  0.11.19, `connection/streams/state.rs`, `write_limit`), the release's `send_window` quinn's default, `8 * STREAM_RWND` =
  10 MB (`config/transport.rs`), `buffered_data` the bytes written and not yet acknowledged. Two sessions do not have it: the
  exact session's sender is idle. C's relay did not either: it forwarded streams at once, with a 64 MiB send window (§2 above).
  Under E it has two terms:
  * **an ask behind a fill frame's blocked write** (the press, and J1 under a fill that resumes): at most that frame's bytes
    over the rate, 461 127 B on `dbts_b1` (7 378 024 B ÷ 16, measured): **41, 74, 184, 205 ms** on CLEAN, LTE, LOSS, DEEP18,
    about half that on average (derived), and only when the fill alone has filled the window;
  * **an ask behind the exact frame's write** (J1): without a change, the time for 2.11 MB of room, up to its bytes over the
    rate less the 100 ms to J1, **+0.09, +0.24, +0.75, +0.84 s** over PR (derived: 188, 338, 845, 939 − 100 ms), the order of
    C's measured fault, when the window lacks room for the exact frame at the press. E therefore takes the ask's write out
    of the session's loop (§1, *the send*): the exact frame then holds no later ask, and this term is 0 by construction.
  **Is the window full at the press?** Read from rows, not measured directly. On C's one session, nearby X and XJ, 16 to 21
  fill frames, 7.38 to 9.70 MB, had begun their writes before the exact ask (`aheadBytes`, every C row of
  `one-connection-1223.jsonl`, measured): the client's run, which bounds the writer under per-frame streams
  ([`docs/adr/stream-shape.md`](../../adr/stream-shape.md), measured). Under 10 MB, so a fill frame's write never waited for
  the send window on these cells (derived). By the press, frame 0 and at least 1 s of transfer at PR's press goodput (2.11 MB
  over its median: 6.5, 3.5, 1.66, 1.52 MB/s) are acknowledged, so the bytes buffered are at most 9.70 − 0.46 − 1.66 = 7.58 MB
  on LOSS and 7.72 MB on DEEP18, less on CLEAN and LTE, and at the typical 7.38 MB at most 5.4 MB on any form (derived):
  room for the 2.11 MB exact frame on every form, by 0.17 MB at the worst row (DEEP18) and about 2.5 MB at the typical one. So on the trial's cells both terms are
  **predicted 0**, and the review's premise that the window is full during a fill does not hold for `dbts_b1` nearby; it
  holds where a client's run exceeds about 10 MB less an exact frame (theory). **Not read**: Chromium's connection credit
  (`max_data`), which could bind first; and whether that margin holds on this container. Both are
  the pilot's first reading (§5), before the count.

**Every lever, by the part it moves** (the image stays bit-exact; its encoding is not a lever):

| lever | part it moves | what it can take (derived from the table) | cost | under E |
| --- | --- | --- | --- | --- |
| the fill's owed streams stopped on the same connection | bytes ahead in the server | the gap REL−PR: 1.3 s LOSS, 0.6-0.9 s DEEP18, none on CLEAN, LTE (measured) | 4.2-4.6 MB sent twice a press (measured) | not needed: on one connection the ask ranks above the fill's buffered streams, which is what C measured (ties PR, 0 MB twice) |
| the fill kept behind the ask, not ended and asked again | bytes sent twice | what the server had buffered of the ended run: up to the receiver's 6 MiB (WIRE §An ask during a fill, *Proposed*) | a lab flag that exists, `fill_resumes` (`planner.rs:70-72`) | **used**: an ask `≥ N` goes before the fill and the downloader asks nothing again |
| a send window that lets an ask in while a fill frame is blocked | the serial send above | the wait for one fill frame's room, 41-205 ms at most (above) | B tied on the press and slowed jumps (measured, the pause page) | the release's window, not tuned: predicted not to bind on the trial's cells; the exact frame's write taken out of the loop instead (§1, *the send*); both terms read (§5) |
| less queued ahead (a smaller standing queue) | the queue | at most the queue: 20 ms CLEAN to 100-125 ms DEEP18 | as B | as today: BBR on every leg |
| a decoder ready | decode, its start | the decoder's start, not its 42 ms; not measured | 4.3 MB a decoder idle (`claude/idle-decoders` `823a5b45f`, `dbts_a1`) | the OpenJPH decoder started with the downloader |
| **asking before the press**, when the reader rests on a slice | **all of it**: trip, bytes, repair, decode | the whole floor and the gap, if the dwell outlasts them (0.2-1.3 s after the trigger on short round trips, [`exact-unasked.md`](exact-unasked.md) §1) | one exact frame a dwell with no press: 2.11 MB, 4.6 view frames on `dbts_b1`; 0.05-0.50 of the exact series' bytes for dwells on 5-50 % of slices (exact-unasked §3.4) | one `request_frame(N+i)`; under E it holds the fill back for its transfer, where two connections only share the link: a cost the owner accepts for a press, not yet for a dwell |
| first bytes first | the server's buffered bytes | already so on one connection: quinn sends "data from streams with higher priority … before data from streams with lower priority" (§1 above) | none | the ranks (§3) |

So once the fill is out of the way **the press is at its floor plus 0.1-0.46 s** (derived, this container; under E plus the
serial send's first term, predicted 0 on the trial's cells, at most 41-205 ms where the fill fills the window), and the floor is
mostly the frame's own bytes, which no ranking moves. The one lever left on the largest part is asking before the press, a
separate decision (its trigger needs a reader's scroll log, exact-unasked §2); not an arm here, since `#askExactAhead`
(`controller.js:402-411`) would serve both shapes alike.

### 3 · What the others pay

**Behind the exact frame** every later fill frame waits its bytes over the rate: 0.19 s CLEAN, 0.34 LTE, 0.85 LOSS, 0.94
DEEP18 (derived): the delay the owner accepts.

**The one real fault**: a jump after the press waits behind an exact frame the reader has left, J1 +0.12 to +1.35 s against
PR (measured, above), because C held the exact frame at `i32::MAX`, above every ask. Three cures:

| | rank by the slice shown now | stop that stream | **a band for exact asks: below the view's asks, above the fill** |
| --- | --- | --- | --- |
| what changes | the newest ask first, or a message that re-ranks a stream | the downloader stops the exact frame's stream (`STOP_SENDING`) when the reader leaves its slice | `take_ask_priority` ranks an ask `≥ N` under every view ask and over every fill frame |
| wire, server, client | both; newest-first breaks a group ask's order (G pipelined `request_frame`s, key frame first) and the rule "the server does not reorder" (`design.md` §Rules) | the wire has it ("a stop on a media stream ends that stream only … The server drops the rest of that frame, counts it served", WIRE §FoD messages); the client does not: `endStream({ stop })` stops only streams no one waits on (`frame-session.ts:197,298`), so a cancel on `requestFrame`, its release in the downloader and a third outcome in `#fetchExact` are new | server only, a few lines; asks keep their order inside each band |
| sent for nothing | nothing | what left before the stop arrives (half a round trip late): about the press-to-jump time × the rate plus what is in flight, up to the frame (100 ms: 1.1 MB CLEAN, 0.63 LTE, 0.25 LOSS, 0.23 DEEP18, derived); a reader who comes back pays 2.11 MB again | nothing; the exact frame finishes after the jump and is kept |
| J1 waits for | nothing of the exact frame's | its bytes in flight and in the queue, and the stop's round trip | its stream's opening, then its bytes already in flight and in the queue (≤ the standing queue, 20-125 ms, derived). The opening waits for the exact frame's write unless that write is out of the session's loop (§2: +0.09 to +0.84 s where the window lacks room for it, predicted 0 on the trial's cells), and for a fill frame's blocked write (at most 41-205 ms, predicted 0 there) |
| the press waits for | — | — | view asks already sent and not yet out (at a press the reader rests: few) |

**The band is the simplest**: server only, no wire, nothing thrown away, and it keeps the frame for a reader who returns.
It cures J1 only with the ask's write out of the session's loop (§1, *the send*): a rank orders bytes already written, and
J1's stream does not exist while the session awaits the exact frame's write.
None of the three helps over the WebSocket's one ordered stream, where whatever was written goes out in order: there E
keeps a socket a series, the same URL dialled twice (§1 above concluded so for C).

### 4 · The best design, and what would refute it

**E: the exact frames as indexes `N..2N−1` of the view's series**, paired by the server from `exactSeries` at open, one
downloader and one session a page on QUIC; the press an ordinary `request_frame(N+i)` in the exact band (under the view's
asks, over the fill); the fill kept behind it (`fill_resumes` for asks `≥ N`, nothing asked again); no pause; an ask's write
out of the session's loop, so the exact frame's write holds no later ask; the OpenJPH decoder started with the downloader;
on the WebSocket, two sockets to one URL.

Predictions (theory; C is not E's reference: C ranked the exact frame over every ask and its relay had no serial send): the
press **ties PR** on every form (one controller, the exact frame over the fill's buffered bytes, as C measured; the serial
send's first term predicted 0 on these cells, §2); **J1 ties PR** (its stream opens on arrival, the exact frame's write being
out of the loop and no fill frame's write blocked on these cells, §2; it then waits for the exact bytes in flight); the first picture **ties
REL** (one dial at load, not two, against one more bundle opened at the session's start); bytes sent twice **near 0** on X
(nothing re-asked); the servers' CPU at or under REL's (one session). **Refuted by**: E's press or J1 slower than PR beyond
the margin (§5) on any decided form; or the first picture slower than REL beyond it; or link bytes on X above PR's beyond
their interval. Any of these and the verdict above stands: two downloaders, PR the owner's choice. **The premise**: if the
pilot reads a fill frame's write blocked for room at the press or at J1 (§5), the 0 above is wrong for this rig, and the
prediction becomes E slower than PR by up to that term (41-205 ms; over the press margin on every form at its bound), said in
the trial's page before the count; the rule then reads it as written.

### 5 · Its trial, pre-registered here

Appended as row EXACT-ONE-DOWNLOADER-TRIAL and its review; it waits on the review of this section's corrections (the
serial send, the LTE rounds). Built first under lab keys, the release's defaults unchanged: §1's parts for E (the store's
pairing a lab flag of `series-server`, the fill cap, the exact band, `fill_resumes` for asks `≥ N`, an ask's write out of the
session's loop with §1's test, the downloader's index ranges, the controller's `N+i`). Its page cites this section and is pushed before the first
counted visit. QUIC only: the WebSocket not trialled.

* **Arms**, Williams order (`lab/order.mjs`): **REL**, **PR** (`pause: stop`), **E**, the release's send window on every
  server. Not an arm: PR with its exact stream stopped on leaving (the two-downloader advocate's): it needs the per-ask cancel
  §3 counts, and the rule reads J1 against PR as it is; owed if E fails J1 against PR.
* **Cells**: nearby **X** (the press 1 s after frame 0 shown) and **XJ** (the press, then J1 100 ms later). The rig of §2
  above, the same forms, BBR on every leg, no relay; the link relay without its byte count, the bytes read from quinn's
  connection stats.
* **Readings**: the press to *✓ Lossless*; J1; the first picture; the refill end (reported, not ruled); bytes sent twice;
  bytes on the link (X, fill done), against PR and against REL; the servers' CPU; under E, for the press's ask and for J1's
  each, its arrival, its stream opened and its write returned, and every fill frame's write that took over 1 ms, with
  `cwnd` and `rtt_us` (`link.rs:71-73`) and quinn's `frame_tx.data_blocked` (sent only when the peer's credit binds: "Only
  report blocking on the peer's limit, not on our own send window", quinn-proto's `write`): the serial send's two terms (§2).
* **The pilot**, before the count, its findings written here first: (1) **the premise**: E, each form, X and XJ, three
  visits each; a fill frame's write blocked at the press or at J1, or a `data_blocked` sent, makes §4's 0 wrong for this rig
  and the prediction is restated before the count (§4, *The premise*). (2) **LTE's voids**: each arm, LTE X and XJ, twelve
  visits, the link relay's byte count off; the void's cause looked for in the relay's self-timing by arm and by time, and
  removed before the count if it is the rig's and not an arm's. Its keep rate *k* by arm sets LTE's cap: the smallest
  multiple of 6 rounds at or over 8 ÷ (*k*<sub>E</sub> × *k*<sub>PR</sub>), so 8 paired kept rounds are expected (derived,
  voids taken as independent between arms). At the last run's rates (PR 4 of 12, E taken as C's 3 of 12) that is **96 rounds**
  (8 ÷ 1/12), about 576 visits and an hour at that run's 5.8 s a visit (derived). A cap over 96 rounds names LTE **not
  decided** on this container before the count, and LTE is not run past the pilot.
* **Rounds**: 12 of each cell, form and arm; then, form by form, rounds added in the same order while any ruled interval
  against PR is wider than twice its margin, up to 48 rounds a form (LTE: also while short of 8 paired kept rounds, up to the pilot's cap); voids counted by arm and form.
* **The rule** (a tie with less to run wins): the margin is **10 % of the reference arm's median** in the same cell. E is
  proposed to the owner as the product's design if, against PR, the upper end of its 95 % interval is under the margin on
  the press (X) and on J1 (XJ); the first picture the same against REL; link bytes on X not above PR's beyond their
  interval; on each of LOSS, DEEP18, LTE and CLEAN. A form short of 8 paired kept rounds, or whose interval stays wider than
  twice its margin at its cap, is **not decided**: the verdict holds on the forms decided and names the rest.
* **Against the release** the same readings, reported: E is predicted faster on LOSS and DEEP18 as C was.
* **Fixtures and limits** as §Fixtures and limits above, less the relay: one container, headless Chromium, software decode,
  the link relay, `dbts_b1`; a mechanism's numbers, never a reader's wait.

### The advocates, before the trial row (2026-12-23)

One advocate for one downloader and one for two, each a session that wrote none of this, read the first draft (`4abf1508d`)
against the code. What each required, and what was done:

* **Both: E is not "C without the relay's hop".** Under E the ask ends the fill and the downloader asks the rest again
  (`planner.rs:96-98`, `downloader.js:462`), re-sending what the server had buffered, a cost C never paid; and the ask ranks
  under earlier asks, where C held `i32::MAX`. **Fixed**: E keeps the fill (`fill_resumes` for asks `≥ N`), its rank is the
  band (§3), C is no longer its reference (§4).
* **Both: "no wire, no planner" understated.** `{}` and an absent `to` reach `2N−1`; the envelope's codec is the series';
  the store's readers take one file; `pairs` and `?digest=` are one bundle's; the downloader groups and counts `N+i` as view
  frames. **Fixed**: §1's table counts each.
* **Both: the stop is not built.** `endStream({ stop })` skips asked frames. **Fixed**: counted in §3; the band (the
  one-downloader advocate's third cure) chosen instead.
* **One downloader: the serial send.** **Fixed**: a part in §2, a reading in §5.
* **One downloader: the rule could fail E on the rig.** **Fixed**: rounds added while an interval is wider than twice its
  margin, an unread form not decided rather than failed, the link relay's byte count off.
* **Two downloaders: PR with a stop on leaving as an arm.** **Not taken**, with the reason in §5.
* **Two downloaders: the WebSocket.** **Fixed**: two sockets there (§1, §3); the trial QUIC only.
* Minor, fixed: 53-67 %; REL−PR on CLEAN and LTE; DEEP18's 0.6-0.9 s; the decoder started with the downloader; the bundle
  opened at the session's start; the levels precedent; link bytes against REL too.

### The review, before the trial (2026-12-23)

A blind review read this section at `d9e6158a4`; its findings are corrected in place above:

* **B1, the serial send holds J1 too** (`link.rs:130-135`): a rank orders bytes already written, and J1's stream is not
  opened while the session awaits the exact frame's write. **Fixed**: E takes an ask's write out of the session's loop (§1,
  *the send*, with its test); §2 gives both terms with their sizes and bounds (the press's: one fill frame over the rate,
  41-205 ms); the premise that the window is full at the press is read from rows (§2: not on these cells, by 0.17 MB at the
  worst row, Chromium's credit not read) and made the pilot's first reading (§5); §3's J1 row, §4's predictions corrected.
* **M1, §5 unlikely to read LTE** (about 4-5 paired rounds at the last keep rates). **Fixed**: the pilot looks for the void's
  cause and sets LTE's cap from its keep rates (§5).
* m1, E's memory cache where OPFS refuses holds half today's room: **named** in §1 with its one-line alternative. m2, the
  trial waits on this correction's review: **said** in §5.

### For the owner (under the new goal)

You asked whether one downloader can win on simplicity once a tie counts as a win. Of the ways to get there, one stands out:
serve the lossless frames as extra frame numbers of the view's own series, so the page opens one connection and asks for
"frame 50 + i" when the reader presses *Lossless*. Nothing on the wire gains a field and the separate downloader and the
pause both go, but it is a real build in the server's store, the series' digest and the downloader. The measured
one-connection trial already tied the pause on the press. The jump that it slowed is fixed here by ranking lossless asks
below the view's own asks and above the background fill, and by letting the server start a later request while it is
still handing over the lossless picture (today it waits for each picture to be accepted before it takes the next
request): a few server lines each. On the trial's links the server has room for the lossless picture at once, so that
second change is predicted to matter there not at all; it keeps the design sound where a larger series fills the
server's buffer. On the wait itself: once the fill is out of
the way, most of the lossless wait is the frame's own 2.1 MB crossing the link, which no ordering can shorten; only asking
for it before the press, while the reader rests on a slice, removes that, at 2.1 MB a rest without a press. The next step is
a trial of this design against today's release and the pause, pre-registered above. If it ties the pause, it is your
choice between the two with both builds counted. Theory only, from one container's measured rows, not a phone.
