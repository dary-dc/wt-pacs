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

At `230633ff2` on `claude/one-downloader-trial` (from `claude/one-connection-trial` `d9e6158a4`; after the run, `8a40b0340` honours the `exact` message only under the key and reads the decoders' options from `cfg` by name, for `consumer.test.mjs`'s key check, the run's behaviour unchanged):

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
50 entries, then the exact series' 50, written by `28c873d82:lab/one-bundle/one-bundle.mjs`. Above the store the two are the same:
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
  The rig of U:§2 (`28c873d82:lab/exact-pauses/run.mjs`): LOSS, DEEP18, LTE, CLEAN; BBR on every leg; no relay; the link relay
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
* **The rule** (`28c873d82:lab/one-bundle/rule.py`): the margin is 10 % of the reference arm's median in the same cell. E passes if,
  against PR, the upper end of its 95 % round-paired bootstrap interval is under the margin on the press (X) and on J1 (XJ);
  the first picture the same against REL, read over X and XJ together (it precedes the press, so both cells are the same
  measure); link bytes on X not above PR's beyond their interval (the interval's lower end at or under 0); on each of LOSS,
  DEEP18, LTE and CLEAN. A form short of 8 paired kept rounds, or whose interval stays wider than twice its margin at its cap,
  is **not decided**.
* **Against the release** the same readings, reported (`28c873d82:lab/exact-pauses/summary.py`): E predicted faster on LOSS and DEEP18.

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

Run at `cd7d1c2ac` with `28c873d82:lab/one-bundle/log.patch` (the code of `5362fd6c6`), servers built `--features lab-levers`. Rows:
[`pilot-1223-premise.jsonl`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/pilot-1223-premise.jsonl) (E, each form, X and XJ, 3 visits: 24) and
[`pilot-1223-lte.jsonl`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/pilot-1223-lte.jsonl) (REL, PR, E, LTE X and XJ, 12 visits each: 72).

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

## Results

**Measured** 2026-12-23 18:05 to 19:15 UTC, after this page and its pilot were pushed (`b7e59c657`); the tree run was
`cd7d1c2ac` with `28c873d82:lab/one-bundle/log.patch`. 936 visits: 12 rounds of each cell, form and arm, then rounds added by the rule
(DEEP18 to 24, LTE to 36, LOSS and CLEAN to the cap of 48); **no error, 22 void** (the link relay's self-timing over its
bound), dropped, on every arm and form (REL 10, PR 6, E 6 of 312 each). Rows:
[`count-1223.jsonl`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/count-1223.jsonl); the rule [`count-1223-rule.txt`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/count-1223-rule.txt);
summaries [against REL](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/count-1223-vs-REL.txt), [against PR](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/count-1223-vs-PR.txt).
Each figure: E's round-paired median Δ in ms, its 95 % bootstrap interval, n paired rounds; negative is faster; the margin is
10 % of the reference's median.

| form | the press (X), E against PR | J1 (XJ), E against PR | the first picture, E against REL | link bytes (X), E against PR | the rule |
| --- | --- | --- | --- | --- | --- |
| DEEP18 | −126 [−227, −96], n 23; margin 139: **pass** | **+772 [+705, +790]**, n 23; margin 83: **fail** | −3 [−13, +3], n 47: pass | −0.79 MB [−0.83, −0.77]: pass | **decided: E fails** |
| LTE | −93 [−118, −54], n 34; margin 61: **pass** | **+255 [+200, +297]**, n 35; margin 52: **fail** | +9 [−3, +20], n 69: pass | −5 kB [−6, −4]: pass | **decided: E fails** |
| LOSS | −31 [−78, +385], n 46; margin 124; width 463 | +423 [+302, +558], n 47; margin 119 | 0 [−10, +7], n 89: pass | −0.64 MB [−1.38, +0.54]: pass | **not decided**: the press's interval over twice its margin at 48 rounds |
| CLEAN | −16 [−35, −7], n 47; margin 34: pass | +97 [+57, +139], n 46; margin 38; width 82 | −13 [−21, −6], n 92: pass | −5 kB [−6, −4]: pass | **not decided**: J1's interval over twice its margin (76) at 48 rounds |

On the two forms not decided, J1's interval lies wholly above its margin all the same (reported, not ruled). **E's press on
LOSS is bimodal** (measured): 24 of its 47 kept visits at 1 117-1 189 ms, under every PR press but one (1 053-1 799 ms), and
the rest at 1 273-2 216 ms; not traced.

**Against the release** (reported): E's press is faster on every form, LOSS −1 233 [−1 464, −934], DEEP18 −844 [−944,
−792], LTE −88 [−109, −55], CLEAN −66 [−73, −27] (as predicted on LOSS and DEEP18); its J1 is slower on every form, DEEP18
+579 [+541, +596], LOSS +216 [+158, +318], LTE +218 [+158, +267], CLEAN +99 [+83, +125], where PR's J1 is faster than the
release's on DEEP18, LOSS and LTE and ties it on CLEAN. The first picture ties the release on every form.

