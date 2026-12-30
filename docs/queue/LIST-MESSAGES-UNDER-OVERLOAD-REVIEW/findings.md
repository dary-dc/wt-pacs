# Review of LIST-MESSAGES-UNDER-OVERLOAD

2026-12-30, LIST-MESSAGES-UNDER-OVERLOAD-REVIEW, blind (this session wrote none of the work). Read: `LIST-MESSAGES-UNDER-OVERLOAD/page.md` at
`e5194dfa1c`, `claude/ordered-list` at `36a13101a6` (the commit the page names; the branch's tip `18a4d6a348` differs only in
`client/transport/ts/test/`), `claude/release-v0`. Labels: **read**, **measured** (run here), **derived**, **theory**.

**Verdict: fix rows.** The page's reading of the page side holds: the counts, the bytes and the derived numbers recompute, and no cap on
the page is right. One blocker. The rule proposed for the server does not reach the newest list in the server as built, so the fault the page found stays
open.

## What was checked, and holds

* **Counts (recomputed).** `up.py` rerun on `lab/want-message/rows/fixed-tip-{gestures,small,opening}.jsonl` of
  `claude/list-losses-traced`: the output equals `messages.txt` line for line (75 lines). §2's table matches it, but see m2.
* **Derived numbers (recomputed).** 2.1 MB × 8 / 20 Mbit/s = 0.84 s. 2.1 MB / (8 × 16 ms) = 16.4 MB/s ("under about 17").
  1.13 kB / 0.31 s = 3.6 kB/s. ACKs: 20 Mbit/s / 1 200 B / 2 × 50 B = 52 kB/s. 65 000 lists/s × 1–2 µs = 0.065–0.13 core.
  A round trip each in flight over a 310 ms flick: 8 / 2–3 / 1.
* **Reads.** `sendList` sends only when the list changes (`downloader.js:614–627`). `Planner::decide` polls while
  `asks_ahead() < ASKS_AHEAD` and counts lists (`planner.rs:98, 117–121`). `steps` takes every message into hand while
  `!pipeline.room()` (`server.rs:574–584`). The channel holds `ASKS_AHEAD` (`server.rs:296`), and its sender is the
  reader task, which blocks on a full channel (`forward`, `tx.send(ask).await`).
* **The page's probe (measured, rerun).** `probe.diff` applied at `36a13101a6`. `twenty_lists_waiting` without the fix writes 35, 75 and 95, as
  the page says. With the fix it writes 95, 96, 97. With the fix, `cargo test --lib` passes 224 tests: the page's 222 and this review's two probes, 5 ignored.
* **§4's ways.** No way is below its best on the page side: every page-side cap holds the newest list back, and each delay recomputes.

## B1 · The fix does not reach the newest list through the server's own channel (blocker; measured)

The page shows the fault, and shows its fix, with a `poll` that yields all twenty lists from a `VecDeque`. The server does not
behave like that. Messages reach `decide` through `mpsc::channel(ASKS_AHEAD)` (`server.rs:296`). Its sender, the reader task,
blocks once eight are waiting, so the rest stay unread in the control stream. "Reads every waiting message" therefore reads at most the eight in the
channel, whatever `asks_ahead` counts. The page names the channel in its §3, first paragraph, but not in the fix.

**Probe** (`channel-probe.diff` here, on `server.rs`'s tests, applied on top of `probe.diff`): the real `drive` loop and a channel of
capacity `ASKS_AHEAD`. One ask (frame 100) has a 300 ms serve. Meanwhile a task sends twenty lists with `tx.send().await`, list k
naming frames 5k to 5k+4. The frames written after 100:

| planner | runtime | written after 100 (the last run of each, 2026-12-30, this container) |
| --- | --- | --- |
| as built | current_thread | 35–39, 75–79, 95–99 |
| as built | multi_thread, 5 runs | 35–39, 75–79, 95–99 (all 5) |
| **with the fix** | current_thread | **35–39**, 75–79, 95–99 |
| **with the fix** | multi_thread, 5 runs | **35–39**, then 75–79 (×2), 75–78 and 80, 75 and 90–94, or 90; then 95–99 |

The first write after 100 was 35 in every run here, with the fix or without it (three runs of the test pair with the fix, two without).

With the fix, the first write after the slow serve is still frame **35**, from list 7. That is the same stale write as without it. The
probe's other serves take no time, which leaves the reader the least chance to refill the channel, so the later stale frames are a ceiling rather than a
reader's count. The first write does not depend on that, because the reader cannot send more than eight before the serve ends.
Fixture: `LoopRecorder`-shaped pipeline, no QUIC, no disk; the 300 ms stands for a slow read.

**What the fix must do (for the fix row; simplest first, none chosen here).** The newest list has to reach the planner whatever is
waiting ahead of it. (a) The reader task keeps lists out of the bounded channel: it stores the newest list in a slot of one that
replaces itself, such as `tokio::sync::watch`, and wakes the loop. Its order against the asks it reads (a `Fill` or a `Frame` after a list) has to be kept, for example with a
sequence number. (b) The reader replaces a list still waiting in the channel, rather than blocking behind it. (c) A larger
channel, which moves the bound and does not remove it, so it is named only to rule it out. The planner's two lines may still be
needed with (a) or (b). The test is this probe, made to assert that the first write is 95 or later. It must fail on `36a13101a6` and on the page's fix alone.
Then §3, §4's last row ("4 lines in `planner.rs`", "fixes: yes (measured, probe)"), §5's spec text and build line, and the
owner's paragraph change to the rule that holds.

## Minors

* **m1.** §2: "at most one message per step of the reader". FLICK and TURN-CLOCK are one step each in the rows (`steps`
  length 1), yet send 20 and 27 lists. The unit meant is a change of the wanted frames, so say that.
* **m2.** §2: "the min–max range is one value in almost every cell" and "today 493–544" for SMALL r40. Today's own cell, T, is
  493 (493–545). The 544 is the B arm's. Quote T's range, or name B.
* **m3.** `twenty_lists_waiting` prints and asserts nothing. §5 asks the build for an asserting test, which is right; the fix row's
  test (B1) should assert in the same way.
