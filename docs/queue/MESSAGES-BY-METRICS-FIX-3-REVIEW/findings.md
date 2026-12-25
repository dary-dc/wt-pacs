# MESSAGES-BY-METRICS-FIX-3-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-25, of `docs/design/protocol-metrics.md` on
`claude/messages-by-metrics` at `d9b23a625` (PR 826 into `claude/ideal-protocol`), against B1 and n1–n4 of
`docs/queue/MESSAGES-BY-METRICS-FIX-2-REVIEW/findings.md` and the fix row's plan. Nothing was measured. Labels: **read**
(code or a page), **derived** (arithmetic, or a run of the repository's own script on its committed rows), **theory**.
Fixtures behind every number: `lab/want-message/`'s rig (r40 and r150, 20 Mbit/s each way, a 100 ms queue, no loss,
`run.mjs` line 18), `dbts_b1`'s 2.15 MB frames, one cloud container; nothing here is a phone's time.

## What was checked and holds

* **Only the page and its line doc changed** (`git diff --stat 60132efbf d9b23a625`). Merged in a scratch tree onto
  `claude/ideal-protocol` at `68db0d66a`: no conflict, every line doc within 12 288 B (`transport.md` 12 287),
  `scripts/comment_budget.sh` passes.
* **B1 closed: every event that makes a frame owed again now sends a want (read; theory for I).** Each path in
  `client/transport/downloader.js` at `d9b23a625` that puts a frame back on the wire maps to a line of §6's page loop:
  a decoder replaced (`replace` → `again` → `bytesAgain`, and `fromKeyframe` for the group's earlier frames no record
  holds) is *decoder lost*; a kept keyframe failing its decode (`uncached`) is *fail* and *cache let go*; a queued cache
  read let go while the want holds it (`unqueue`) is *cache let go*; `fail` (which today calls `serveWant`) is *fail*;
  a new session (`resume`) is *on re-dial*. The still reader of B1 (fill ended, decoder replaced) now sends the want at
  the event, so the server sees the frame; if it is skipped as open, the after-a-want rule's "no byte" branch covers it.
* **n1 taken, and the rule still fires for a real skip (theory).** A frame skipped as open has nothing of its own
  landing: with later frames landing, the "one after it" branch fires; on a quiet link, the "no byte for a round trip +
  25 ms" branch does. §6's wording ("while no byte has landed for a round trip + 25 ms") is a sliding window, which is
  what makes the skipped frame last in the order, behind a kept-owed body still landing, fire once that body ends.
* **The derived numbers recompute.** 7 and 8 × 2.15 MB at 20 Mbit/s are 6.02 and 6.88 s; ÷ 175 ms, 34 and 39 wants
  (the page's "35 to 40", rounded up). `python3 lab/want-message/summary.py lab/want-message/rows/best.jsonl`: C has 3
  (RETURN) and 5 (SCROLL) steps over 3 s at r150, A 2 on r150's SCROLL, A+ and C+ none (n2 right).
  `rows/calibration.jsonl` summed by step: A r150 SCROLL 27 076 ms, A+ at 437 500 B 113 873, 875 000 B 89 440,
  1 750 000 B 30 918; 113 873 ÷ 27 076 = 4.21 (n3 right). n4 taken: the slowest-step line is now the trial's bar.

## Blockers

None.

## Minors (for the gathering row; m2 also for the build row of I)

* **m1. "Only a skip trips it" is too strong (theory).** The trigger still fires for a frame not skipped, in three
  cases, each costing a message up and, since a want resets the server's walk, a fresh chance of §3.1's second-bullet
  duplicate (a frame acknowledged but not yet read by the page): (a) after a gesture's new order, bytes already in the
  network are not re-ranked, and on the rig they hold up to a round trip's bytes plus the 100 ms queue (r150: 375 +
  250 kB, about 250 ms; r40: 100 + 250 kB, about 140 ms; derived), so the new head waits behind them while a later
  frame's head lands, and at one re-send a round trip + 25 ms that is up to 2 wants at r150 and 2 to 3 at r40, not "one
  want too many"; (b) on a quiet link, the first byte after a want arrives a round trip **plus the server's turn and the
  page's read** later, so the "no byte" branch fires whenever those pass 25 ms (the server's reads are under 5 ms on the
  hosts `docs/adr/disk-access.md` measured; the worker's read delay is not measured); (c) on a lossy link, a lost head
  packet while later small frames of the same flight land (the small-frame cell; the rig has no loss, so not in the
  trial). Say "a skip, or bytes landing out of the order" and count the trial's re-sends per cell.
* **m2. The event's want and the rule's re-send must pass no "differs from the last sent" test (read).** §6's gesture
  line sends only "if its head … or its set differ from the last sent"; the event line and the rule do not say they skip
  it. C's built `sendWant` (`downloader.js` line 526, which I is built from, §6's trial) returns without sending when the
  wire equals the last want's frames still wanted. A rule re-send is that equal list by definition, and after a stop or
  timeout the frame is still named, so the same test would swallow both and leave B1's stall (theory). One clause in §6:
  "sent even when equal to the last; a want, not a change, restarts the server's walk".
* **m3. "At most one an animation frame" names a clock the events' side may not have (read).** The downloader is a
  worker (`downloader.js` line 2) and today asks the wire at once from `fail` and `toWire`; the gesture's pace is the
  page's (`client/README.md`, `requestAnimationFrame`). Name the downloader's own coalescing (a microtask or a timer),
  or say the bound is the page's and the event's want rides the next one.
* **m4. "A's 26.9 s quoted here before was an r40 row"** (§3.2, *Checked and right*): 26 857 ms is A+'s r40 row at
  325 000 B (`calibration.jsonl`), not A's; say "A+'s r40 row at 325 000 B".

## Verdict

B1 is closed: every event that makes a frame owed again now sends a want, and the after-a-want rule then covers the
skip, as long as the want is sent even when it equals the last (m2). The trigger still fires for frames not skipped
in narrower, bounded cases (m1), none a stall. No blocker, no fix row. Not merged (the row's rule).

ready to merge: claude/messages-by-metrics, d9b23a625 (into `claude/ideal-protocol`, PR 826)
