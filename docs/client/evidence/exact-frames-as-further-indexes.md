# The exact frames as further indexes of the view's series (E): its trial

Row EXACT-ONE-DOWNLOADER-TRIAL (`claude/work-ledger:docs/queue-measure-2026-12-22.md`), 2026-12-23. The protocol is
[`one-connection-for-both-series.md`](one-connection-for-both-series.md) §Under the new goal §5 at `claude/one-connection-trial`
`b3c5bd4cd` (U:§5 below), run as written, its blind review's minors m1 and m2 applied first
(`claude/work-ledger:docs/queue/EXACT-ONE-DOWNLOADER-THEORY-FIX-REVIEW/findings.md`, "ready to run … at `b3c5bd4cd`").
Labels: **read** (code), **derived** (arithmetic on what is cited), **measured** (rows here), **theory**.

## The decision

*The owner, 2026-12-23:* one downloader is wanted for its simplicity; under that goal **a tie with less to run wins**.
*Decides:* whether E (one session and one downloader a page; the exact frame of slice *i* asked as entry `N + i` of the view's
series, N the frame count) ties P with R (PR: two downloaders, the fill paused with its streams stopped while an exact frame is
owed) on the press and on a jump made just after it, and ties the release (REL) on the first picture.

| outcome, by U:§5's rule | leads to |
| --- | --- |
| E passes on every decided form | E proposed to the owner as the product's design, both builds counted (below) |
| E fails any ruled reading on a decided form | the earlier verdict stands: two downloaders, PR the owner's choice; and, if it is J1 that fails, PR with its exact stream stopped on leaving is owed as an arm (U:§5) |
| a form not decided (under 8 paired kept rounds, or an interval still over twice its margin at its cap) | the verdict holds on the forms decided and names the rest |

## Predictions (U:§4, quoted in substance) and what refutes them

*Theory.* The press **ties PR** on every form; **J1 ties PR** (its stream opens on arrival, the exact frame's write out of the
loop); the first picture **ties REL**; bytes sent twice **near 0** on X; the servers' CPU at or under REL's. **Refuted by**:
E's press or J1 slower than PR beyond the margin on a decided form; the first picture slower than REL beyond it; link bytes on
X above PR's beyond their interval.

