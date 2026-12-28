# The exact frame behind the fill: does pausing the fill shorten the lossless press?

Row EXACT-PAUSES-FILL (`claude/work-ledger:docs/queue-measure-2026-12-22.md`), 2026-12-22, from `claude/release-v0` at
`524e57ed0`. It runs [`docs/design/exact-behind-fill.md`](https://github.com/dary-dc/wt-pacs/blob/050087d5b/docs/design/exact-behind-fill.md)
§5 (`claude/exact-behind-fill` `050087d5b`, cited *D:line*) as written. Labels: **measured** (this run's rows), **read**
(code), **derived**, **theory**. The presets the design calls *window* and *read-ahead* are named **nearby** and
**wider** since 2026-12-16 ([glossary](../../glossary.md)); same presets.

**This page down to §Results was pushed before the first counted visit**; the commit is cited in §Results.

## The decision

The owner's Amendment 12: the view's downloader pauses its fill while an exact frame is owed. §5 decides whether P (that
pause) goes into the product, and whether B (the view server's send window following cwnd) or R (the fill's streams
stopped at the pause) is added to it, and P′ (the keep part only) in its place under wider.

| outcome | leads to |
| --- | --- |
| P passes §5's rule | P is built into the product as the viewer's behaviour (no lab key); its refill cost goes to the owner |
| P passes and B, or R, adds to P on the same terms | that one with it: B is a flag moved into the product's options (D:95); R is a wire change already made (D:96, `600b96832`) |
| P fails, P with B or P with R passes the rule's terms against the release | owed to the owner as a choice: §5 reads B and R only as additions to P (D:141-143) |
| nothing passes | the press stays as it is; C under BBR (EXACT-RACE re-run) is owed to the owner as a trade-off (D:128-130) |
| P′ beats P on the wider cells | under wider the keep part alone is paused |

## The rule (D:141-146, unchanged)

> P is adopted if the press improves beyond its interval on at least two of LOSS, DEEP18, LTE under window, no cell's J1 or
> first picture is slower beyond its interval, and the view's refill cost is reported, not ruled on (the owner weighs it).
> B, and R, are adopted only if each adds to P on the same terms; P′ against P on the read-ahead cells the same way.
> *The interval (m3)*: each arm's Δ against the release of the same round, cell and press, round-paired; its median and
> 95 % bootstrap interval over rounds, as EXACT-LEVERS' `summary.mjs`; "beyond its interval" means the interval excludes zero.

"Adds to P" is read as the arm's Δ against P, round-paired the same way (`REF=P lab/exact-pauses/summary.py`).

## The predictions

Not written here. They are `claude/work-ledger:docs/queue/EXACT-PAUSES-FILL/predictions.md` at **`ecc286040`**, by a session
that runs nothing (D:146-147). In short: P ties on every window cell (the fill bytes already handed to quinn still drain
beside the exact frame); P with B gains 0.6-0.9 s on LOSS and DEEP18; P with R between them; J1 and the first picture tie;
bytes sent twice zero but for P with R. They cover both readings of the wider press: (a) at 1 s, (b) once the keep part runs.

## The arms, as built

| arm | lab key / server | what it does (read, `claude/exact-pauses-fill`) |
| --- | --- | --- |
| REL | `opts={}` | the release |
| P | `opts={"pause":"fill"}` | from the exact ask to its answer (or failure): the running run is ended with `end_stream` as an ask ends one, what it already wrote still taken; no new run, no keep part; a want whose first frame moved (a step) asks up to D_min frames from its head, never a run; at the answer the want is served again |
| B | the view server with `--send-window-follows-cwnd` | a second server of the same binary on another port; the relay points the page's view port at it |
| PB | P's key, B's server | both |
| PR | `opts={"pause":"stop"}` | P, and each fill stream still owed is stopped (`readable.cancel`, STOP_SENDING): one being read at once, one whose head comes later as it comes, never an asked frame's (R's client route, D:96; the server's half `600b96832`) |
| PK | `opts={"pause":"keep"}`, wider only | P′: only a keep part's run is ended and the keep part held; the decode part goes on |

At the resume every frame not yet in hand is asked again, so a frame the ended run wrote and still had in flight at that
moment is sent twice (read). That is P as built here; a resume that waited for those frames is not built.

## The cells and readings

* **Forms** on the relay (`lab/scripts/link_impair.py`, `lab/read-ahead/run.mjs`'s): CLEAN 90 Mbit/s, 1 ms each way, 300
  packets; LTE 50, 19 ms, 3 300 packets, 0.1 % loss; LOSS 20, 20 ms, 200 packets, Gilbert-Elliott mean 1 %; DEEP18 18, 23 ms,
  800 ms queue. The relay is one queue for both sessions and the page's TCP.
* **Cells**: nearby X (press 1 s after frame 0 shown); nearby XJ (press at 1 s, then J1, the last frame, 100 ms later);
  wider X (1 s, reading a); wider XK (READ-AHEAD-O1's K1 times, CLEAN 1.7, LTE 2.0, LOSS 3.7, DEEP18 3.6 s: reading b);
  wider XJ. Each visit a new browser and relay.
* **Readings**: the press to *✓ Lossless* (the exact frame shown, X and XK); J1 from its step to its frame shown (XJ alone:
  the step leaves the pressed slice); the refill end, the view port's last server→client datagram of 1 000 B or more,
  from the press, once 2.5 s pass without one (capped at 45 s; negative when the fill had already ended); bytes the view
  server wrote twice (`lab/ranked-deep-cause/log.patch`'s log); the first picture (frame 0 shown, from navigation).
* **Order**: Williams over each cell's arms (`lab/order.mjs`), 10 rounds, forms and cells in turn inside a round.
* **Misses**: a visit with an error or a void relay (`--self-timing` p99 over its bound) is dropped and counted in §Results.

## Fixtures and limits

* `dbts_b1-q8-g8` (50 frames, 2560 × 3328, 10-bit, groups of 8, 23 208 296 B) and its exact series `dbts_b1`
  (107 410 091 B), coded by `scripts/demo-series.sh` here.
* Headless Chromium (Playwright's, 159.0.8154.112), software decode, one 4-vCPU cloud container: browser and servers on
  CPUs 0-2, the relay on CPU 3 at FIFO priority. Times are this container's, between arms interleaved on it; none is a phone's.
* The release arm runs the same lab build (`--features lab-levers`, log.patch) with no lever set.
* **No host cell**: this queue file runs nothing on the lab host, so §5's host path (D:133) is left out. No phone, no radio:
  the relay's one queue models a phone's radio queue (theory).
* J1's 100 ms after the press, the refill's 1 000 B and 2.5 s, and the wider press at both times are this row's choices,
  written here before the run.

## Results

**Measured** 2026-12-22 22:30 to 2026-12-23 00:56 UTC, after this page was pushed at `4217b6dac`; the tree ran was
`684b8fc87` with `log.patch`, the lab-levers build. 1 120 visits, 10 rounds of every cell and arm, **no miss, no void
visit**. Rows: [`28c873d82:lab/exact-pauses/rows-1222.jsonl`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/exact-pauses/rows-1222.jsonl); summaries
[`summary-1222.txt`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/exact-pauses/summary-1222.txt) (against the release) and
[`summary-1222-vs-P.txt`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/exact-pauses/summary-1222-vs-P.txt) (against P). Each figure: the median Δ in ms,
round-paired, and its 95 % bootstrap interval; negative is faster. Fixtures and limits as above: one series, one 4-vCPU
container, headless Chromium with software decode, the relay; nothing here is a phone's time, and CLEAN is decode-bound.

**The press, nearby X** (the rule's cells; the release's median in brackets):

| form | P | B | P with B | P with R |
| --- | --- | --- | --- | --- |
| LOSS (2 608) | −40 [−203, +165] | −81 [−314, +122] | **−1 133 [−1 239, −1 007]** | **−1 321 [−1 442, −1 241]** |
| DEEP18 (2 292) | +19 [−292, +402] | +43 [−478, +210] | **−558 [−1 033, −259]** | **−827 [−1 364, −474]** |
| LTE (599) | +17 [−48, +69] | +18 [−29, +92] | +5 [−51, +53] | −22 [−47, +41] |
| CLEAN (403) | −31 [−96, +60] | −59 [−94, 0] | −25 [−93, +18] | **−40 [−95, −7]** |

**J1 during the pause, XJ** (beyond the interval only; every other arm and form ties): B slower, nearby DEEP18 +356
[+280, +487] and LOSS +631 [+169, +1 064], wider DEEP18 +237, LOSS +635, LTE +205; P with B slower, nearby DEEP18 +413
[+206, +459], wider DEEP18 +180, LOSS +330; P slower once, nearby LTE +55 [+5, +129]; P with R **faster**, nearby DEEP18 −120,
wider DEEP18 −184, LOSS −296, LTE −65; P′ faster on wider LOSS, −262.

**The first picture** (before any press: no arm acts there, read): slower beyond its interval in five of 92 comparisons,
each under 30 ms: P nearby XJ CLEAN +21 [+2, +35], P with B the same cell +26 [+6, +65], P with R nearby X LOSS +8 [+2, +64]
and nearby XJ LTE +19 [+4, +26], B wider XK CLEAN +13 [+4, +25].

**The refill end after the press**: P +730 [+168, +934] on nearby DEEP18, ties on LOSS and LTE; P with R +647 DEEP18, +721
LOSS; P with B +178 DEEP18, +192 LOSS; B ties everywhere. Under wider up to +980 (P, DEEP18 at 1 s); P with R and P with B
end it sooner on DEEP18 at XK (−742, −358).

**Bytes sent twice**: P with R 4.2-4.6 MB on LOSS and DEEP18 (the stopped streams, asked again); P 1.6 MB [0.5, 2.1] on
nearby DEEP18 and 2.3 MB on wider DEEP18 (frames the ended run still had in flight at the resume, asked again as built);
P with R also +0.70 MB on wider LTE; every other arm and form ties the release (0, but LTE's
release itself 0.46-0.93 MB).

*Note 2026-12-28* (*read*, `downloader.js` `serveWant`; *theory* for the bytes): P's frames sent twice are
`request_frame` asks for frames the ended run still had in flight ("the head is asked at once"). Since
[`../../transport/evidence/fill-frame-asked-in-the-page.md`](../../transport/evidence/fill-frame-asked-in-the-page.md) the
server answers such an ask with the fill's stream still on its way, ranked up, so P's 1.6 and 2.3 MB would not be sent
again, nor LTE's release 0.46-0.93 MB if they are the same asks (*not read*); *not measured*. P with R's 4.2-4.6 MB are
streams the page stopped, which an ask after the stop is still owed, so they stand.

**Under wider**: at 1 s, P is faster on CLEAN −293 [−451, −170] and DEEP18 −146 [−284, −19]; at XK, once the keep part runs,
P is faster on CLEAN −80, LOSS −635 [−1 115, −434] and LTE −380 [−645, −168]. **P′ against P**: the press ties in every wider
cell (`summary-1222-vs-P.txt`).

**Against P** (does B or R add to it, nearby X): P with B faster on LOSS −1 133 and DEEP18 −513; P with R faster on LOSS
−1 338 and DEEP18 −834, CLEAN −40 (hi −7 ms); both tie on LTE but for P with B's −15 [−41, −5].

### The predictions (`ecc286040`) against the run

* Held: P ties on every nearby cell; B ties on the press; P with B −0.70 to −0.78 s on LOSS (measured −1.13, beyond, not
  refuted: "a gain larger than predicted … is evidence about that rest") and −0.61 to −0.86 s on DEEP18 (−0.56 [−1.03, −0.26],
  not refuted by its "above −0.31 s"); LTE and CLEAN tie; the refill's +1 round trip to +0.93 s for P, but wider DEEP18's
  +0.98 s, under its 1.5 s bound; P′ ties the release at 1 s on LOSS and DEEP18.
* Refuted: **J1 ties every arm** (B and P with B slower, P with R faster); **the first picture ties** (five small flags
  above); **bytes sent twice 0 for P** (DEEP18 1.6-2.3 MB, from the resume as built); **P with R between P and P with B** on
  LOSS (faster than P with B by 188 ms against its half-interval of 116); under wider, **P ties** on CLEAN at 1 s, DEEP18 at
  1 s, LOSS and LTE at XK ("D far above F" does not stop P gaining there).

### The verdict, by §5's rule (scope: this container, the relay, `dbts_b1`)

* **P is not adopted**: its press improves beyond its interval on none of LOSS, DEEP18, LTE under nearby.
* **B and R are not adopted by the rule**, which reads them only as additions to an adopted P (D:142-143). P with B passes
  the press's terms (LOSS, DEEP18) but slows J1 (DEEP18 +413) and the first picture once (+26): it fails. **P with R passes the
  press's terms** (LOSS −1.32 s, DEEP18 −0.83 s, LTE ties), **never slows J1** (it speeds it), and fails the first-picture term
  only by the two flags of +8 and +19 ms in cells where it acts on nothing before the press (read) — across the arms, six of 92
  first-picture intervals exclude zero (five slower, one faster), where chance alone gives about 4.6 (derived: 5 % of 92). By this page's outcome table that is **owed to the owner
  as a choice**, with its costs: the refill +0.65-0.72 s on LOSS and DEEP18, and 4.2-4.6 MB sent twice a press.
* **P′ against P**: ties on the press; nothing to choose between them on it.
* **B alone costs jumps** (+0.21 to +0.64 s on LOSS, DEEP18, LTE): a send window that follows cwnd is not a fix for this.
* **Re-checked for losing to its build** (CLAUDE.md §Measurement): P's press loses by §4's theory (the bytes already
  handed to quinn still drain beside the exact frame), which P with R and P with B, its two completions, confirm by
  gaining; P's resume, which asks again what the ended run still had in flight, costs bytes and the refill, not the press.

### For the owner

When the reader presses *Lossless* while the view is still downloading, the lossless picture waits behind what the
view's server has already queued. Pausing the download (P, your Amendment 12) does not help on its own: the bytes already
handed to the network keep coming. Pausing it **and** cancelling those streams (P with R, the route you chose on 12-12)
brings the lossless picture 1.3 s sooner on the lossy link and 0.8 s sooner on the deep-buffered one, and the jumps made
meanwhile get faster too. It costs the view about 0.7 s more to finish its download after the press on those links, and
about 4.5 MB downloaded twice per press. Your call: adopt P with R in the product, or keep the release. Measured in one
cloud container on an emulated link, not on a phone.