**Bytes**: E sends **nothing twice** of its own (the view frame 14 written twice on LTE in most visits of every arm, REL's
included, is the opening run's out-of-order end, below); PR sends 4.18-4.64 MB twice a press on LOSS and DEEP18. As sent for
each byte needed (X, the fill done; the release's median on CLEAN, 9 669 305 B, taken as the bytes needed; derived): DEEP18
REL 1.00×, PR 1.08×, **E 1.00×**; LOSS REL 1.53×, PR 1.09×, **E 1.05×**; LTE 1.05× each; CLEAN 1.00× each. **CPU**: E's
servers tie the release's on every cell or are under it (DEEP18 X −0.02 s, XJ LOSS −0.09 s); against PR, over it by 0.01 s on XJ LTE
alone.
**The refill end** (reported, not ruled): under E the view's port also carries the exact frame, so it ends with that frame on
CLEAN and LTE (+0.77 s and +0.32 s against REL) and ties or beats the release's where the press does (DEEP18, LOSS).

**The serial send** (measured, E's 312 visits): no fill write held the session's loop over 1 ms, quinn sent no
`DATA_BLOCKED`, and an ask's stream opened at most 135 ms after the server read it (once over 10 ms in 1 595 asks; the median 1 ms): §4's premise held,
and J1's wait is not in the server's loop. Its stream opened, J1's bytes still arrived after nearly the whole exact frame:
on DEEP18, +772 ms against PR is 0.82 of the exact frame's 939 ms over the rate (derived). Where it waits (quinn's send order
across the band, the path's queue, the page) is **not traced**. *Traced since* (§J1 traced): the server's send order, from
the trial's build: each view ask's stream header was queued under the exact band.

### The predictions against the run

* The press ties PR: **held** on DEEP18, LTE and CLEAN (E faster, inside or under the margin); LOSS undecided.
* **J1 ties PR: refuted** on DEEP18 and LTE, and over the margin on LOSS and CLEAN too (not ruled there).
* The first picture ties REL: **held** on every form. Bytes sent twice near 0: **held**. CPU at or under REL's: **held**.

### The verdict, by U:§5's rule (scope: this container, the link relay, `dbts_b1`, the product's client and server under lab keys)

**Corrected 2026-12-23 (§J1 traced):** J1's loss below was the trial build's, not one connection's: each view ask's stream
header waited under the exact band. With that fixed, E's J1 **passes** against PR on DEEP18 and LTE, so **E passes every ruled
reading on the two forms decided** (J1 at `e13999f2f`; the press, first picture and bytes at the trial's build, which the fix
leaves unchanged in theory, not measured). By the outcome table, E goes to the owner as the product's design. LOSS and CLEAN
stay not decided, their J1 measured only at the trial's build. The verdict as first given, now retracted:

**E fails** on the two forms the rule decides (DEEP18, LTE): its J1 is slower than PR's beyond the margin, +0.77 s and
+0.26 s. LOSS and CLEAN are not decided (an interval over twice its margin at 48 rounds), with J1 over the margin on both.
**The earlier verdict stands: two downloaders, PR the owner's choice.** U:§5's owed arm, PR with its exact stream stopped when
the reader leaves its slice, is appended as a row. E's other readings held: a press as fast as PR's or faster, the same first
picture, nothing sent twice, one session's CPU.

## Fixtures and limits (the run)

As §Fixtures and limits above: one container, headless Chromium, software decode, the link relay without its byte count,
`dbts_b1`; times are this container's between interleaved arms, a mechanism's, never a reader's wait. Each form ran to its
own round count, set by the rule. The release's opening run writes a view frame twice when its last frame lands before an
earlier one (REL, LTE X: frame 14 in most visits; read: `fillHandlers` issues the next run when `to` lands, from the
smallest frame still wanted, still in flight): a waste of the release, not of E; its fix row is appended.

## J1 traced (2026-12-23)

*Why:* the blind review found J1's +0.77 s on DEEP18 unexplained by E's own rows (at most 0.38 MB of the exact frame could be
ahead of J1's asks on the path, ≈ 0.17 s at 18 Mbit/s, derived there), and CLAUDE.md §Measurement asks the loser re-checked
once for losing to its build. *Decides:* whether E lost J1 to its build or to one connection.

**The trace** (measured, not counted; `28c873d82:lab/one-bundle/rows/trace-1223.jsonl`, the trial's tree `2f051f131` with `log.patch` and
`trace.patch`: each frame's first byte, last byte and decode on the page, each stream's acknowledgement on the server; PR and E,
DEEP18 XJ, 6 visits each, interleaved). Times from the jump. In all 6 of E's visits J1's asks are read and their streams opened
at +24 to +26 ms, yet frame 48's first byte reaches the page **within 2 ms after the exact frame's last** (+988 to +1 126 ms),
then 48 and 49 follow at the rate (≈ 0.2 s each) and decode in about 0.1 s: J1 1 522-1 660 ms. Under PR frame 48's first byte
arrives at +126 to +178 ms: J1 718-817 ms. The wait is the server's send order, not the path, the page's queue or decode.

**The cause** (read: `patched/wtransport`'s `OpeningUniStream`, quinn-proto 0.11.19 `streams/state.rs`
`write_stream_frames`). wtransport writes a stream's WebTransport header when it opens it, before `Media::send` can call
`set_priority`, so the header is queued at quinn's default priority, 0. quinn sends from the highest priority with data queued,
and reads a stream's new priority only when it requeues it after sending from it. E's exact band (`i32::MAX / 2` down) is
above 0: a view ask's stream opened while the exact frame is queued keeps its header, and so all its bytes, behind the exact
frame's last byte. ~~The release has no band between 0 and the view asks', so it is not affected~~ *(corrected 2026-12-25: the
release's asks wait behind every fill stream's header still queued at 0, [`../../transport/evidence/ask-behind-fill-headers.md`](../../transport/evidence/ask-behind-fill-headers.md))*; PR's exact frame is on another
connection. **E lost J1 to its build.**

**The fix** (`e13999f2f`, under `--exact-from` only): the exact band moves under 0 (`-1` down) and the fill under it
(`- 2^30`), the rank chosen in `Media::rank`. Tests, each failing when the code is broken on purpose:
`under_exact_from_a_view_ask_is_not_held_behind_exact_frames_queued` (server's datagrams held while eight exact asks and then
a view ask are made; the view frame must not end last) fails on the old band and on the exact ask ranked as a view ask;
`exact_asks_rank_under_view_asks_and_new_headers_and_over_fill_frames` (through `Media::rank`, the review's m1) fails on the
old band, on the fill not moved under it, and on the exact ask ranked as a view ask.

**The rerun** (pre-registered here, pushed before the first counted visit). E (at `e13999f2f`) against PR, nearby **XJ** on
**DEEP18** and **LTE**, Williams order, 12 rounds a form, then 12 more while J1's interval against PR is wider than twice its
margin, up to 48 (DEEP18's and LTE's keep rate was 1 in the trial, so LTE's cap for shortness is not reached); the rule's J1
line as written (`rule.py`: E passes if the upper end of its 95 % round-paired interval is under 10 % of PR's median). The
press, the first picture and the bytes are not rerun (the brief's scope); the fix moves only E's exact band relative to the
fill's stream headers, a few bytes each (theory, not measured). *Predictions* (theory): J1's wait loses the exact frame
behind it; what is left is the path's queue at the ask and E's one connection against PR's two, so J1 **ties or beats PR**
on both forms. *Refuted by:* the interval's upper end at or over the margin on either form. *Leads to:* a pass on both makes
E pass every reading decided on DEEP18 and LTE, and the verdict below is restated; a fail keeps it, now traced.

**The rerun's result** (measured; `28c873d82:lab/one-bundle/rows/j1-1223.jsonl`, the rule's lines in `j1-1223-rule.txt`; the tree
`7a31593f0` with `log.patch`, PR and E interleaved). DEEP18: 12 rounds, decided at once; LTE: 24 (at 12 its interval, 110,
was over twice its margin). One void (E, DEEP18), no error.

| form | J1, E against PR (ms, round-paired median Δ, 95 %) | PR's median | E's median | the rule |
| --- | --- | --- | --- | --- |
| DEEP18 | **−133 [−189, −85]**, n 11; margin 86, width 104 | 859 | 698 | **pass** |
| LTE | **−67 [−106, −29]**, n 24; margin 49, width 77 | 488 | 429 | **pass** |

The prediction held: E's J1 now beats PR's on both forms, where at the trial's build it lost by +772 and +255 ms. PR's J1
is where the trial had it (859 against 834 ms on DEEP18, 488 against 524 on LTE), so the change is E's. A view frame
sent twice on LTE (461 454 B, both arms) is the release's opening run, whose fix row is already queued.
*Scope:* one container, headless Chromium, software decode, the link relay, `dbts_b1`; this container's times between
interleaved arms, a mechanism's, never a reader's wait. Not rerun at the fix: the press, the first picture, bytes, LOSS and
CLEAN.

## The recount on the fixed build (2026-12-24, pre-registered before its first counted visit)

*Why:* E's J1 passes at the fix (`e13999f2f`), but its press, first picture and bytes are of the trial's build, LOSS and CLEAN
are not decided, and PRS (PR with the exact stream stopped on leaving its slice, `exact-stream-stopped-on-leaving.md`) was never
interleaved with E. *Decides:* the outcome table of §The decision, read again on one build, with PRS beside it for the owner's
choice between one downloader (E) and two with the pause (PR, PRS). The protocol and margins are §The trial's, unchanged.

* **The tree**: `claude/pr-stop-on-leave` `3c720971d` (E's fix merged in, and PRS's lab key `stopOnLeave` with its review's fix)
  with `28c873d82:lab/one-bundle/log.patch`, servers built `--features lab-levers`; `dbts_b1-q8-g8`, `dbts_b1` and the one bundle
  `dbts_b1-one` coded here as §Fixtures and limits (23 206 924 + 107 407 602 B, the same figures).
* **Arms**, Williams order over four: **REL**, **PR**, **PRS**, **E**; cells nearby X and XJ; LOSS, DEEP18, LTE, CLEAN;
  every reading of §The trial (`REFILL_XJ` off, as E's trial ran).
* **Rounds**: 12 of each; then, form by form, 12 more while E's press or J1 interval against PR is wider than twice its margin,
  up to a cap. DEEP18 and LTE: 48, as written. **LOSS and CLEAN, from the rows' spread** (`28c873d82:lab/one-bundle/rounds.py`: n pairs
  drawn from the trial's own E − PR deltas, the smallest multiple of 12 at which the interval is at most twice its margin with
  chance 0.9; derived): CLEAN's press 24, J1 108, so **CLEAN's cap is 108** (about 62 min of runner time at its 4.3 s a visit).
  LOSS's J1 84, but **LOSS's press is not decided in a day**: E's press there is bimodal (§Results), the median falls between
  the modes, and at 1 290 rounds (a day at 67 s a round) the interval is within twice its margin in 12 of 30 draws (derived).
  **LOSS is named not decided before the count**; it runs to the page's 48 for its readings, ruled as written and reported.
* **The rule**: `28c873d82:lab/one-bundle/rule.py` as written (E against PR; the first picture against REL). Reported, not ruled, by
  the same script and margins: PRS against PR (`ARM=PRS`), and E against PRS (`REF=PRS`).
* **Bytes** as sent for each byte needed, each arm, X (fill done) and XJ: the median of `linkBytes` over this run's REL median
  on CLEAN X (derived). Server CPU: the sum of the visit's servers' (`cpu`).
* *Predictions* (theory): the fix changes only E's band against the fill's stream headers, so E's press, first picture and
  bytes are where the trial had them, the press perhaps a little later (the review's M1: each fill stream's first packet now
  goes ahead of the exact frame), within its margin; E's J1 ties or beats PR's on every form; PRS ties E on the press and J1.
  *Refuted by* any ruled reading of E failing on a decided form.
* *Leads to*: the outcome table of §The decision. E against PRS goes to the owner as a table, with the code each adds and
  removes once the pause is gone.

### The recount's result (measured 2026-12-24 00:07 to 01:56 UTC, after its pre-registration `12ff58838`, 00:07:08)

1 152 visits on the tree above: 24 rounds of DEEP18 and LTE, 48 of LOSS and CLEAN; **no error, 6 void** (the link relay's
self-timing; REL 5, PR 1). Rows [`recount-1224.jsonl`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/recount-1224.jsonl); the rule
[`recount-1224-rule.txt`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/recount-1224-rule.txt) (at 24 rounds: `recount-1224-rule-24.txt`);
reported, PRS against PR and E against PRS (`recount-1224-rule-PRS-vs-PR.txt`, `-E-vs-PRS.txt`); summaries against REL, PR
and PRS (`recount-1224-vs-*.txt`). Figures as §Results: E's round-paired median Δ in ms, its 95 % interval, n.

| form | the press (X), E against PR | J1 (XJ), E against PR | the first picture, E against REL | link bytes (X), E against PR | the rule |
| --- | --- | --- | --- | --- | --- |
| DEEP18 | −157 [−191, −129], n 24; margin 141 | −67 [−100, −31], n 24; margin 81 | +1 [−10, +8], n 48 | −0.80 MB [−0.83, −0.77] | **E passes** (at 24) |
| LTE | −77 [−108, −58], n 24; margin 60 | −45 [−74, +18], n 24; margin 49 | −6 [−23, +3], n 47 | −6 kB [−474, −5] | **E passes** (at 24) |
| CLEAN | −46 [−77, −24], n 48; margin 36 | −33 [−53, −6], n 48; margin 35 | 0 [−7, +8], n 94 | −5 kB [−7, −4] | **E passes** (at 48) |
| LOSS | −20 [−70, +116], n 48; margin 123 | −199 [−293, +165], n 47; margin 111; width 458 | −1 [−5, +2], n 94 | −0.61 MB [−0.68, +1.43] | **not decided**, as named before the count: J1's interval over twice its margin at 48 (at 24 the rule read the press over its margin, +158) |

**The predictions:** the press ties or beats PR on every decided form, faster than at the trial's build on DEEP18 (−157
against −126): the review's M1 lengthening is not seen. J1 ties or beats PR: **held** on DEEP18, LTE and CLEAN. The first
picture ties REL on every form. Nothing refuted. **E's J1 on LOSS has a tail** (measured, split at 1.2 s): of its 48 visits
19 at 1.23-2.23 s, the other 29 at 0.62-0.98 s, where PRS's 48 lie at 0.67-1.16 s (*corrected 2026-12-24*: first read "about
a third at 1.4-1.8 s" and PRS's top as 1.12 s); traced in §E's LOSS J1 tail traced.

**E against PRS** (reported, the rule's margins, 10 % of PRS's median): the press E faster on every form (DEEP18 −173
[−256, −143], LTE −86 [−117, −67], CLEAN −31 [−76, −14], LOSS −58 [−100, +40]); J1 ties PRS on DEEP18 (−6 [−28, +56]),
LTE (−21 [−61, +3]) and CLEAN (+7 [−4, +24], margin 30), and is slower on LOSS (+94 [+36, +320], margin 74, wide). **PRS
against PR** (reported): J1 faster on every form (DEEP18 −59, LTE −39, CLEAN −39, LOSS −292 ms), the press tied but on LTE,
where at 24 rounds its interval is wide (+34 [−42, +66], margin 60).

**For the owner's choice** (medians by arm; bytes as sent for each byte needed, X with the fill done, over this run's REL
median on CLEAN X, 9 669 784 B, derived; XJ is not quoted, its visit ending at J1's paint; CPU the visit's servers', s;
code lines as each would ship, the lab keys and readings gone, tests, comments and blank lines out, read):

| | the press, ms (DEEP18 / LTE / LOSS / CLEAN) | J1, ms | the first picture | bytes, X | CPU, X | client code | server code |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REL | 2 151 / 601 / 2 618 / 337 | 1 033 / 503 / 1 351 / 329 | 1 782 / 1 456 / 1 605 / 480 | 1.00 / 1.05 / 1.52 / 1.00 | 0.13 / 0.10 / 0.30 / 0.08 | — | — |
| PR | 1 407 / 597 / 1 230 / 359 | 808 / 493 / 1 113 / 346 | the release's | 1.08 / 1.05 / 1.08 / 1.00 | 0.13 / 0.10 / 0.15 / 0.08 | +54 −4 (the pause) | 0 |
| PRS | 1 411 / 594 / 1 254 / 336 | 744 / 487 / 743 / 299 | the release's | 1.08 / 1.05 / 1.11 / 1.00 | 0.13 / 0.10 / 0.16 / 0.08 | PR's and +33 −3 (the cancel) | 0 |
| E | **1 244 / 504 / 1 173 / 304** | 735 / 449 / 841 / 313 | the release's | **1.00 / 1.05 / 1.02 / 1.00** | 0.11 / 0.10 / 0.15 / 0.07 | removes 53 (the second instance 30, `pairFetched` 14, call sites 9), adds 39 −2 as built | adds 94 −20 as built, of which about 20 the trial's readings; ingest about 12 (theory) |

The code: `git diff -U0` from `524e57ed0` (PR's pause), `914ea66f1..3c720971d` (PRS's cancel) and `d9e6158a4..914ea66f1`
(E with its fix), each over `client` and `server` before `mod tests {`; E's removals are `one-downloader-design.md` §3's,
read there. PR's +54 here is the page's +68 with comments and blanks out. The 0.46 MB sent twice on LTE in every arm is
the release's opening run, whose fix is queued; PR and PRS send 4.2-4.6 MB twice a press on LOSS and DEEP18, E nothing.

*Scope:* one 4-vCPU cloud container, headless Chromium, software decode, the link relay, `dbts_b1`; this container's times
between interleaved arms, a mechanism's, never a reader's wait; no phone, radio or lab host. **Verdict, by U:§5's rule:**
E passes every ruled reading on DEEP18, LTE and CLEAN on one build; LOSS is not decided. By the outcome table E goes to
the owner as the product's design, now with the press, the first picture and the bytes measured at the fix.

## E's LOSS J1 tail traced (2026-12-24; protocol pushed before its first visit)

*Why:* in §The recount's result 19 of E's 48 LOSS XJ jumps take 1.23 to 2.23 s, the other 29 0.62 to 0.98 s, PRS's 48 0.67 to
1.16 s (split at 1.2 s; *corrected 2026-12-24*: first read "about a third ... 1.4 to 1.8 s", PRS's top 1.12). *Decides:* whether that tail is one connection's (the exact frame's losses recovered on the cwnd the jump shares) or E's
build (a send order, a rank), and so whether LOSS can decide E against PRS. *Read from the recount's rows already* (derived,
`recount-1224.jsonl`): both arms are bimodal in their sessions' losses, and every E jump over 1.2 s is in a session that lost
2 858 to 6 890 packets (the rest 23 to 1 063); PRS's view connection has such sessions too (2 295 to 8 123 lost) with J1 at 1.04 to 1.16 s.

* **The trace** (not counted): the tree of §The recount with `28c873d82:lab/one-bundle/tail-trace.patch` (§J1 traced's stamps rebased,
  and quinn's cwnd, lost packets, congestion events and packets sent at each frame written and each stream acknowledged, and
  each ask's rank); E and PRS, LOSS XJ, 12 visits each interleaved; rows `28c873d82:lab/one-bundle/rows/tail-trace-1224.jsonl`.
* **Read, per visit, tail (J1 over 1.2 s) against the rest:** frame 48's first byte against the exact frame's last; 48's and
  49's last bytes; the lost packets and congestion events from the jump's first ask written to 49's acknowledgement, and the
  cwnd at the jump; the order of the jump's frames on the wire (first and last bytes, acknowledgements, ranks).
* *Predictions* (theory): **one connection's** if E's tail visits are those losing many more packets over the jump, with 48's
  first byte not behind the exact frame's last and the jump's frames sent in rank order; **the build's** if the tail shows the
  jump's frames behind the exact frame or out of rank order with no more loss than the other visits. *Leads to:* a build
  cause gets its fix, tested and mutated, and LOSS's J1 rerun pre-registered here first; a cause in one connection is written
  as the reason, with nothing to fix, and LOSS is read as the cost of sharing one connection's congestion state.

**The trace's reading** (measured, not counted; `rows/tail-trace-1224.jsonl`, `tail-trace-1224.txt`; 12 visits each, one of E's
void). Every jump's frames are asked at +23 to +25 ms and ranked in order (48 over 49 over 40 over 41, the exact frame under
them), and 48's first byte reaches the page at +115 to +180 ms in both arms (E's two at +317 and +320): **the jump does not wait
behind the exact frame.** Both arms have visits in a loss burst, the connection's cwnd at the jump 0.4 to 1.2 MB on a path that
holds about 0.4 MB (20 Mbit/s × 40 ms plus 200 packets, derived): PRS 6 of 12, its view connection losing 692 to 1 772 packets
over the jump (its exact connection at most 40, at a cwnd of 0.25 MB), J1 1.07 to 1.26 s; E 9 of 11, losing 380 to 5 424, J1 1.12 to 2.14 s. Outside them J1 is 0.68 to 0.75 s (PRS) and 0.75 to 0.85 s (E).
Under E the exact frame of the slice left is acknowledged only at +0.8 to +2.2 s, after J1: it is still sent during the jump
whenever the jump's frames have nothing queued (waiting on their losses), and E sends 1.0 to 8.6 thousand packets over the jump
against PRS's view connection's 0.9 to 3.2 thousand; PRS has stopped that frame (its key `stopOnLeave`). In 4 of E's bursts 49 ends before 48.
*Reading* (theory): the tail is the loss burst, made longer by the exact frame still sent on the jump's connection; that
frame goes on because E never stops an exact frame on leaving, which is E's build, not one connection's.

**The check, pre-registered here before its first visit** (not counted): arm **ES**, E with `stopOnLeave` (the exact frame's
ask cancelled and its stream stopped once the reader leaves its slice, as PRS; on E's tree two lines: the view worker's exact
client passes `cancel` to the view's downloader as `N + i`, and that downloader's exact ask treats a cancel as no failure),
against E and PRS, LOSS XJ, 12 rounds interleaved, rows `rows/tail-check-1224.jsonl`. *Predictions:* if stopping the left frame
removes E's tail, ES's J1 and packets over the jump fall to PRS's (its bursts' J1 about 1.1 to 1.3 s, none past 1.4 s) while
E's stay; if ES keeps E's tail, the cause is the burst on one connection and stopping is not the fix. *Leads to:* the first
makes the fix E's exact frame stopped on leaving, with its tests and mutants, and LOSS's J1 rerun pre-registered on this page;
the second writes the burst as the reason.

**The check's result** (measured, not counted; `rows/tail-check-1224.jsonl`, `tail-check-1224.txt`; 12 visits each, none void).
ES stops the left exact frame at +48 to +81 ms in 11 of 12 visits, yet **keeps E's tail**: J1 over 1.2 s in 4 of 12 ES visits
(1.72 to 1.95 s), 7 of 12 E (1.27 to 1.99 s), none of PRS's 12 (0.63 to 1.15 s; its bursts 1.0 to 1.15 s); ES's 3 bursts of
12 against E's 6 (the late-ask visits below aside) are not told apart at 12 visits, so "keeps" rests on the refutation
registered (ES past 1.4 s), not on an equal rate. The tail visits are
the loss bursts: E's and ES's (the two below aside) lose 638 to 3 876 packets over the jump, 8 of 9 over 2 500, at a cwnd at
the jump of 0.49 to 0.99 MB; PRS's worst lose 1 249 to 1 818 on its view connection at 0.72 to 1.11 MB (its exact
connection at most 40 over the jump), J1 1.10 to 1.15 s; every visit under 0.86 s
loses under 50. Two visits (E, ES; 1.95 and 1.99 s) are another mode: the
press's and the jump's asks reach the server 0.9 to 1.3 s late with no write holding its loop (the asks' path, any arm's;
PRS's trace had one at +156 ms). *Refuted:* stopping the left frame is not the fix. **The tail is one connection's**: the
cwnd is already inflated when the exact frame is written (derived, [`press.py`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/press.py),
[`press.txt`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/press.txt)): in the 16 tail visits of E and ES (the two late-ask visits aside)
0.44 to 0.98 MB at that write (0.32 to 0.45 MB in the 17 others), at the jump 0.96 to 1.47 times that, 19 to 277 packets lost
between; PRS's view connection, which never carries the exact frame, reaches 0.49 to 1.11 MB at the jump in its 14 visits
losing over 400. So the overshoot is the controller's on the visit's earlier transfers, in both arms; under E the exact
frame's 2 MB is then sent at it on the connection the jump uses, and the jump's losses are recovered at that rate (theory: how
much of the jump's loss the exact frame adds is not read). Under PRS that frame is on its own connection, at 0.25 MB, stopped
at the jump. The ranks and the send order are as built. (*Corrected 2026-12-24*: this first read "the congestion state the
exact frame's 2 MB built from the press, a cwnd about twice what the path holds".)

**Under the bound, pre-registered here before its first visit** (not counted): the same E and PRS, every server with
`--congestion bbr-bound` (BBRv3's loss bound, the controller's fix in question elsewhere), LOSS XJ, 12 rounds interleaved,
rows `rows/tail-bound-1224.jsonl`. *Predictions* (theory): if the bursts are the controller's overshoot, the bound keeps cwnd
near the path, the bursts and E's tail go in both arms and E's J1 ties PRS's; if E's tail stays, one connection costs E on
a lossy link whatever the controller. *Leads to:* the first makes LOSS's E-against-PRS J1 a reading of the controller, not
of E; the second keeps it as E's cost.

**Under the bound, the result** (measured, not counted; `rows/tail-bound-1224.jsonl`, `tail-bound-1224.txt`; 12 visits each,
one of PRS's void). No burst in either arm: cwnd at the jump 0.16 to 0.32 MB, at most 28 packets lost over the jump. J1: E 0.61
to 0.75 s (median 0.69), PRS 0.59 to 0.87 s (median 0.68). E's visits send 5.6 to 6.4 MB on the link, against up to 17.5 MB
under `bbr` in the check (`linkBytes`). The first prediction holds: **the tail goes with the bursts.**

**The verdict** (scope: this container, the link relay's LOSS form, `dbts_b1`, the product's client and server under lab
keys, uncounted visits, 12 a cell). E's LOSS J1 tail is **one connection's, made by the controller**: under `bbr` the
connection's cwnd reaches about twice what the path holds, a loss burst follows (in 3 of 12 ES visits to 16 of 23 E's), and the jump's
frames, sharing that state, on which under E the exact frame's 2 MB is also sent, are recovered at that loss rate (the cwnd
already that high at the exact frame's write, in PRS's view connection too: §The check's result, corrected there). It is not
E's build: the ranks and send order are as built, the jump does not wait behind the exact frame, and stopping the left exact
frame (ES) keeps the tail. Under `bbr-bound` the bursts and the tail are gone in both arms and E's J1 ties PRS's. **Nothing in
E is to fix.** LOSS's E-against-PRS J1 under `bbr` reads the controller's overshoot, not E against PRS; whether the bound
goes into the release is the controller's question (`bbr-bound` is an arm of its own rows), and a counted LOSS J1 of E
against PRS follows that choice. Two visits of 60 under `bbr` had the press's and the jump's asks reach the server 0.9 to 1.3
s late, in E and in ES: the asks' path on this form, seen once in PRS (+0.16 s); not traced further.

## E from two files (2026-12-24, pre-registered before its first counted visit)

*Why:* the owner asked for the exact frames to stay in their own file (`one-downloader-design.md` §6 on
`claude/one-downloader-design`, form (b)). *Decides:* whether E read from the two files ingest writes keeps E's verdict, at
about 28 server lines. *Built* on `claude/exact-own-file` (from `a7a7cad43`): the view's session names the exact series' file
by its path, `?exact=/<Study>/<Series>`, found under `--root` as the view is; an entry `≥ N` is read from that file at `i − N`
through a reader of its own; N is the view's frame count, so `--exact-from` is gone; the planner counts N + M; a file named but
missing serves the view and refuses each ask `≥ N`. The page, under `oneDownloader` only, adds `?exact=` from the exact
transport file it already fetches, so **its dial waits for the pair's two fetches** (theory: one round trip of the page's
host after the view's metadata); with no pair it dials the view alone.

* **The tree**: `claude/exact-own-file` with `28c873d82:lab/one-bundle/log.patch`, built `--features lab-levers`; arm E's server the
  build of `a7a7cad43` with the same patch (it alone still has `--exact-from`). Both arms run this branch's client.
  `dbts_b1-q8-g8` and `dbts_b1` coded here by `scripts/demo-series.sh` (23 206 924 and 107 407 602 B of frames, the figures
  of §Fixtures and limits); the one bundle `dbts_b1-one` of both for E; for EF the two files hard-linked under a `--root` as
  `DBTS/VIEW` and `DBTS/EXAC`.
* **Arms**, Williams order over three (`lab/order.mjs`): **REL**, **E** (one bundle, `--exact-from 50`), **EF** (two files,
  `?exact=`, `--root`); cell nearby **X** only; forms **LOSS** and **CLEAN**; the rig of §The trial (`28c873d82:lab/exact-pauses/run.mjs`,
  arm `EF` added), every reading of it.
* **Rounds**: 12 of each; then, form by form, 12 more while EF's press interval against E is wider than twice its margin, up
  to 48. **LOSS's press is named not decided before the count**, as the recount named it (E's press there is bimodal, and so
  are both arms here; theory): LOSS runs to 48 for its readings, ruled as written and reported.
* **The rule**: `28c873d82:lab/one-bundle/rule.py`, `ARM=EF REF=E FIRST=E`: the margin 10 % of E's median; EF ties E if the upper end of
  its 95 % round-paired interval is under the margin on the press and on the first picture (read over X alone), and its link
  bytes are not above E's beyond their interval. Reported by the same script: E and EF against REL (`FIRST=REL`), for the
  first picture's cost of the dial waiting for the pair.
* *Predictions* (theory): EF ties E on the press, the first picture and the bytes on both forms: the same frames, ranks and
  wire, the second file opened at the session's start (under 1 ms) and an exact frame read through its own reader from the page
  cache. E and EF's first picture against REL later by about the pair's fetches (on CLEAN a few ms; on LOSS one round trip
  of the link, about 40 ms, within REL's margin). *Refuted by* EF failing a ruled reading on a decided form.
* *Leads to*: a tie keeps E's verdict for the two files, and (b) is the form E ships in; EF losing is traced before any choice.
* A smoke run before this section (one round of CLEAN, not counted): every arm completes; EF's session read entry 50 from the
  exact file.

### E from two files: the result (measured 2026-12-24 20:40 to 21:06 UTC, after its pre-registration `d94d25f07`, 20:40:44)

180 visits on the tree above: 12 rounds of CLEAN (decided at 12: the press's interval 10 ms wide against a margin of 29), 48 of
LOSS; **no error, 2 void** (the link relay's self-timing; REL 1, E 1). Rows [`files-1224.jsonl`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/files-1224.jsonl);
the rule [`files-1224-rule.txt`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/files-1224-rule.txt) (`ARM=EF REF=E FIRST=E`); against REL
`files-1224-E-vs-REL.txt` and `-EF-vs-REL.txt`. EF's round-paired median Δ against E in ms, its 95 % interval, n (*measured*):

| form | the press (X) | the first picture (X) | link bytes (X) | the rule |
| --- | --- | --- | --- | --- |
| CLEAN | +1 [−2, +8], n 12; margin 29 | −4 [−16, +22], n 12; margin 44 | −0.5 kB [−4.0, +1.4] | **EF ties E** |
| LOSS | −5 [−55, +43], n 47; margin 119 | −5 [−11, +5], n 47; margin 164 | −18 kB [−229, +340] | named **not decided** before the count; every ruled reading within its margin at 48 (reported) |

Medians by arm (press / first picture, ms; bytes as sent for each byte needed, over the recount's REL median on CLEAN X,
9 669 784 B, derived; CPU the visit's servers', s): CLEAN REL 304 / 436, 1.00, 0.07; E 293 / 442, 1.00, 0.07; EF 294 / 438,
1.00, 0.07. LOSS REL 2 648 / 1 543, 1.52, 0.23; E 1 189 / 1 644, 1.03, 0.11; EF 1 195 / 1 638, 1.01, 0.12. LOSS's press stays
bimodal in both arms (over 1.3 s: E 17 of 47, EF 19 of 48).

**The predictions:** EF ties E on the press, the first picture and the bytes: **held** on CLEAN, and within every margin on
LOSS. LOSS's press, named not decided, came within twice its margin (97 ms wide against 238): the paired E − EF spread is
narrower than E − PR's, from which the recount derived its rounds. **The first picture against REL is refuted in size:**
on LOSS E and EF are +104 [+93, +109] and +102 [+90, +106] ms behind REL (margin 154; n 46, 47), not about 40; on CLEAN +8
and +2, inside the interval. The recount's E, dialling without `?exact=`, tied REL there (−1 [−5, +2]): the ~0.1 s is this
build's page waiting for the pair's two fetches before it dials, over the impaired link (about 2.5 of its 40 ms round trips,
derived), and it is the page's, not the two files': E pays it as EF does, both running this client.

*Scope:* one 4-vCPU cloud container, headless Chromium, software decode, the link relay, `dbts_b1`; this container's times
between interleaved arms, never a reader's wait; no phone, radio or lab host; QUIC only; no re-dial (a re-dial reads the
transport file, which carries no `?exact=`, so it would dial the view alone). **Verdict:** E read from the two files ingest
writes keeps E's verdict on CLEAN, and on LOSS nothing moved; the server adds +57 −29 lines before `mod tests {` (comments and
blanks out; `git diff -U0 a7a7cad43 4ae66eb74 -- server`, read), **net +28**, the design's estimate; the client +6 −1. The page's
dial waiting for the pair costs the first picture about 0.1 s on LOSS: its fix is queued (the dial naming the exact series
from the view's own metadata, with no fetch before it).

## E's dial from the view's metadata (2026-12-24, pre-registered before its first counted visit)

*Why:* §E from two files measured the page's dial waiting for the pair's two fetches, +104 [+93, +109] ms on LOSS's first
picture against REL. *Decides:* whether naming the exact series on the dial from the view's own metadata removes that wait.
*Built* on `claude/exact-own-file-dial` (from `5ada02cb4`), the simplest of the three forms: `?exact=` carries the view
metadata's `exactSeries`, the stem of the exact file ingest writes beside the view (`ingest/from-parser/same.py:69`,
`ingest/from-parser/src/main.rs:203`), and the server finds it in the view's own study folder under `--root`, by the coded-UID
grammar alone (`SeriesName::beside`); the page's `await` on the pair before the dial is gone, and with it the dial's read of
the exact transport file. *Read in ingest first:* the form is not ruled out, since an exact series written at its tree name
`<Study>/<Series>.sbnd` has a coded stem; but no ingest path writes a pair into a tree today (the receiver places one
`<S>/series.sbnd` per package, and the view's own name `<stem>-q8-g8` is no coded UID), so the lab names both files.

* **The tree**: `claude/exact-own-file-dial` with `28c873d82:lab/one-bundle/log.patch`, built `--features lab-levers`; `dbts_b1-q8-g8`
  and `dbts_b1` coded here by `scripts/demo-series.sh`, hard-linked under a `--root` as `DBTS/VIEW` and `DBTS/EXAC`; the page's
  metadata is the view's with `exactSeries` `EXAC`, its name there (`run.mjs`), for both arms.
* **Arms**, alternating (`lab/order.mjs` over two): **REL** and **EF** (two files, `?exact=EXAC`, `oneDownloader`); cell nearby
  **X**; forms **LOSS** and **CLEAN**; the rig of §The trial, every reading of it.
* **Rounds**: 12 of each form; then, form by form, 12 more while EF's first-picture interval against REL is wider than twice
  its margin, up to 48.
* **The rule**: `28c873d82:lab/one-bundle/rule.py`, `ARM=EF REF=REL FIRST=REL`, the first picture (X) ruled: EF ties REL if the upper end
  of its 95 % round-paired interval is under the margin, 10 % of REL's median. That margin passed the waiting build (154 ms on
  LOSS), so the fix is read by a second, sharper line set here: **the wait is removed if the upper end on LOSS is under +50 ms**,
  half the wait measured. The press and the bytes against REL are reported by the same script, not ruled (§E from two files
  ruled them against E).
* *Prediction* (theory): EF's first picture ties REL on both forms and its LOSS Δ comes near the recount's E, which dialled at
  once (−1 [−5, +2]). *Refuted by* the upper end on LOSS at +50 ms or more.
* *Leads to*: removed, E's two files dial as one bundle did and the form stands; not removed, the first picture is traced before
  any other form is built.
* *A smoke, not counted*, before the count: one CLEAN visit of EF with the pair's two fetches held 3 s (`HOLD_PAIR_MS=3000`) on
  this branch and on `5ada02cb4`; predicted: the first picture under 3 s here, over 3 s there.

### E's dial from the view's metadata: the result (measured 2026-12-24 22:17 to 22:23 UTC, after its pre-registration `19e03c4ba`, 22:09:50)

*The smoke* (not counted; rows `dial-1224-smoke-fixed.jsonl`, `dial-1224-smoke-5ada02cb4.jsonl`): one CLEAN visit of EF with the
pair's fetches held 3 s: the first picture at 665 ms on this branch, 3 561 ms on `5ada02cb4`, as predicted; the press there was
served from the exact file (*✓ Lossless* 297 ms after it).

48 visits on the tree above, 12 rounds of each form, both decided at 12 (the first picture's interval 56 ms wide against a
margin of 47 on CLEAN, 28 against 158 on LOSS); **no error, no void**. Rows [`dial-1224.jsonl`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/dial-1224.jsonl),
the rule [`dial-1224-rule.txt`](https://github.com/dary-dc/wt-pacs/blob/28c873d82/lab/one-bundle/rows/dial-1224-rule.txt) (`ARM=EF REF=REL FIRST=REL`; its "short of 8
pairs" is XJ's, a cell not run). EF's round-paired median Δ against REL in ms, its 95 % interval, n 12 (*measured*):

| form | the first picture (X), ruled | the press (X), reported | link bytes (X), reported |
| --- | --- | --- | --- |
| CLEAN | −22 [−56, +1]; margin 47: **ties REL** | −8 [−23, −1] | −4 kB [−8, +84] |
| LOSS | **+8 [−8, +20]**; margin 158: **ties REL**, upper end under +50: **the wait removed** | −1 470 [−1 530, −1 217] | −4.9 MB [−6.2, −1.9] |

Medians (first picture / press, ms; bytes as sent for each byte needed over 9 669 784 B, derived): CLEAN REL 471 / 315, 1.00;
EF 451 / 301, 1.00. LOSS REL 1 585 / 2 632, 1.57; EF 1 592 / 1 159, 1.01.

**The prediction held:** EF's first picture ties REL on both forms and LOSS's Δ, +8 [−8, +20], sits beside the recount's E that
dialled at once (−1 [−5, +2]), where the waiting build measured +104 [+93, +109] (§E from two files; a comparison across two
runs, each paired within itself). *Scope:* as §E from two files: one 4-vCPU cloud container, headless Chromium, software
decode, the link relay, `dbts_b1`; times between interleaved arms in this container, never a reader's wait; no phone, radio or
lab host; QUIC only; no re-dial measured (a re-dial still reads the transport file and dials the view alone). The pair in the
tree is named by the lab, as no ingest path writes one there yet. **Verdict:** the dial names the exact series from the view's
metadata and waits for nothing; the server adds 4 lines (`SeriesName::beside`, the view's path read for its study), the
client a net 1 (`git diff -U0 5ada02cb4 dd4059227`, comments and blanks out, before `mod tests {`).

## Every session of a paired view (2026-12-24)

*Found* by a blind review of §E from two files (read, and shown in the downloader's test world): only the page's first
WebTransport dial named the exact file. A re-dial took the transport file's `wt_url`, which names the view alone, and a
WebSocket session built its pipeline with no exact file; on either, each ask `≥ N` was refused, where E from one bundle served
it on every link. *Decides:* how every session of a paired view reads the exact file.

* **(a) The server pairs alone**, from the view bundle's own `exactSeries`: *ruled out* (read). The bundle does carry it (the
  metadata ingest packs, `scripts/pair-check.mjs` `NAMING`), but the deploy serves `--root` (`deploy/server-start.sh:28`), so
  every paired view's session in the release would take the exact link's rules (`link.rs` `Media::rank`, an ask's write off the
  session's loop): not "release defaults unchanged", and a lab switch on the server to avoid it is one more flag.
* **(b) Built** on `claude/exact-own-file-redial` (`ce6899bb4`): the downloader keeps the first dial's `exact=` on the URLs a
  transport file gives (`keepExact`, before every re-dial and after a failed one) and on the WebSocket URL; `websocket.rs` builds
  its pipeline with `exact_for` as the WebTransport session does. What it removes: the WebSocket session's own case, its `None`.
  Client +4 code lines, server 0 net (comments and blanks out). Without `oneDownloader` no dial carries `exact=`, so nothing
  changes in the release.
* **Tests**, each mutated: a re-dial after a lost session dials the transport file's new `wt_url` with `exact=` kept after its
  own query, and its WebSocket URL with it, and the first dial's WebSocket URL carries `exact=` too (`downloader.test.mjs`
  `aRedialKeepsTheExactFile`; mutant `keepExact` returning `url`: all three checks failed; mutant the first dial's
  `wsUrl: cfg.wsUrl`: the first-dial check failed, added 12-25); a WebSocket session of a paired view serves entry `N + 2` from the exact file
  (`a_websocket_session_of_a_paired_view_reads_the_exact_file`; mutant the pipeline built with `None`: failed). That a
  WebTransport session dialled with `exact=` serves an ask `≥ N` was already tested (`with_an_exact_file_an_exact_ask_reads_the_exact_file`).

*Scope:* the downloader's test world (no browser, a fake transport) and the server's own tests on loopback; no timed run, as
the first dial is unchanged. The raw QUIC session (the native client's) still has no URL to carry the exact file and serves
the view alone; no native client asks exact frames today.

## For the owner

You asked whether one downloader could win on simplicity once a tie counts as a win. It was built as you would ship it, in
the product's own client and server under lab switches: the lossless frames served as extra frame numbers of the view's own
series, on one connection, below the reader's own requests and above the background fill. A first trial's slow jump after
pressing *Lossless* was traced to how the trial was built and fixed. Measured again on the fixed build, side by side with
today's release, the pause (two downloaders) and the pause that also cancels the lossless transfer when you leave the slice:
one downloader gives the lossless frame sooner than either pause on the three links decided (by 0.03 to 0.17 s); on the
lossy one it is not decided (0.02 s sooner than the pause, between 0.07 s sooner and 0.12 s later), a jump just after the
press as fast as the better pause on three links, the same first picture, nothing sent twice where both pauses send 4 to 5 MB
twice, and no more server work. It passes on the slow, LTE-like and clean links by the rule set before the run. On the
lossy link it is not decided: 19 of its 48 jumps there took 1.2 to 2.2 s (the other 29 under 1 s), where all 48 of the
cancelling pause's stayed under 1.2 s. Traced, that tail is the congestion controller's, not one downloader's build: today's
controller lets a connection send up to about twice what that link holds, in both designs, and a burst of losses follows in
about half the visits; one downloader then sends the lossless frame on that same overfull connection the jump uses, where
the pause keeps it on a connection of its own. With the controller's loss bound on, the bursts and the tail are gone and
the jump ties the pause (0.69 s against 0.68 s, uncounted). In code, one downloader removes the second downloader (about 53
client lines) and adds about 40 client and 75 server lines; the pauses add 54 client lines, 87 with the cancel. Your decision:
adopt one downloader, or keep two with the cancelling pause; the lossy link's tail favours the pause only under today's
controller, and goes with the loss bound.

*Added 2026-12-24.* As you asked, the lossless frames now stay in their own file, as ingest writes them, and the one
downloader asks the server for them by naming that file when it connects. Measured side by side with the one-file build,
it is as fast for the lossless frame and the first picture and sends the same bytes, on the clean link and the lossy one,
for about 28 more server lines. One cost was found and is queued to fix: this build's page waits for the lossless series'
details before it connects, which on the lossy link delays the first picture by about 0.1 s.

*Added 2026-12-24, later.* That wait is gone: the page now connects at once and the first picture matches the release (§E's
dial from the view's metadata). A second gap was found and closed: only the page's first connection named the lossless file,
so after a reconnect (a network change, a lost connection, a server restart) or on the fallback connection for networks that
block QUIC, every lossless request was refused. Each later connection now names it too (§Every session of a paired view);
today's release is untouched, and there was nothing to time.

## Brought to the release (2026-12-25)

*Why:* the owner, 2026-12-25: "the downloaders are good; after the final check, if everything is fine, they can be
merged". *Built* on `claude/one-downloader` from `claude/release-v0` `2b7610d05`, the design of §E from two files, §E's dial
from the view's metadata and §Every session of a paired view as **the only way**, without the trials (no lab key, no
`--exact-from`, no pause arm, no trial readings in the server's log). *Read*, the diff of `2b7610d05..dff7b49a7`:

* **Removed**: the second downloader (`View.connectExact`, the view worker's `connectExact`, the page's `connectExact` and
  its options), its session, and the page's fetch of the exact series' transport file (`pairOf` names the metadata
  alone); the `trigger` and `close` forwarded to two clients. The pause and its lab keys were never brought.
* **Kept from the trial as built**: the exact band under quinn's 0 and over the fill (`Media::rank`), an ask's write off the
  session's loop beside an exact file (measured with it, so kept), the exact file read through a reader of its own, the
  downloader's side path (`askExact`, `exactOn`, `keepExact`), and the WebSocket session naming the exact file.
* **Changed from the trial**, each with its test, each mutated:
  * The exact frames are **kept in the view's cache** as entries `N..`, as the second downloader's own cache kept them; the
    trial's side path kept no copy (§Fixtures and limits above). Test: `anExactFrameIsKeptAndReadAgain`; mutants no copy
    kept and the cache not read: each fails.
  * `?exact=` is **coded as the view's own path is**: a static host's `/id/` segment is the id's bytes in hex
    (`scripts/series-root.sh`, which the deploy runs), a tree's coded UID is itself. The trial named the exact series by
    its raw id, which the deploy's `/id/<hex>` layout would not find, so every press would have been refused there
    (read, not run before the fix). Test: `pair.test.mjs`'s `/id/` case.
  * A **dialling link names the exact series** (`exact`, a seventh field, optional) and the page's check refuses a link
    whose `exact` is not the metadata's `exactSeries`; the early dial carries `?exact=`. The trial dialled `?exact=` only on
    the page's own dial, so a dialling link's session, the deploy's AV1 view where its host is trusted, served no exact
    frame. Tests: `dial-link.test.mjs`, `list.test.mjs`.
  * A fill **reaching an entry `≥ N` is refused**: the release's `stream_frames` always names its end, so the trial's cap
    of an open fill at `N − 1` has no case left. Test: `under_exact_from_a_fill_reaching_an_exact_entry_is_refused`.
* **Counted** (code lines, comments, blanks and tests left out; `git diff -U0 2b7610d05 dff7b49a7 -- client server`): client
  +62 −42, server +97 −27.
* **Left as is, named**: `view.js` still keeps its downloaders in a list (one entry now); the raw QUIC session reads no
  `exact` (no native client asks an exact frame); `--series` serves no exact file (the deploy pairs only under `--root`).

## The final check (2026-12-25, pre-registered before its first counted visit)

*Decides:* the merge (the owner: "if everything is fine, they can be merged"). **Fine** is a tie or better against the
release on each of the first picture, a step, Lossless on a press, a jump, and the bytes sent for each byte needed, on
both links; anything else is **not fine**, with its reason.

* **Arms**: **REL**, `claude/release-v0` `2b7610d05` as it serves a pair (the view and its exact series on two servers
  under `--series`, two downloaders); **OD**, this branch (`claude/one-downloader`, the commit the result names): one
  server under `--root`, the two series laid out as `scripts/series-root.sh` lays them (`/id/<hex>`), one downloader. Each
  from its own tree, its own client and static host, `lab/one-downloader-check/log.patch` applied (two log lines, no
  behaviour). Alternated each round by `lab/order.mjs`.
* **Fixtures**: `dbts_b1` (50 frames, 2560×3328, 10-bit stored) coded here by `scripts/demo-series.sh` as its exact HTJ2K
  series and its view `dbts_b1-q8-g8`; preset `nearby`; headless Chromium, software decode; one 4-vCPU cloud container,
  servers and page on CPUs 0–2, the relay on CPU 3. This container's times between interleaved arms: a mechanism's numbers,
  never a reader's wait.
* **Links**: **LTE** (19 ms each way, 50 Mbit/s, 3 300 packets of queue, 0.1 % loss) and **LOSS** (20 ms, 20 Mbit/s, 200
  packets, Gilbert-Elliott loss of mean 1 %), `28c873d82:lab/exact-pauses/run.mjs`'s forms on `lab/scripts/link_impair.py`.
* **Cells**: **X**, the first picture, then a step to slice 1 as soon as the slider shows (the paint of slice 1), then
  Lossless pressed on slice 1 one second after the first picture (the exact paint of slice 1), then the refill to quiet and
  the bytes; **XJ**, Lossless pressed on slice 0 one second after the first picture and a jump to the last slice 100 ms
  later (its paint).
* **Readings**: `firstShown` (X and XJ pooled), `stepMs`, `xMs`, `jumpMs`, ms on the page's clock; `sentPerNeeded`, quinn's
  `udp_tx_bytes` summed over every session of the visit against the bytes of each distinct frame the servers wrote (X, a fill
  completed only).
* **Rounds**: 6 of each form and cell. A form whose margined interval is wider than twice its margin on any reading gets 6
  more rounds, once; at 12 each reading's verdict stands.
* **The rule** (`lab/one-downloader-check/rule.py`): each reading OD − REL, paired by round, its median and 95 % bootstrap
  interval; a timed reading is a tie or better when the interval's upper end is under its margin, 10 % of REL's median
  and at least 17 ms (one paint at 60 Hz); `sentPerNeeded` when the interval's lower end is at or under 0. Errors and void
  visits are reported and left out of the pairs.
* **Predictions** (theory, from the trial above): the first picture ties (the dial is the view's alone in both); the step
  ties (both fill the same way); Lossless on a press ties or is faster (§The recount's result: E faster than PR on LTE;
  REL has no pause, so REL's exact frame shares the bottleneck with the fill on its own connection, as OD's does on one);
  the jump ties on LTE and may lose on LOSS (§E's LOSS J1 tail traced: the controller's loss bursts on one connection);
  `sentPerNeeded` ties (nothing sent twice in either). *Refuted by* any reading's interval upper end at or over its margin.
* **Leads to**: fine on both links, the PR is ready for its blind review and the merge the owner allowed; not fine, the
  reading that lost is named, the PR stays a draft, and a fix row is appended.

### The final check's result (measured 2026-12-25 03:25 to 04:14 UTC, after its pre-registration `299731914`, 03:14:53)

*Run* at `299731914` (OD) and `2b7610d05` (REL), each with `log.patch`; raw rows
[`final-1225.jsonl`](../../../lab/one-downloader-check/rows/final-1225.jsonl), its log, the rule's lines
[`final-1225-rule.txt`](../../../lab/one-downloader-check/rows/final-1225-rule.txt), the bytes' lines
[`final-1225-bytes.txt`](../../../lab/one-downloader-check/rows/final-1225-bytes.txt). Six rounds left both forms not
decided (the step's interval wide, 15 of 48 visits void), so the protocol's six more ran: 12 rounds, 96 visits, 25 void
(the relay's own p99 lateness over 1 ms, this container's), no error.

| reading | LTE: OD − REL (ms, round-paired median, 95 %), n; REL's median | LOSS | the rule |
| --- | --- | --- | --- |
| first picture | −4 [−11, +10], n 22; 1 175 | −14 [−26, +10], n 10; 1 294 | tie, both |
| a step | +7 [−31, +49], n 11; 191 (margin 19) | −12 [−43, +33], n 5; 202 (margin 20) | **not shown a tie**, both |
| Lossless on a press | −68 [−105, −30], n 11; 570 | **−1 446** [−1 484, −807], n 5; 2 651 | faster, both |
| a jump after the press | −22 [−98, +3], n 11; 504 | −681 [−1 266, −299], n 5; 1 617 | tie or better, both |
| bytes sent for each byte needed | 1.0198 against 1.0204: −0.0006 [−0.0008, −0.0004], n 11 | 1.031 against 1.578: −0.52 [−0.77, +0.43], n 5 | tie or better, both (read as below) |

* **A deviation, the rig's** (read after the run): this repository's relay prints no `last_full`, so the refill reading was never
  taken and every X visit ran to the 45 s cap; `rule.py`, which pairs bytes only for a refill under its cap, paired none.
  Each of those visits' fill had completed (`fillDone`), so the bytes are read with that alone (`bytes.py`); the refill is
  not reported.
* **Bytes on LOSS**: REL sends 1.45 to 1.80 bytes a byte needed in all 12 visits, both its connections losing 2 to 3 MB each;
  OD 1.028 to 1.041 in 10 of 12 and 1.94 and 2.00 in two (a loss burst of about 9 MB on its one connection, the controller's,
  §E's LOSS J1 tail traced). Not explained here why REL's two connections lose more in every visit; one bundle's trial sent
  nothing twice in either (§The recount's result).
* **The predictions**: the first picture, the press and the bytes held; the jump beat its prediction on LOSS (OD faster by
  0.68 s, where the trial's E lost a tail to PR: REL here has no pause, so its exact frame and its fill compete on two
  connections); the step's tie is not shown.

**A defect found by the page checks and fixed** (`lab/one-downloader-check/pair-check.mjs`, the pair from one `--root`
server with the WebSocket on): over QUIC and over the WebSocket a press paints its slice exact, and an older server (the
release's binary, which reads no `?exact=`) refuses the press by name, "lossless: frame 50 unavailable … out of range",
the view still shown. **A lossless frame in flight when the session went** was failed as a refusal in 2 of 3 runs
([before](../../../lab/one-downloader-check/rows/pair-check-1225-before-fix.txt)): the side path passed the closed
session's reason where the consumer reads `lost` as `true`, so the controller never asked again, where the release's second
downloader re-asked it as any owed ask. Fixed: an exact ask lost with its session is asked again on the next
(`askExact`, the view's `lost` rule); test `aLostExactAskIsAskedAgain`, its mutant (the old line) failing; the page check
then 6 of 6 ([after](../../../lab/one-downloader-check/rows/pair-check-1225-after-fix.txt)). The timed run predates the
fix, which changes only a lost session's path (theory: no reading moved).

The demo's own check (`client/viewer/demo-check.mjs`, the pair through `scripts/demo-pair.sh`'s one server) passes, fill and
on demand, the lossless frame painted; the gate passed at `cf557c05a` in this container (CI did not run).

**Older pieces** (read): a dialling link from an older list carries no `exact` and is refused by the page's check, "open the
series from the list again" (`dial-link.test.mjs`); the page and the server are released together, so neither older case
reaches a reader of one release.

**Verdict, by the rule** (scope: one 4-vCPU container, headless Chromium, software decode, the link relay's LTE and LOSS,
`dbts_b1` at `nearby`): **not fine: the step is not shown a tie.** At 12 rounds its interval reaches +49 ms on LTE and +33 on
LOSS against margins of 19 and 20, its medians +7 and −12 ms; every other reading is a tie or better on both links, the
press faster by 0.07 s on LTE and 1.4 s on LOSS. A measurement of the step alone, five steps a visit, is queued
in the work ledger; the merge waits on it.

## The step alone (2026-12-25, pre-registered before its first counted visit)

*Decides:* whether one downloader slows a step, which §The final check's result left not shown a tie; the merge waits on
it. **Fine** is a tie or better on both links; **not fine** names the link and the reading.

*What differs at the first step* (read in `2b7610d05..0b60460c0`, theory, not measured): the slider shows and the exact
side starts in the same task in both arms. **REL**'s `connectExact` makes a second downloader worker, its OpenJPH decoder
and a second WebTransport session to a second server; **OD**'s `exactOnView` posts one message to the view's downloader,
which spawns one OpenJPH decoder worker (`exactOn`, outside the fill's pool) and dials nothing. On the server, beside an
exact file, OD ranks the fill under the exact band (`Media::rank`: the fill's order among itself kept, a view ask still
above it) and writes an ask's frame off the session's loop. No step of OD's waits on anything REL's does not: OD does a
subset of REL's work at that moment, on fewer threads and one connection. No cause is read that predicts OD slower, so
none is measured alone; the step is measured with more steps a visit.

* **Arms**: **REL**, `claude/release-v0` `2b7610d05`; **OD**, `claude/one-downloader` at `0b60460c0` (the product as the
  final check's result left it; later commits on the branch change only `lab/` and `docs/`). Each served and built as §The
  final check names, `log.patch` applied; alternated each round by `lab/order.mjs`.
* **Fixtures**: as §The final check: `dbts_b1` as its exact series and its view `dbts_b1-q8-g8`, coded afresh in this
  container by `scripts/demo-series.sh`; preset `nearby`; headless Chromium, software decode; one 4-vCPU cloud container,
  servers and page on CPUs 0–2, the relay on CPU 3. Times between interleaved arms on this container: a mechanism's
  numbers, never a reader's wait.
* **Links**: LTE and LOSS, as §The final check.
* **Cell S**: the first picture, then as soon as the slider shows a step to slice 1, and each next step (slices 2 to 5) as
  soon as the last step's slice is shown (`lab/one-downloader-check/run.mjs`, `CELLS=S`). No press, no bytes.
* **Reading**: `stepMs`, the median of the visit's five steps, each from the slider's input to its slice's `shown`, ms on
  the page's clock; the five kept in the row.
* **Rounds**: 12 on each link, 48 visits, no extension.
* **The rule** (`lab/one-downloader-check/rule.py`, unchanged but for cell S pooled into `stepMs`): OD − REL paired by
  round, its median and 95 % bootstrap interval; a tie or better when the upper end is under the margin, 10 % of REL's
  median and at least 17 ms. Void visits (the relay's p99 lateness over 1 ms) and errors are reported and left out of the
  pairs; at 12 rounds the verdict stands whatever the interval's width.
* **Predictions** (theory, from the read above): a tie on both links; OD's median at or under REL's. *Refuted by* the
  interval's upper end at or over its margin on either link.
* **Leads to**: fine on both, the PR goes to its blind review with every reading of the final check a tie or better; not
  fine, the cause is read in the visits' rows, fixed by its design with its test, and the step measured again.

### The step alone: the result (measured 2026-12-25 05:13 to 05:17 UTC, after its pre-registration `f70aa6d61`, 05:07:49)

*Run* at `0b60460c0` (OD) and `2b7610d05` (REL), each with `log.patch`, the fixtures coded afresh in this container; one
uncounted smoke visit pair on LTE before the count. Raw rows [`step-1225.jsonl`](../../../lab/one-downloader-check/rows/step-1225.jsonl),
its log, the rule's lines [`step-1225-rule.txt`](../../../lab/one-downloader-check/rows/step-1225-rule.txt), the steps one
by one [`step-1225-by-step.txt`](../../../lab/one-downloader-check/rows/step-1225-by-step.txt). 48 visits, none void, no error.

| link | OD − REL, the visit's median step (ms, round-paired median, 95 %), n | REL's median | margin | the rule |
| --- | --- | --- | --- | --- |
| LTE | −3 [−13, +7], 12 | 128 | 17 | tie or better |
| LOSS | −14 [−44, +7], 12 | 185 | 19 | tie or better |

* **The predictions held**: a tie on both, OD's median under REL's on both. `rule.py` prints LOSS "not decided: rounds
  owed" (its interval 51 ms wide against twice the margin, 38): that clause is the final check's extension, which this
  protocol does not have; at 12 rounds the verdict stands.
* **The first step alone** (derived, not ruled), OD − REL round-paired median: +1 ms on LTE, −8 on LOSS; each arm's median
  182 and 183 ms on LTE, 183 and 180 on LOSS. The final check's +7 and −12 at n 11 and 5 were the same tie read with
  fewer pairs.
* **One step that moves** (derived, not pre-registered, not ruled): on LOSS the second step's paired median is +97 ms,
  95 % [−66, +175], its pairs from −323 to +561; no other step of either link moves past ±13. Its interval spans 0, and
  (theory) under the loss model a burst lands on whichever step is in flight; nothing here shows a cause, so no fix
  is owed by it. A step taken on LOSS with more visits would read it, if a later change gives reason to.
* **Rerun of the final check's rows** through the changed `rule.py`: its lines unchanged.

**Verdict** (scope: one 4-vCPU container, headless Chromium, software decode, the link relay's LTE and LOSS, `dbts_b1` at
`nearby`, steps to slices 1 to 5 from the first picture): **fine: one downloader does not slow a step.** With the final
check's other readings, every reading is a tie or better on both links.

*For the owner:* the last check left one question: does putting the lossless frames on the same downloader make moving
to the next slice slower? Each visit now took five steps instead of one, which gives a steadier number. Moving a slice
takes the same time with one downloader as with the release's two, on both the good and the lossy link (within 3 and
14 ms, both in favour of one downloader, under the 17 to 19 ms a reader could see). The one odd step (the second on the
lossy link) is within noise. Nothing in this run argues against the merge; the blind review comes next.
