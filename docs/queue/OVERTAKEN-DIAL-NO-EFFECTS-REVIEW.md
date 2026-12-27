state: done
started: 2026-12-27 02:26 UTC
heartbeat: 2026-12-27 02:32 UTC
by: RkDMHxoX
outputs: docs/queue/OVERTAKEN-DIAL-NO-EFFECTS-REVIEW/findings.md; ready to merge claude/overtaken-dial-no-effects 5002d55a3 (PR 1048); fix row OVERTAKEN-FALLBACK-NO-EFFECTS

## Plan
Review e1729cad9..5002d55a3 on `claude/overtaken-dial-no-effects` (PR 1048), blind. Checked by: the downloader suite and the three new tests rerun on the tip; each new test run on `e1729cad9` (fails expected); the mutants redone (`dialEither`'s epoch test dropped; `openSession`'s dropped); a first dial's fallback and `remember` read and their tests rerun; the diff outside `downloader.js`/its test/line doc checked empty; the simpler form looked for; an overtaken dial's remaining paths read (the fallback dial overtaken mid-way). `scripts/gate.sh --quick --brief` on the tip, and what it could not run named. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 02:30 UTC: 2026-12-27 02:40 UTC: suites green on 5002d55a3; 5 new checks fail on e1729cad9; mutants killed (4, 1, 1); F1 found: an overtaken WebSocket fallback dial that lands still flips overWebSocket (scratch test, 1-line form). Next: gate --quick --brief, findings, fix rows, done.
2026-12-27 02:26 UTC: claimed. Next: the brief.

## Result

Done. No blocker. Ready to merge: `claude/overtaken-dial-no-effects`, `5002d55a3` (PR 1048, a fast-forward of `claude/release-gather-13`); not merged here.
Rerun (measured, Node 22.24.0 in a cloud container, the suite's stand-in transports; behaviour and order only): downloader, consumer, cache and the other client suites green on the tip; the three new tests fail 5 checks on `e1729cad9`'s code, as reported.
Mutants redone, all killed: `dialEither`'s epoch test dropped (4 fail), `openSession`'s dropped (1), the epoch read below the transport file's read, form (a) (1).
A first dial's fallback and `remember` unchanged: a first dial is never overtaken (`resume` needs an open session), and their tests pass. Nothing outside the brief changed; form (b) is one parameter, the simpler kept.
F1 (not a blocker, already there before this change): a WebSocket fallback dial overtaken while it dials still flips `overWebSocket` when it lands; the page is told WebSocket while on WebTransport and the next change dials the WebSocket first (scratch test, `quic,quic,tcp,quic`). A 1-line form closes it, suite green. Fix row OVERTAKEN-FALLBACK-NO-EFFECTS and its review appended.
Not run: `scripts/gate.sh --quick --brief` stops at its prerequisites (no WASM build); CI did not run (not into `claude/release-v0`). `docs/lines/client.md` is 12 286 of 12 288 bytes. Findings, diffs and gate log: `docs/queue/OVERTAKEN-DIAL-NO-EFFECTS-REVIEW/`.
For the owner: the fix holds for what it set out to do, and it is ready to merge. One narrower case remains. The page tries a backup connection when the fast one cannot reach the server. If the network changes while that backup attempt is still dialling, and the backup then succeeds, the page still wrongly reports that it is on the backup, and its next reconnection tries the backup first. A one-line fix is queued. No owner decision.
