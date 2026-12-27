# CHANGE-DURING-RESUME-DIAL-REVIEW: findings

Reviewed 2026-12-27: `claude/change-during-resume-dial` `e1729cad9` (PR 1043, draft, into `claude/release-gather-13`, a
fast-forward of it) against its parent `48fbc4c1e`. Blind: this session wrote none of the work.

Fixtures and limits: Node 22.24, the downloader's own suite with its stand-in transports (`changeWorld`,
`carriersWorld`) in a cloud container. Behaviour and order only; no time here is a reader's or a phone's.

## Rerun (measured, stand-in transport)

* Downloader, consumer and cache suites green at `e1729cad9`; comment budget ok.
* The new test on `48fbc4c1e`'s `downloader.js`: its 3 checks fail (2 dials, the ask not served, session 2 open).
* Mutant, the `overtake()` call in `networkChanged` dropped: the same 3 checks fail.
* Mutant, `dialling = null` dropped from `overtake()`: the suite crashes (`TypeError: Cannot read properties of null
  (reading 'requestFrame')` in `reaskOwed` from `resume`, at `switch-change-re-dial`, before the new test runs). Killed
  by the suite, not by the new test alone.
* Nothing outside the brief changed: `downloader.js`, its test, `ARCHITECTURE.md` §Re-dial's sentence (m2), the
  client line doc (its date, one entry, two entries trimmed). Line docs within 12 288 bytes on the tip.
* `scripts/gate.sh --quick --brief` stops at its prerequisites here (no `client/transport/wasm/pkg/`; building it
  would install tools): `gate.log` beside this file. CI did not run (no check runs on `e1729cad9`: the PR is not into
  `claude/release-v0`).

## `change during the re-dial` against form (b)

Read, not measured beyond the suite. Form (b) clears `networkMoved` when a change overtakes a resume's dial. That
agrees with `docs/ARCHITECTURE.md` §WebSocket ("a session proved silent with no network switch since it opened"): the
session the overtaking dial opens was dialled after the switch, so its silence is not the switch's. It also matches a
change while the session is open, which dials through `resume` and clears it there. Form (a) would keep the flag and
give one more WebTransport re-dial (`quic,quic,quic,quic,tcp`), which the test rightly rejects. The test's string
(`quic,quic,quic,tcp`) is the same as before for a different reason (dial 2 overtaken, not dial 2's session silent);
its doc comment still reads right. One older rule sits apart and is unchanged: a switch during a *failed* re-dial
attempt still counts for the next attempt's session. Not a defect of this change.

## F1 (not a blocker): an overtaken dial still acts (the earlier m1, now on a new path)

Reproduced (`m1-scratch-test.diff`): on wifi, a change to cellular while the session is open starts a resume whose
WebTransport dial hangs; a change back to wifi overtakes it and the new dial serves. When the overtaken dial then fails
unreached, `dialEither` dials the WebSocket, it succeeds, `overWebSocket` flips to `true` and the consumer is told
`carrier: overWebSocket: true` while the page is on WebTransport; the next change dials the WebSocket first
(`quic,quic,quic,tcp,tcp`). On `48fbc4c1e` the page ended on the WebSocket too, but truthfully (it waited for that dial
and adopted its WebSocket session). So the change makes the reader's wait shorter and adds a false carrier and one
wasted WebSocket dial. A timed-out overtaken dial also doubles `dialMs` for the next one.

Form tried (`m1-form-tried.diff`, 4 lines): `openSession` and `dialEither` read `epoch` at their start; an overtaken
dial skips the fallback dial and the `dialMs` doubling. With it the scratch test gives `quic,quic,quic` then
`quic,quic,quic,quic`, carrier `false`, and the suite stays green. Fix row OVERTAKEN-DIAL-NO-EFFECTS and its review
appended to the queue file.

## Verdict

No blocker. Ready to merge: `claude/change-during-resume-dial`, `e1729cad9`. F1 is a fix row of its own on top of it.
