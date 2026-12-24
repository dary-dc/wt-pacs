# MESSAGES-COMPLETE-REVIEW: findings

Blind review (this session wrote none of the work) of `docs/design/protocol.md` at `claude/ideal-protocol` `e15fb2378`
(draft PR 763, into `claude/release-v0`), against MESSAGES-COMPLETE's brief (`docs/queue-measure-2026-12-22.md`) and the
code the page names, `claude/release-v0` `8d8f81d40`. 2026-12-24. Docs only: nothing built or run but the docs steps below.

## What was checked (read)

* **The brief's five items** are each on the page: §0 (every message, both directions, the frame's header, the closes
  and their codes, the exact ask), §7 (the rule, three memory options simplest first, the ways to lose a frame, x for
  each), §8 (a jump: cases, lines, what either cannot say), §9 (tracked, by whom, what it answers), §10 (one downloader),
  and a one-screen summary at the top. The 12-23 recommendation C is withdrawn in place, §2-§6 kept as the record
  (the `disk-access.md` §2 model).
* **§0 against the code at `8d8f81d40`**: the five `FodMsg` kinds (`common/fod/src/lib.rs`); every byte count recomputed
  with `json.dumps(..., separators=(',',':'))` + 4 (36, 38, 26, 43, 60, 23, 24, 85, 41 B; `?ask=frame:0` 12 B,
  `?ask=fill:0-55` 14 B): all as written. The frame's head `[4B BE len][4B BE index]`, length under 4 or over 64 MiB
  refused (`frame-envelope`); `frame index N out of range (M)` (`planner.rs:178`); close codes 1-5 and WebSocket
  4000 + code (`server.rs:631-634`, `websocket.rs:147`, `series_tree.rs:64`); 0x100 `server stopping`; a stopped media
  stream logged and the session going on (`link.rs:143`); `parse_opening_ask` returning `None` for malformed or out of
  range; `askDepth: 4`, `ASKS_AHEAD = 8`, `FRAME_TIMEOUT_MS = 15_000`, "already requested", `deliver` dropping a frame
  with no waiter and no owed list; `end_stream` sent by no product client (only the TS/WASM sessions' methods and the
  contract rig, `clauses.ts:135`); `end_session` sent by none (a FIN maps to `Command::EndSession`, `server.rs:536`).
* **§7's "today's server keeps no memory"**: `Planner::next` keeps `in_hand` and the running fill only; the one set,
  `Fill::served`, is behind `lab-levers` (`fill_resumes`) and holds frames an ask served after that ask; the only other
  per-frame record (`link.rs` `written`) is `#[cfg(test)]`. Holds.
* **The measured ratios traced**: 1.24-1.29 (`the-window-from-the-delivered-rate.md` line 82 on `claude/sent-bytes-fix`);
  1.00 with `fill_ended` (PR 667's body: "the jump's unshown share 0.000 on every WT visit against 0.235–0.294",
  `a-jump-writes-each-frame-once.md` §8: `dbts_b1`, needed frames 0-15 and 40, relay, 20 Mbit/s, 40 and 150 ms, GitHub
  runners); 1.050 and 1.002 (PR 774's body: `dbts_b1-q8-g8`, LTE stand-in, 12 rounds). All quoted with their fixtures.
* **§10** against `exact-frames-as-further-indexes.md` on `claude/one-downloader-trial` (`a2eb29d45` an ancestor): "E
  sends **nothing twice** of its own"; the view frame 14 written twice on LTE in every arm is the opening run's
  out-of-order end, PR 774's cause. Holds.
* **Derived**: 7 B at 56 frames, 125 B at 1 000; 1 + 3/65 = 1.046 ≈ 1.05; 1 + 4/65 = 1.062 ≈ 1.06. Arithmetic right (see m2).
* **Docs steps** at `e15fb2378`: every `docs/lines/*.md` within 12 288 B; `scripts/check_links.py`: 3 unresolved, all in
  `docs/cloud-queue.md` and `docs/av1/queue.md`, the same 3 on `claude/release-v0` `8d8f81d40` itself: not this page's
  (aside A1). No queue, campaign or private name in the page.

## Blocker

**B1. The page calls the opening's duplicate today's, and its fix one on its own branch; the fix is in the code the page
read.** PR 774 (`downloader: the next run once the run's last owed frame lands`) merged into `claude/release-v0` at
`f28f488eb`, 2026-12-23 23:56 UTC; `git merge-base --is-ancestor f28f488eb 8d8f81d40` holds, and `downloader.js` at
`8d8f81d40` carries its hunk (`if (owed && !owes(from, to) && runs === issued) issueFill();`). Yet the summary's
"today (read)" column gives "the next list issued before the last one's frames landed, 1.050 × … (1.002 × with its
fix, PR 774)"; §7's table "1.050 today"; and *For the owner* "Each has a fix built and measured on its own branch". So
the table the team is shown, read as today's code, is wrong on one of its two causes, and the owner reads two fixes to
merge where one is already in. **Fix (MESSAGES-COMPLETE-FIX):** today's x on the opening is 1.002 (measured, PR 774,
in the release since `f28f488eb`); the "today" row names one live cause (a jump during a list) and the opening's as
fixed; *For the owner* says one fix is in the release, `fill_ended` (PR 667) is the one still to merge. The
recommendation does not move.

## Major

**M1. "No memory" names the recommendation, but what it recommends keeps the middle column's bit.** §7's table marks
*no memory* (the server keeps "nothing past the running list") as recommended, while the summary's proposed column says
"a bit a frame, for its report only" and §9's first row counts "written more than once … from the bit a frame of §7",
which is *memory for the reports only*. Both send alike, so no frame is lost either way, but the owner is asked "yes or
no to no memory" and the page shows two answers. In the same fix: the recommendation is the middle column, "no memory
that changes what is sent" (as the summary's line 26 already puts it), and §7's table marks that column.

## Minor (for the gathering row, no fix row of their own)

* **m1.** §0's list row: "the native client's `next`" sends `stream_frames`; it is `Session::fill`
  (`client/native/src/transport.rs:87`), `next` reads events. The same row omits `issueFill`'s third condition, no
  ended list still owed (`ended.size === 0`, `downloader.js:500`).
* **m2.** The asks held at a jump: §7's table "up to `D` … 1 + `D`/`W`, 1.06 at a 65-frame window"; §8 and the summary
  "`D` − 1 = 3 … 1.05". §8's reasoning (J is asked once one ask lands) gives `D` − 1; §7's row should say the same.
* **m3.** §7's cache row: "the in-memory part drops a frame once full, `cache.js`". `cache.js` evicts nothing ("Nothing
  is evicted"); past 256 MiB in memory, where OPFS refuses, a new frame is not kept (`remember`), and a frame failing its
  digest is dropped on read. The consequence the row draws (wanted again, asked again) stands.

## Aside

* **A1.** `scripts/check_links.py` is red on `claude/release-v0` `8d8f81d40` itself (3 unresolved in
  `docs/cloud-queue.md`, `docs/av1/queue.md`); MESSAGES-COMPLETE's "links pass by hand" holds for the page only.

Not merged, as the brief says.
