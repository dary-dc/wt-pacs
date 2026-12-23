# START-LOSS-REDIAL-REVIEW: findings

Blind review (this session wrote none of the work) of PR 736, `claude/start-loss-redial` `3fbc435f5` into
`claude/release-v0`, base `d38be878b` (release-v0's tip at review, so the merged tree is the branch's). 2026-12-23.

## Claims rerun (measured here: headless Chromium, the fake transport and fake WebSocket in the downloader's worker; a desktop container, no phone, no emulator, no `app` carrier)

| check | base `d38be878b` (branch's tests, base `downloader.js`) | branch `3fbc435f5` |
|---|---|---|
| `aFirstDialLostOutrightIsDialledAgain`, over ts | FAIL "dial refused" | pass, started after 2 dials |
| same, over ws | FAIL "the WebSocket dial failed (code 1006)" | pass |
| `aFirstDialLostAtEveryTryFailsByName`, waits | FAIL 25 ms < 120 ms | pass |
| dispatch rig, ts, whole | — | 740/740 |
| downloader rig, ts, whole | — | 52/52 |

Mutants of `firstDial` redone, each killed: `n > tries` (one try more: "started"); `n >= tries - 1` (one fewer: 87 ms < 120 ms);
the wait between tries removed (21 ms < 120 ms).
Gate steps run (`gate.log`): comment budget, line-doc size, TS client node tests, type-check (TS client, contract) pass;
`check_links` 3 misses, all in `docs/av1/queue.md` and `docs/cloud-queue.md`, which the branch does not touch. Not run:
the whole gate (it stops at its prerequisite `client/transport/wasm/pkg/`, not built in this container) and the -wasm
rigs. CI: no check run on `3fbc435f5` (none is triggered for this branch); the merge's push is CI's check.

## The cause, checked against the brief
The brief's options assumed a session lost after its open. The work shows (derived, from the code and the trial's rows) the loss came
before the open: the trial's message, quoted at `claude/app-trial-no-socket:docs/native/evidence/viewer-without-socket.md`
l.167–169, is `connect`'s rejection, and between `adopt` and `started` (`downloader.js` `command`, `dial`) no await can
lose the session. The fix in `firstDial` is the simplest form: one condition dropped. Nothing outside the brief changed
in code; the docs are corrected in place with dates.

## No blocker

## Minors
* **m1 (derived, read not run).** A consumer close during the first dial now re-dials: `openSession` throws "closed by the
  consumer" after closing the opened session, and `firstDial` retries it after `redialMs`. In the product the page ends the
  downloader `CLOSE_DEADLINE_MS` (1 s) after its close (`client/view/view.js` l.193), which ties with the 1 s wait: at most one
  extra handshake, in a race. Nothing to be done in a row of its own; the one-line guard
  `if (!cfg.survival || closed || n >= deadlines.tries) throw e;` goes in with the next change to `firstDial`.
* **m2.** `aFirstDialLostAtEveryTryFailsByName` checks the number of tries by elapsed time only (a lower bound); `fake.dials()`
  equal to `QUICK.tries` would check it exactly and without a clock.
* **n1.** `docs/lines/client.md` also shortens an unrelated bullet (the telemetry check's), dropping "lost with the
  element's shelving": a wording change outside the brief.

## Verdict
ready to merge: claude/start-loss-redial, 3fbc435f5

## For the owner
The fix is right and the smallest one: when the viewer's very first connection fails, it now tries again (up to five
times, a second apart) instead of showing an error. Its tests fail on the old code and pass on the new. The price,
unchanged from the fix's own report: a server that is really unreachable is reported after about 4 s, not at once; that
is your call.
