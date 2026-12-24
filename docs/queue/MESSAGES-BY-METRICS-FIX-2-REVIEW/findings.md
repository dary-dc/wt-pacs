# MESSAGES-BY-METRICS-FIX-2-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-24, of `docs/design/protocol-metrics.md` on
`claude/messages-by-metrics` at `60132efbf` (PR 826 into `claude/ideal-protocol`), against B1, B2, n1–n3 of
`docs/queue/MESSAGES-BY-METRICS-FIX-REVIEW/findings.md` and the fix row's plan. Nothing was measured. Labels: **read**
(code or a page), **source** (quoted from a published source), **derived** (arithmetic, or a run of the repository's
own script on its committed rows), **theory**.

## What was checked and holds

* **Only the page and its line doc changed** (`git diff --stat 51fd31782^ 60132efbf`: `docs/design/protocol-metrics.md`,
  `docs/lines/transport.md`). Merged in a scratch tree onto `claude/ideal-protocol` at `68db0d66a`: no conflict, every
  line doc within 12 288 B, `scripts/comment_budget.sh` passes.
* **The skip's cost, read.** `client/transport/downloader.js` at `60132efbf`: `watch()` returns early only without
  `cfg.survival` (on by default, `client/README.md`), else calls `lost(true)` once `now − max(lastByteAt, owedSince)`
  passes `quietMs` (`deadlines.stallMs` 3 000); `lost`, with `proved`, the network unmoved and `cfg.fallback` set, sends
  `{ kind: "carrier", overWebSocket: true }`; `client/viewer/head.js` sets `fallback` only for `client === "ts"`. The
  page's account of the case (at least 3 s, then the session on the WebSocket) is right, and the "re-dial does" rescue
  is retracted in place.
* **n1.** The quinn paragraph quoted in §3.1 is the one the previous review named.
* **The skip case itself is closed by the rule on a link that loses no acknowledgement (theory).** The browser acks
  the frame's last packet within its ack delay (RFC 9000's default `max_ack_delay`, 25 ms), so it reaches the server
  by `t0 + 25 ms + one way`; a want sent at `t1 ≥ t0` and re-sent at `t1 + RTT + 25 ms` reaches it at least a round trip
  later. Every path by which a frame is named while open goes through *held* (decoder lost, fail after land, cache let
  go) or *stopped reading* (timeout, stop: `stopped()` yields on STOP_SENDING one way later), both inside the rule.
  What stays is the case of acknowledgements lost for about 3 s, which the page states ("until it lands, fails or the
  stall comes") and §6 counts against I.
* **B2 closed: the recommendation now follows the score.** `python3 lab/want-message/summary.py
  lab/want-message/rows/best.jsonl` at `60132efbf`: slowest steps A 2 734 · 3 114, A+ 1 178 · 1 230, C+ 1 157 · 1 796
  (r150 RETURN · SCROLL), A 1 160 · 856, A+ 992 · 990 (r40); A+/A sum 1.145 on r150's SCROLL (derived, as quoted). The
  calibration's windows recomputed from `rows/calibration.jsonl`: r150 SCROLL 437 500 B 113 873 ms, 875 000 B 89 440,
  1 750 000 B 30 918, 2 575 000 B 29 922, A 27 076; 113 873 ÷ 27 076 = 4.21 (derived). The page now names A+ the best
  measured by the chosen score, declines it for a reason outside the score that the rows support (its window is a
  per-link calibration, the derived one 4.2 × A), and says plainly that A unheld keeps running as a default, worst on
  r150's slowest step. The claim for I is cut to the unheld x, with §3.2's unexplained slow step named. The owner
  decision lists A+ as an option with what it needs first.
* **n2, n3 taken** (metric 4's *x taken*, with its reason for not being used; the "ways to lose a frame" cell now
  conditional on the rule).

## Blocker

**B1. §6's page loop sends no want when a frame becomes owed again, so a still reader who loses a frame stalls into
the WebSocket without any skip (read; theory for I).** §6: "on fail, stop, timeout, decoder lost, cache let go: the frame
is no longer owed; the next want names it". The loop sends a want only "on gesture", "on land" (when owed frames lie
past what the last want names) and on re-dial; the new rule fires only "after a want ... a frame it names again". A
reader at rest whose fill has ended and whose decoder is replaced (`downloader.js` `again`: "dispatched again from
their copy or the cache, else asked of the wire again", read) has frames wanted again and nothing in flight: no
gesture, no land, so no want, so neither the server nor the rule ever sees the frame; `watch()` counts from
`owedSince` and after 3 s `lost(true)` moves the `ts` client to the WebSocket. This is the cost the fix row was asked
to remove, by a path the new rule does not reach. Today's downloader asks the wire at once in `again` (read), so it is
I's loop, not the product, that has the hole. *Needs:* the simplest form, one line of the page's loop: those events
send the want (at most one an animation frame, as on a gesture) when the frame is still wanted; then the after-a-want
rule covers the skip that follows. §6's refutation already counts the stall.

## Minors (for the gathering row)

* n1. The rule's trigger fires for frames merely queued. "A frame it names again that has not begun to land a round
  trip + 25 ms later" is true of every re-named frame behind others in the order, not only of one skipped: after a
  decoder holding 8 frames of 2.15 MB is lost at r150 and 20 Mbit/s, the last waits about 6.9 s behind the others, so
  the rule re-sends the want about once a round trip, some 40 times (derived, not measured), each one a new chance of
  the duplicate (b) leaves (§3.1, second bullet). The page's "a message up a retry" understates it. A trigger that
  sees only a skip: a named frame that has not begun to land while a frame after it in the order has, or while nothing
  has landed for a round trip + 25 ms (theory). Not in the trial's cells as defined (RETURN's turn found its frames
  held, want-on-the-wire.md §Measured), so not a blocker.
* n2. "A unheld the only arm with steps over 3 s" (top, recommendation): C, the list unheld at quinn's window, has 3 and
  5 (`summary.py`); say "of A, A+ and C+".
* n3. The calibration behind "the window derived from the link took 4.2 × A's scroll" is one visit a window
  (`calibration.jsonl`), and A's own row there is 27 076 ms, not the 26.9 s the 4.2 × is quoted against in §3.2 and the
  advocate's section (the ratio holds either way: 4.21 and 4.23). Name n = 1 where the recommendation leans on it.
* n4. §6's "metrics it should meet (predictions, *theory*)" still gives I "a cell's slowest step no more than A held's
  (A+) by 10 %", which the top now says theory does not give. Call it the bar the trial sets, not a prediction.

## Verdict

Not merged (the row's rule). B2 of the previous review is closed and its numbers recompute; B1's skip case is closed
by the rule wherever acknowledgements are not lost for about 3 s, as the page says. One blocker remains: §6's page loop
sends nothing when a frame becomes owed again by a decoder lost, a failure, a stop or the cache, so a still reader can
reach the same 3 s stall and the move to the WebSocket without a skip. A one-line fix in the loop. Fix rows appended:
MESSAGES-BY-METRICS-FIX-3 and its review.
