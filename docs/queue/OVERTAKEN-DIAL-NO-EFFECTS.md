state: done
started: 2026-12-27 02:08 UTC
heartbeat: 2026-12-27 02:13 UTC
by: 6uDkDsGm
outputs: claude/overtaken-dial-no-effects 5002d55a3, draft PR 1048 into claude/release-gather-13

## Resume

2026-12-27 02:13 UTC: 5002d55a3 pushed: form (b) (form (a) ruled out by a change during the transport file's read); 3 tests, mutants killed; PR 1048. Next: result and done.
2026-12-27 02:10 UTC: 457775d39 pushed (fix form (a), two tests, both mutants killed). Next: line doc, gate --quick --brief, draft PR into claude/release-gather-13.
2026-12-27 02:10 UTC: 457775d39 pushed (fix form (a), two tests, both mutants killed). Next: line doc, gate --quick --brief, draft PR into claude/release-gather-13.
2026-12-27 02:08 UTC: claimed. Next: the brief.

## Result

Done. `claude/overtaken-dial-no-effects` `5002d55a3`, draft PR 1048 into `claude/release-gather-13` (a fast-forward of it).
Fix (form (b), 4 lines of `client/transport/downloader.js`): `openSession` reads `epoch` and passes it to `dialEither`; an overtaken dial dials no WebSocket fallback, flips no carrier, doubles no `dialMs`.
Form (a) (`457775d39`) ruled out, measured: the viewer sets `transportFile`, so a re-dial awaits that read before dialling; a change during it left the fallback on (`quic,quic,quic,tcp`, carrier WebSocket).
Tests (measured, stand-in transports, Node 22 in a cloud container; behaviour and order, no time is a reader's):
* overtaken dial failing unreached: on `e1729cad9` `quic,quic,quic,tcp`, carrier WebSocket, next change `tcp` first; now `quic,quic,quic`, WebTransport, `quic`.
* overtaken dial timing out: next deadline 10000 ms on `e1729cad9`, 5000 ms now.
* overtaken during its transport file read: fails under form (a), passes now.
Mutants: `dialEither`'s epoch test dropped (4 checks fail); `openSession`'s dropped (1 fails). Downloader, consumer, cache suites green; comment budget ok; line doc 12 286 bytes on the merged tree.
Not run: `scripts/gate.sh --quick --brief` stops at its prerequisites (no WASM build here; building it would install tools), log beside this file. CI did not run (the PR is not into `claude/release-v0`).
For the owner: when the phone's network changes twice in a row, the page drops its first reconnection attempt and keeps the second. The dropped attempt could still fail later, and when it did, it switched the page to the slower backup connection and reported that switch, while the page was really on the fast one. It also made the next connection wait twice as long. Now a dropped attempt changes nothing. No owner decision.
