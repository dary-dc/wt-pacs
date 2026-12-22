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

Pending the run.
