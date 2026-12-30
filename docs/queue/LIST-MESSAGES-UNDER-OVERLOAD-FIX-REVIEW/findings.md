# Review of LIST-MESSAGES-UNDER-OVERLOAD-FIX

2026-12-30, LIST-MESSAGES-UNDER-OVERLOAD-FIX-REVIEW, blind (this session wrote none of the work). Read: `LIST-MESSAGES-UNDER-OVERLOAD/page.md`,
`way.diff` and `assert-probe.diff` at `d851c499c7`, the page's change from `e5194dfa1c`, the findings it answers
(`LIST-MESSAGES-UNDER-OVERLOAD-REVIEW/findings.md`), `claude/ordered-list` at `36a13101a6`. Labels: **read**, **measured** (run here), **derived**.

**Verdict: holds.** B1 and m1–m3 are closed by the findings' words. No blocker. Two wording minors (n1, n2), no fix row for them.

## B1 · the newest list reaches the planner through the session's channel (closed; measured)

Three scratch trees at `36a13101a6`, each built into its own target directory: `assert-probe.diff` alone; `probe.diff` then
`assert-probe.diff`; `way.diff` (which carries the same asserting test, checked line by line, with `asks::channel()` in place of the `mpsc` channel).
`cargo test --lib the_newest_list -- --nocapture`, this container, 2026-12-30:

| tree | current_thread | multi_thread, 4 workers, 5 runs a test | result |
| --- | --- | --- | --- |
| `36a13101a6` + probe | 100, **35**–39, 75–79, 95–99 | 100, **35**–39, 75, 95–99 | fails |
| `probe.diff` alone + probe | 100, **35**–39, 75–79, 95–99 | 100, **35**–39, 75–79, 95–99 | fails |
| `way.diff` | 100, **95**–99 (3 of 3) | 100, **95**–99 (15 of 15) | passes |

`cargo test --lib` on `way.diff`: 225 passed, 5 ignored, the page's count.

**Order (read, then measured).** `AskSender` is not `Clone`, so the reader task is the one sender and the type enforces the
single-sender assumption `asks.rs` relies on. A list goes beside the channel only when the channel is full; any other ask takes a
permit first and puts the list beside ahead of itself; `try_recv` takes the list beside only when the channel is empty. So a
`Fill` or a `Frame` read after a list still comes after it, and nothing new goes on the wire. **Mutants**, each run against the
two probes and `an_ask_after_lists_comes_after_the_newest`: the planner's two changes removed (2 of 3 fail); the oldest list
kept beside (3 fail); an ask sent past the list beside (1 fails); the list beside taken before the channel (3 fail); and one of
this review's, `try_recv` ignoring the list beside (2 fail). Every mutant is killed. `scripts/comment_budget.sh` is ok on the tree.

The fix row's rulings out hold: (b) needs a remove or a replace that tokio's bounded `mpsc` does not offer (read: its public
API sends, reserves, receives and closes); (c) only moves the bound (derived).

## m1–m3 (closed)

* **m1.** §2 now says "one message per change of the wanted frames", and names FLICK and TURN-CLOCK as one step each sending 20
  and 27. `messages.txt`: FLICK and TURN-CLOCK have `steps` 1.
* **m2.** The SMALL row quotes T: 493 (493–545), 542 (539–545), 294 (293–294), the medians 493.0, 541.5 and 293.5 of
  `messages.txt` rounded; B is named as not quoted. "One value in almost every cell" holds: 66 of 74 cells.
* **m3.** The probe asserts: the first write after the slow serve is 95 or later and no later write is below 95.

## Nothing else changed

The page's change touches the dated note, the Answer, §2 (m1, m2), §3's fix paragraphs, §4's last row, §5's spec text, build
line and scope, and the owner's paragraph. The Answer and the scope stated the planner-only fix, so each had to move with B1.
No count, byte figure or derived number elsewhere on the page changed.

## Minors (wording; no fix row)

* **n1.** The dated note lists "§3, §4's last row, §5 and the owner's paragraph" and says "the page side is unchanged"; the
  Answer and §2's wording (m1, m2) changed as well. The fix row's own Result lists them; the note should.
* **n2.** "`asks.rs` of about 60 lines": it has 71 lines of code before its tests, not counting blanks and comments (66 without
  the test-only `try_send`).

## For the method

Building the three trees into one shared `CARGO_TARGET_DIR` reused the first tree's test binary for the other two: the `way.diff`
tree then "failed" with the base's output. Each tree here has its own target directory; a reviewer who shares one gets a false fail.

Fixtures and limits: the page's own (a `LoopRecorder`-shaped pipeline through the real `drive`, `forward` and the session's
channel, no QUIC, no disk, the 300 ms standing for a slow read; the WebSocket reader shares `forward` and was not run). No time
here is a reader's.
