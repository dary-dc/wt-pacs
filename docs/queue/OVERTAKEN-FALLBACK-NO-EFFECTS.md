state: done
started: 2026-12-27 02:34 UTC
heartbeat: 2026-12-27 02:38 UTC
by: YiEYAiWK
outputs: claude/overtaken-fallback-no-effects, e7741e8b71, PR 1051

## Resume

2026-12-27 02:37 UTC: e7741e8b71 pushed (form (a), test, mutant killed, line doc 12 288); next: gate --quick --brief, scratch merge onto claude/release-gather-13, draft PR, done
2026-12-27 02:34 UTC: claimed. Next: the brief.

## Result

Done: `claude/overtaken-fallback-no-effects` `e7741e8b71`, draft PR 1051 into `claude/release-gather-13`, stacked on PR 1048 (`5002d55a3`).
Change: form (a) as tried in the review, a single line in `dialEither`: `if (ep !== epoch) return next;` after the fallback's connect, before the flip and `remember`; `dialOnce` closes the session it gets back. Form (b) was not needed: nothing ruled (a) out.
Measured (Node 22 in a cloud container, the suite's stand-in transports, a fake `navigator.connection`; behaviour and order only, no times): the new test `anOvertakenFallbackDialLeavesTheCarrier` fails 2 checks on `5002d55a3` (last carrier `overWebSocket: true`; dials `quic,quic,tcp,quic,tcp`) and passes with the fix. Its mutant (the new line dropped) fails the same 2 checks. Every `client/**/*.test.mjs` is green, including the tests of a first dial's fallback, `remember` and the probe.
Not run: `scripts/gate.sh --quick --brief` stops at its prerequisites because there is no WASM build in the container (`gate.log`). CI does not run on a PR that is not into `claude/release-v0`. Comment budget ok.
Line doc: `docs/lines/client.md` trimmed to 12 288 bytes, and 12 288 on a scratch merge onto `claude/release-gather-13`, which merges clean.
For the owner, in plain words: if the network changed while the page was falling back to the WebSocket, the old WebSocket dial could still finish later. It then marked the page as being on the WebSocket while the page was really on WebTransport, so the next network change tried the WebSocket first. Now a dial that a newer one has overtaken changes nothing, whichever of the two transports it was on. No decision is owed.
