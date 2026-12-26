# DIAL-ONE-SESSION-REVIEW: findings (2026-12-26)

Reviewed: `claude/dial-one-session` `48fbc4c1e` (draft PR 1034 into `claude/release-gather-13`), three commits on
`ec0c3786c`, blind (this session wrote none of it), against the brief and F1 of `DEFECT-HUNT-PAGE-2-REVIEW/findings.md`.

Fixtures and limits: Node unit suites with the stand-in transport (`changeWorld`'s fake `connect`, which honours no
`dialMs`), no browser, network or phone; behaviour and order only, no time quoted as a reader's. The gate stops at its
prerequisites here (no WASM `pkg/`, built by nothing in this container); CI did not run (the PR is not into
`claude/release-v0`). Log: `gate.log` beside this file.

## Rerun (measured, this container)

* `downloader.test.mjs` on the branch: exit 0, the three tests (`aChangeDuringACommandsDialLeavesOneSession`,
  `aCommandsSessionDuringTheFirstDialsWaitIsTheOne`, `aChangeDuringAHangingDialDialsTheNewNetwork`) run without
  `DEFECTS`. `consumer.test.mjs`, `cache.test.mjs` exit 0. `scripts/comment_budget.sh` ok.
* The same tests on `ec0c3786c`'s `downloader.js`: 4 checks fail (`sessions 2,3 are open`; `3 dials, sessions 2,3 left
  open`; `the ask was served while the old network's dial still hung`; `the hanging dial's session closed ... 2,3`).
* Merged in a scratch tree onto `claude/release-gather-13` `f85ee6319`: clean, the downloader suite exit 0, line doc
  `docs/lines/client.md` 12 286 bytes (cap 12 288). The merge also brings `ec0c3786c`'s hunt commits (reviewed ready).

## Mutants redone (each applied alone, the suite run, reverted)

| Mutant | Fails |
|---|---|
| T2 guard atop `connect()` dropped | `the command's session is the one: 3 dials, sessions 2,3 left open` |
| epoch check before `adopt` dropped | T1's and the hanging test's `sessions 2,3 are open` |
| the overtaken dial adopted, its `close()` dropped | the same two |
| waiters' join dropped (`await mine`) | `the ask was served while the old network's dial still hung` |
| `retire` ends no epoch (`endEpoch` dropped) | the same |
| an overtaken waiter returns without re-joining | a `TypeError` (`live()` returns no session) |
| (a) on (b): `resume` keeps `dialling` | the same `TypeError` |

Every mutant fails; none survives.

## (a) against (b), read against F1

F1 asked for the test that decides it: a dial hanging on the old network when the change comes. The branch's
`aChangeDuringAHangingDialDialsTheNewNetwork` is that test for a **command's** dial: under (b) the new network is dialled
at the change and the ask served while the old dial hangs; under (a) (the worker's run, and my mutant) it is not. (b) is
the right choice for the case tested, and it adds no flag: the existing `epoch` is the generation, one promise ends it.
The simpler form was looked for: a waiter must leave a dial that may never land, so some signal of the epoch's end is
needed; `epochOver` is that signal and nothing smaller does it.

## Findings

**F1, should, a new fix row (measured on the stand-in, pre-existing).** The same hazard on the other dial: a change while
a **resume's own** dial hangs on the old network dials nothing new. During a resume `session` is null, so
`networkChanged`'s `lost()` returns at once, and `networkArrived()` ends only sleeps. Probe (scratch, not committed): a
silent session, `stallMs` 50, `redialMs` 50; the stall's resume dials (dial 2, hanging); a change to cellular; 300 ms
later still 2 dials, the ask unserved: on the branch and on `ec0c3786c` alike. With a deadline the reader waits up to
`dialMs` (5 s, doubled per timeout; derived). This is the commoner case at a switch (a silence, then the new network). Not
made worse here, so not a blocker for PR 1034. A form tried in scratch: `retire`'s epoch end split out as `overtake()`
(epoch, `dialling = null`, `endEpoch`), called from `networkChanged` when `moved && resuming && !session`: the probe dials
the new network at once and serves the ask, but `change during the re-dial: each switch's silence re-dials WebTransport, a
later silence the WebSocket` fails (`quic,quic,quic,quic,tcp`), so the fix row must reconcile it. Appended:
CHANGE-DURING-RESUME-DIAL and its review.

**m1, minor (derived, not measured).** An overtaken dial still runs `openSession`'s side effects when it settles: a
timeout doubles `dialMs` after the newer session's `adopt` reset it, so the next dial's deadline is 10 s, not 5 s; an
overtaken dial that falls back flips the global `overWebSocket` and reports `carrier`. Bounded (a deadline, never a
delay; a fallback on a network just left is unlikely). For the fix row above to read; no row of its own.

**m2, minor.** `docs/ARCHITECTURE.md`'s new sentence, "A resume does not wait for a dial under way ... it dials at once",
is true of a resume that starts; a change during a resume's own dial starts none (F1). The fix row corrects it in place.

Nothing outside the brief changed: `connect`, `retire`, a new `dialOnce`, the tests, one ARCHITECTURE paragraph, the line
doc. `downloader.js:637` (the WebSocket move on silence) read: `lost(proved)` moves only on silence or a frame timeout,
which a slow command dial is neither; agreed with the worker's answer.

## Verdict

ready to merge: `claude/dial-one-session`, `48fbc4c1e` (into `claude/release-gather-13`; not merged here).
Appended: CHANGE-DURING-RESUME-DIAL and CHANGE-DURING-RESUME-DIAL-REVIEW (F1, with m1, m2).

## For the owner, in plain words

The fix is right and its tests are real: break any part of it and a test fails. At a network switch the page now
connects on the new network straight away when the old attempt was a command's, and shuts the old one when it finishes.
One related case it does not cover, and never did: when the page was already reconnecting after a silence and the
network switches, it still waits for the old attempt (up to about five seconds) before trying the new network. I queued
a small fix for that. Nothing is asked of you.
