# LIST-SIMPLEST-SERVER-REVIEW: findings

Blind review, 2026-12-31, of `docs/queue/LIST-SIMPLEST-SERVER/page.md` and its `model/` (ledger, page at `2f1f24df4f`),
by a session that wrote none of it, against its brief in `docs/queue-list-2026-12-30.md`, the spec
`docs/queue/LIST-DESIGN/page.md` draft 7 and the code it cites at `claude/ordered-list` `2b7c5af0da`. Fixtures: that one
commit; the model of `claude/list-two-gains` `6b5bc3e411` with the page's `mem.diff` (its fixtures, unchanged: `dbts_b1`'s
~2.14 MB and 50 KB frames, links r40 r150 c725 c725q, D 15, L 64 KB), run in a cloud container: orders and byte counts only,
never a reader's time. Nothing built; no phone, browser or lab host.

## What holds

* **The model reruns exactly** (rerun): `mem.diff` applied to `model.mjs` at `6b5bc3e411` gives `mem.mjs` byte for byte;
  `grid.sh` gives `rows.jsonl` byte-identical (4 608 rows), and `grid.py` and `stops.py` give `grid.txt` and `stops.txt`
  unchanged. Every count the page quotes from them was recomputed and matches: 603 twice against 10; 1.749 and 3.083 bytes
  per byte needed; `none+begun` 554 and 1.625; way 2's 24 and 139 more, and 11 never-come visits at ack delay 25 ms; 3b's
  6 to 8; way 1's 14 and 2; waits under 3a, 3b and 7 identical in all 576 visits; TURN-CLOCK 1 429 and 1 539 ms; up to
  0.96 s elsewhere (c725 RUN, 956 ms at sight lag 50).
* **The two lists are load-bearing** (mutant, rerun): the arm `leftout` without them (`trick` off), sight lag 0, ack delay 0,
  four frames lost, leaves frames never written in BURST, SMALL and SMALL-AT-ROWS on every link (`stuck` 20 or 595); with
  them, 0 visits. The model's page sends lists "whenever they change but by landing", as spec §3.2 and `downloader.js` do.
* **Reading** (read at `2b7c5af0da`): `asks.rs` 87 lines before its tests, a `mpsc::channel(ASKS_AHEAD)`, `ASKS_AHEAD` = 8
  (`planner.rs` l. 7); `written: Vec<bool>` (l. 62), `list_step` "first frame not yet written" (l. 170); `Command` holds
  `Frame`, `Fill`, `List`, `EndStream`, `EndSession`, `Failed`; `UNDER_WAY` = 2 MiB and `SHALLOW_SEND_BUFFER` = 64 KiB
  (`tuning.rs` l. 97–100); `link.rs` `acks: JoinSet` (l. 52); `downloader.js` l. 611–616 `landedHere` and the
  `priority !== "ask"` filter; `frame-session.ts` `pumpFramedStream` `onHead` (l. 185–190).
* **The tokio quotes are verbatim** (sourced, tokio 1.53.3 as in `Cargo.lock`): `sync/watch.rs` l. 3–4 and l. 521–522,
  `sync/notify.rs` l. 44–45.
* **§1's formula and table** (derived, redone): r40 B ≈ 2.14 + 0.064 + 0.10 = 2.30 MB, 0.86 s a frame; small frames 0.21 MB,
  5 frames; c725 small W + S = 2.15 MB, 43 frames. The scale table's twelve cells recomputed, all right.
* **§2.3's argument holds** (theory): a history 1 whose frame is acknowledged but not yet seen by the page's code (within j)
  gives the server write, ack, list without, list with: the order of a history 2. No rule on those alone avoids both.
* **3a's loop** walked through the five orders of events and the flick of *For the owner*: no frame never; twice only for a
  frame left out and named again while on its way. The proposal stands as the simplest form found that keeps "never" out by
  construction.

## B1 · The lines of each way are not given, and the choice is said to rest on them

The brief's (2) asks, for each way, "its size, who sets and clears it, how each goes wrong …, and the lines". §2.1's table
has no lines, and §4 ends "Which way to choose is decided by correctness and by lines". The owner's choice in §5 and *For
the owner* is 3a against way 7, but way 7's lines (server and page) are not counted, only 3a's (the slot about 20, the merge
3, the page 3). *Fix:* a lines column in §2.1 for ways 0, 1 (the build), 2, 3a, 3b and 7 at least (server and page, about,
by function, as §5 does), and §5's choice for the owner restated with 3a's and 7's.

## Minors

* **m1 · 3a's twice is 1 to 5 frames, not 1 to 4** (rerun): c725 AWAY-BACK-100 at sight lag 10 and 50, ack delay 0, writes
  5 frames twice (1.336 bytes per byte needed, the page's own "1.34"). §2.1, §5, *For the owner* and the Result say 1 to 4.
* **m2 · §1's table, c725 frames of 2.14 MB: "≤ 3 frames"** against the page's own ⌈B ÷ S⌉ = ⌈4.24 ÷ 2.14⌉ = 2 (derived).
  Either 2, or say the count includes the frame straddling each end, and then r40's becomes 3 as well.
* **m3 · The pseudocode's page sends a list "whenever what it lacks changes"**, which includes a landing; spec §3.2 says
  "It sends nothing when a frame lands", and the model and `downloader.js` do not. 3a does not need a list at landing: the
  next list clears the mark, and the two lists cover a loss before it. Say "as today: when the want changes but by landing".
* **m4 · The proposed spec lines omit §2.1**: "The next frame the server writes is the first of the newest list it has not
  written" no longer holds under 3a (AWAY-BACK writes a frame it has written). Propose "… not marked written" there too.
  The spec's §4 also gives `asks.rs` as "about 60 lines"; it is 86–87: say so and propose the line.
* **m5 · "No fix row … (§2.2, column 1)"** cites a column that says **never** for a frame lost at once: that column is
  way 1 without `request_frame`. Say the build keeps every promise with `request_frame`, which §2.2 does not tabulate.
* **m6 · Way 6's "twice: only when a loss reorders two frames"** (theory): with a count that only says "every write up to
  n seen", a frame seen ahead of a missing one and then lost has a number over the count, so it waits until the missing one
  lands: a wait, not twice. Correct the cell or show the twice.
* **m7 · 3b's and way 2's "never" rest on a list arriving before the ack of a frame already received**, which the model
  allows freely at ack delay 25 ms. RFC 9000 §13.2 (sourced): "When sending a packet for any reason, an endpoint SHOULD
  attempt to include an ACK frame if one has not been sent recently." So the list's own packet usually carries the ack; the
  order stays possible (a SHOULD, an ack "sent recently", the server's tasks reading ack and list apart), so §2.3 and the
  choice of 3a over 3b stand. Label the 6 to 8 and 11 visits as the model's ack order, not the client's, and quote the RFC.

## Observation (no action asked)

* `watch` is ruled out because "its receiver only reads the value"; a cloned `watch::Sender` with `send_modify` and
  `send_if_modified` (tokio 1.53.3 `sync/watch.rs` l. 1104, 1171) would let both sides write. Mutex + Notify is no longer;
  either is fine.

## Verdict

The page's answer holds: the owner's loop without memory sends frames twice, the page cannot fix it alone, and 3a is the
smallest server state that never loses a frame, at the cost of a frame left out and named again while on its way. The
model reruns exactly. B1 and m1–m7 are corrections to the page, not to its answer: one fix row, LIST-SIMPLEST-SERVER-FIX,
and its review.
