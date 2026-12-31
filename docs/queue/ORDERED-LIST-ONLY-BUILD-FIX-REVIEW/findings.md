# ORDERED-LIST-ONLY-BUILD-FIX-REVIEW: findings

2026-12-31, blind (this session wrote none of the work), §Reviews of `queue-measure-2026-12-22.md`, against
ORDERED-LIST-ONLY-BUILD-FIX's brief and plan and `docs/queue/ORDERED-LIST-ONLY-BUILD-REVIEW/findings.md`.
Reviewed: `claude/ordered-list-only` at `50ede1eddb` (PR 1110, draft), diffed against the build `443468ed25`.
Labels: **checked** (run here), **read** (code or CI log at that commit), **theory**.

**Verdict: blocked for the owner.** The fix closes B1, B2 and m1–m3 as their findings asked. The branch is still
not ready for a trial: its product gate is red on CI. Two faults that the fix found and did not cause keep it red, and
each needs the owner's call (below).

## What the brief asked, one by one

* **B1 (checked).** `parse_opening_ask` only parses. `arrive` checks the opening list against view + exact, as it checks
  every list. `cargo test -p series-server` gives 206 passed and 4 ignored. The two new tests pass:
  `an_opening_ask_of_an_exact_entry_is_served` (WebTransport) and `…_of_an_exact_entry_rides_the_websocket_upgrade`.
  The mutant puts back a view-only check in `parse_opening_ask` (`list_frames(.., 4)`, the fixture's view), and
  both tests fail with it. An out-of-range opening ask is now refused with `frame_error`, where it used to be ignored.
  That follows from `arrive`, a test covers it and `WIRE.md` was corrected in place (read).
* **B2 (read).** The WASM `want(order, forget, on_frame, on_error)` matches `frame-session.ts` `want` step by step. It
  refuses once closed, arms the list as `pending`, sends `want`, and a failed write is left for the closure to name.
  `deliver`, `fail_frame` and `fail_all` match `deliver`, `failFrame` and `failAll`. Every frame that lands or fails is
  named to the newest list, whatever list it came under. That is §5 A's "failed on its way", which the page turns into
  `let_go` (`hadHere`). The opening list rides the dial as `ask=list:a-b` and is armed without being sent, as TS does.
  `request_frame`, `fill_frames`, `end_stream`, `fill:` and the per-ask timeout are gone. Two differences are harmless:
  `fail_all` names what is owed in ascending order, and the WASM `on_error` is optional where TS has a no-op default.
  No WASM build here (no wasm32 target in this container, nothing installed), so it was run on CI only.
* **CI on the fix's commit (read).** Run 53037755051 is on `50ede1eddb`. Attempts 1 and 2 both end the same way:
  `deploy` success (every step, the viewer's check through the deployment included), `parts` success,
  `gate (product)` failure, `gate (native)` and `gate (lab)` failure (not ported, as listed), and `gate-passed`
  failure. In `gate (product)`, attempt 2 logs `contract over wasm: 40/40` and `dispatch over wasm: 74/74`
  (ts 40/40 and 279/279), and every `check.mjs` arm over ts and wasm, cine and on demand. It then fails `stripOnAPhone`
  ("Timeout 30000ms exceeded", `check.mjs:179`, *wider*). Attempt 1 failed earlier, at
  "FAIL: series (htj2k): no result in 120 s" (on demand).
* **m1 (checked).** Two mutants, both killed by `aFrameOfTheOpeningListFailedIsForgotten`. In the first, the opening's
  handler does not mark the frame had (the build's surviving mutant, put back). In the second, `failedOnItsWay` marks
  nothing.
* **m2 (checked).** Two mutants. In `downloader.js`, the frame is marked had only while wanted: killed by
  `aFrameFailedUnderAnOlderListIsForgotten`. In `frame-session.ts`, `failFrame` is back to "only if pending": killed by
  `aFrameCutUnderAnOlderListIsNamed`. `ts/build.sh` rebuilds `session.js` to its pin.
* **Nothing outside the brief (read).** 16 paths changed: the server's opening ask, the WASM session, the page's
  handler, the two contract pages ported to `want`, `run_browser.sh` running the WASM rigs again, `WIRE.md`,
  `CLIENTS.md` and the line doc.

## Blockers (for the owner: both predate the fix)

* **O1. On demand, a quick step loses a frame the viewer still waits for (read: CI attempt 1, and the fix's
  `on-demand-step.md`, 2 to 3 runs in 10 here, 3 of 14 on the build).** The page sends `want [1]` and then `want [2]`
  in the same millisecond. The newer list replaces the older one before 1 is written, so 1 never comes, and
  `controller.show(1)` waits for ever. This breaks a decided property, "a frame of a replaced want is kept"
  (`docs/client/evidence/frame-store-owner.md`, the check's "both kept"), which the spec's rule 1 ("the newest list
  replaces the last") does not keep on its own. Options, simplest first (theory):
  (a) the page keeps a frame the controller still waits for in every list until it lands or is let go. The list is
  then the page's real want, nothing changes on the wire, and it is one rule in `sendList`'s input.
  (b) the controller lets go of a `show` that a newer step replaced.
  (c) the property is retired for lists only.
  Recommended: (a). It keeps the spec, and the trial would otherwise count frames that never come as waits.
* **O2. The gate's strip check over *wider* cannot pass on this branch (read: CI attempt 2).** The branch refuses
  *wider* by its brief. The owner decided on 12-31 that *wider* and *whole series* go (WIDER-AND-WHOLE-REMOVAL, done,
  PR 1102), and that PR takes the arm out. Options: bring `claude/wider-and-whole-removal` into this branch by a
  merge, or drop the arm here as part of that same decision. Either one is the owner's or the coordinator's call. A
  worker does not take a check out of the gate.

## Minors

* **m1′.** The fix's Result says "m1–m3: new tests, each mutant killed". m3 (`forget` taken after the unchanged-list
  return) has no test, and its mutant survives (checked). That is expected, because the build's review found it
  unreachable today. Only the wording overstates it.
* **m2′ (ledger).** ORDERED-LIST-ONLY-BUILD-REVIEW appended this fix but did not add this review to
  ORDERED-LIST-ONLY-TRIAL's needs, as the queue file's head asks. This row adds it, so the trial does not start on
  a red build.

## Fixtures and limits

Server tests over quinn on loopback. The page in Node against stand-in sessions. CI's logs were read, not rerun. Here,
`gate.sh --quick --no-browser` stops at its prerequisite, because the WASM `pkg/` cannot be built in this container
(`gate.log` here). No browser step was run here and nothing was timed. O1's rate is the fix row's count on the gate's
3-frame series, not a reader's.
