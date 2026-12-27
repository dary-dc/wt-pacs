# OVERTAKEN-DIAL-NO-EFFECTS-REVIEW, 2026-12-27

Blind review of `claude/overtaken-dial-no-effects` `e1729cad9..5002d55a3` (PR 1048, into `claude/release-gather-13`, a
fast-forward of it). The diff touches `client/transport/downloader.js` (4 lines), its test, `docs/lines/client.md`: nothing outside the brief.

Fixtures (measured, behaviour and order only, no time is a reader's): Node 22.24.0 in a cloud container, the suite's stand-in
transports (`carriersWorld`, `changeWorld`), a fake `navigator.connection`.

## Claims rerun

* Tip `5002d55a3`: downloader, consumer and cache suites green; every other `client/**/*.test.mjs` passes (xxh3 skips: no WASM build).
* The three new tests against `e1729cad9`'s `downloader.js`: 5 checks fail, as the row reports (`quic,quic,quic,tcp`; carrier
  `overWebSocket: true`; next change `tcp` first; deadline `5000,5000,5000,10000`; the read case `quic,quic,quic,tcp`).
* Mutants redone on the tip: `dialEither`'s `ep !== epoch` dropped: 4 checks fail; `openSession`'s `ep === epoch` dropped: 1
  fails; `const ep = epoch` moved below the transport file's read (form (a)): 1 fails. All killed.
* A first dial's fallback and `remember`: unchanged. `overtake` runs only from `resume` and from a change while `resuming`,
  and `resume` needs an open session, so a first dial is never overtaken and `ep !== epoch` is false on it; the fallback,
  remember, probe and remembered-host tests pass.
* Form (b) is the simpler of the two the brief names and one parameter, inside its rule; form (a)'s rule-out is shown by the read test.
* Comment budget ok; `docs/lines/client.md` 12 286 bytes (limit 12 288). The MaxListeners warning in the suite is on `e1729cad9` too.
* Not run: `scripts/gate.sh --quick --brief` stops at its prerequisites (no WASM build; building would install tools):
  `gate.log`. CI did not run (the PR is not into `claude/release-v0`).

## F1 (not a blocker; was already there before this change): an overtaken WebSocket fallback dial still flips the carrier

Reproduced (`f1-scratch-test.diff`, measured): a resume's WebTransport dial fails unreached at once, so `dialEither` dials
the WebSocket; a change overtakes it while that dial hangs, and the new WebTransport dial serves; then the old WebSocket
dial lands. It is past the new `ep !== epoch` test (that test ran before it), so `overWebSocket` flips to `true`, the
consumer is last told `carrier: overWebSocket: true` while the page is on WebTransport, and the next change dials the
WebSocket first: dials `quic,quic,tcp,quic`, then `tcp`. This is F1 of CHANGE-DURING-RESUME-DIAL-REVIEW on a narrower
window (a change during the fallback dial rather than during the WebTransport dial). PR 1048's Result says "Now a
dropped attempt changes nothing"; that holds only for the attempt's WebTransport dial.

Form tried (`f1-form-tried.diff`, 1 line): `if (ep !== epoch) return next;` after the fallback's connect, before the
flip; `dialOnce` closes the session it returns. With it the scratch test gives carrier `false` last and the next
change dials `quic`; the downloader, consumer and cache suites stay green. Fix row OVERTAKEN-FALLBACK-NO-EFFECTS and its
review appended.

## Verdict

No blocker. Ready to merge: `claude/overtaken-dial-no-effects`, `5002d55a3`. F1 is a fix row of its own on top of it.
Not merged here (the row says not merged).