**The premise** (U:§4, with the review's m1): a fill frame's write blocked for send-window room at the press or at J1 would
add up to 41-205 ms to E (derived there). Restated per m1: E asks nothing again, so at most the series' 7 378 024 B of view
frames is written before the exact ask, under quinn's default send window of 10 000 000 B less the exact frame's 2 113 277 B
(7 886 723 B) **with nothing acknowledged**: 0.51 MB of room (derived). The pilot reads it (below).

## What was built (E under lab keys, the release's defaults unchanged)

At `230633ff2` on `claude/one-downloader-trial` (from `claude/one-connection-trial` `d9e6158a4`):

| part (U:§1) | where | its test, mutated |
| --- | --- | --- |
| the fill with no end stops at N − 1 | `planner.rs`, `--exact-from N` (`lab-levers`) | `under_exact_from_a_fill_with_no_end_stops_at_the_last_view_frame`; the cap removed: fails |
| an ask `≥ N` keeps the fill (`fill_resumes` for those asks) | `planner.rs` | `under_exact_from_an_exact_ask_keeps_the_fill_and_a_view_ask_ends_it`; the keep removed: fails |
| the exact band, under the view's asks and over the fill | `link.rs` `take_exact_priority` | `exact_asks_rank_between_view_asks_and_fill_frames`; ranked as a view ask, or under the fill: fails |
| an ask's write out of the session's loop | `link.rs` `Media::send` | `under_exact_from_a_view_ask_arrives_while_an_exact_write_is_held` (a client that never reads the exact stream); the write awaited: fails |
| the downloader's side path: entry `≥ N` asked of the session directly, on one OpenJPH decoder of its own with the exact digests at entries `N..`, never in the want, the groups, the owed count or the fill | `downloader.js` `askExact`, `exactOn`; the lab key `oneDownloader` | `anExactEntryIsAskedBesideTheFill`; the ask taken as a view ask, or the digests not offset: fails |
| the controller's `N + i` | `view-worker.js` `exactOnView`, `viewer.js` | through the trial |

**The store: one bundle, not a pair at the server's open.** U:§5 names "the store's pairing a lab flag of `series-server`".
Built instead is the one bundle of `docs/client/evidence/one-downloader-design.md` §2 (`claude/one-downloader-design` `70ed6d753`, PR 761, reviewed 2026-12-23): the view's
50 entries, then the exact series' 50, written by `lab/one-bundle/one-bundle.mjs`. Above the store the two are the same:
`request_frame(N + i)`, the planner, the ranks, the wire and the client see the same indexes. What differs is only where the
bytes are read from: one file against two, both in the page cache, and no second bundle to open at the session's start
(theory: under 1 ms, against U:§4's first-picture term "one more bundle opened"). Its page metadata stays the view's, and
the page still fetches and checks the exact series' metadata for its digests, as REL and PR do; it no longer dials it.

**Counted** (source lines, tests and comments left out; `git diff -U0 d9e6158a4 230633ff2 -- client server`, read): **+128
−22**. Server +89 −20, of which about 20 are the trial's readings (the `ask read`, `ask stream opened`, `ask write returned`
and `write held the loop` lines) and 9 changed lines carry `exact_from` through `drive`; client +39 −2. Nothing is removed
yet: under lab keys the second downloader, `pairFetched` and the pause stay. In the product, per the design page's count
(read there): the instance 30, `pairFetched` 14, their call sites 9, and the pause's +68 −4 (`git diff --numstat 524e57ed0
d9e6158a4`) would go. PR's pause kept is +68 −4 (read, same command).

## The trial (U:§5, as written, m1 and m2 applied)

* **Arms**, Williams order (`lab/order.mjs`): **REL**, **PR** (`pause: stop`), **E** (`--exact-from 50` on the one bundle,
  `oneDownloader`), the release's send window on every server.
* **Cells**: nearby **X** (the press 1 s after frame 0 shown) and **XJ** (the press, then J1 100 ms later, to the last slice).
  The rig of U:§2 (`lab/exact-pauses/run.mjs`): LOSS, DEEP18, LTE, CLEAN; BBR on every leg; no relay; the link relay
  (`lab/scripts/link_impair.py`) **without its byte count** (its per-delivery sum taken out); bytes on the link from quinn's
  `udp_tx_bytes`, summed over the visit's sessions (under REL and PR the view's and the exact one's).
* **Readings**: the press to *✓ Lossless* (`xMs`); J1 (`jumpMs`); the first picture (`firstShown`); the refill end (reported,
  not ruled; under E the view's port also carries the exact frame); bytes sent twice (the view's server); bytes on the link
  (X, fill done); the servers' CPU; under E (`serial`): for each ask, its arrival (`ask read`), its stream opened and its
  write returned, every fill write over 1 ms with `cwnd`, `rtt_us` and quinn's `frame_tx.data_blocked`.
* **The pilot**, before the count, its findings written here first: (1) **the premise**: E, each form, X and XJ, three visits
  each; a fill frame's write held at the press or at J1, or a `data_blocked` sent, makes the 0 wrong for this rig and the
  prediction is restated before the count. (2) **LTE's voids**: each arm, LTE X and XJ, twelve visits; the void's cause looked
  for in the relay's self-timing by arm and by time, removed before the count if it is the rig's and not an arm's. Its keep
  rate *k* by arm sets LTE's cap **from a stated chance (m2)**: the smallest multiple of 6 rounds at which 8 or more paired
  kept rounds of E with PR come with probability 0.9 or more (binomial, *p* = *k*<sub>E</sub> × *k*<sub>PR</sub>, voids taken
  as independent between arms); a cap over 144 rounds names LTE **not decided** before the count, and LTE is not run past the
  pilot.
* **Rounds**: 12 of each cell, form and arm; then, form by form, rounds added in the same order while an interval of the
  press or of J1 against PR is wider than twice its margin, up to 48 a form (LTE: also while short of 8 paired kept rounds, up
  to its cap); voids counted by arm and form.
* **The rule** (`lab/one-bundle/rule.py`): the margin is 10 % of the reference arm's median in the same cell. E passes if,
  against PR, the upper end of its 95 % round-paired bootstrap interval is under the margin on the press (X) and on J1 (XJ);
  the first picture the same against REL, read over X and XJ together (it precedes the press, so both cells are the same
  measure); link bytes on X not above PR's beyond their interval (the interval's lower end at or under 0); on each of LOSS,
  DEEP18, LTE and CLEAN. A form short of 8 paired kept rounds, or whose interval stays wider than twice its margin at its cap,
  is **not decided**.
* **Against the release** the same readings, reported (`lab/exact-pauses/summary.py`): E predicted faster on LOSS and DEEP18.

## Fixtures and limits

* `dbts_b1-q8-g8` (50 frames, 2560 × 3328, 10-bit, 23 206 924 B) and its exact series `dbts_b1` (107 407 602 B of frames),
  coded here by `scripts/demo-series.sh`; the one bundle `dbts_b1-one` of both. One series.
* Headless Chromium (Playwright's), software decode, one 4-vCPU cloud container: the browser and the servers on CPUs 0-2, the
  link relay on CPU 3 at FIFO priority. Times are this container's, between arms interleaved on it; a mechanism's numbers,
  **never a reader's wait**, and no phone, radio or lab host.
* **Not a stand-in for the transport:** E is the product's own client and server under lab keys. What it lacks against E as a
  product: the exact frames are not cached (the side path keeps no copy), the exact series' metadata is still fetched, and the
  WebSocket is not trialled (QUIC only).
* A smoke run before this page (6 + 12 visits, not counted, CLEAN and DEEP18): every arm completes; the first two E visits
  after the servers started wrote view frame 14 twice, as the out-of-order end of the opening run (frame 15 landing first
  re-asks 14, `fillHandlers`), none of the next twelve.

## The pilot (2026-12-23, before the count; not counted)

Run at `cd7d1c2ac` with `lab/one-bundle/log.patch` (the code of `5362fd6c6`), servers built `--features lab-levers`. Rows:
[`pilot-1223-premise.jsonl`](../../../lab/one-bundle/rows/pilot-1223-premise.jsonl) (E, each form, X and XJ, 3 visits: 24) and
[`pilot-1223-lte.jsonl`](../../../lab/one-bundle/rows/pilot-1223-lte.jsonl) (REL, PR, E, LTE X and XJ, 12 visits each: 72).

* **The premise holds on this rig** (measured): in E's 48 pilot visits no fill frame's write held the loop over 1 ms and quinn
  sent no `DATA_BLOCKED`; over 250 asks, an ask's stream opened at most 6 ms after it was read (n2 of the review: the
  stream limit did not bind). The prediction stands as U:§4 states it; nothing is restated.
* **LTE's voids are gone with the relay's byte count** (measured): 0 of 72 visits void, against 20 of 36 in the earlier run's
  top-up with the count on (U:§Results). The cause was the rig's, and it is removed (§5 already ran the relay without it).
  The keep rate is 1 for every arm, so 12 rounds give 12 pairs: LTE's cap for shortness is the base 12 (derived; P(8 or more
  pairs) = 1), and it takes rounds up to 48 when wide, as every form does.
* **Seen in the pilot, not ruled** (LTE, 12 rounds, `rule.py`): E's press −133 ms [−200, −87] against PR; J1 **+204 ms [+130,
  +314]**, over its 52 ms margin; the first picture −6 ms [−20, +13] against REL. View frame 14 was written twice in LTE
  visits of every arm (the opening run's out-of-order end, as in the smoke run): the rig's or the release's, not E's.
