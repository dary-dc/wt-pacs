state: done
started: 2026-12-23 00:05 UTC
heartbeat: 2026-12-23 00:10 UTC
by: xvgMj8Y4
outputs: claude/first-dial-closed-wait c851b1b1d, PR 692

## Resume

2026-12-23 00:08 UTC: 1ce78c45b: fix + clause + line doc; dispatch TS 758/758, mutant only FAIL; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/FIRST-DIAL-CLOSED-WAIT-FIX/gate.log, then draft PR into claude/release-v0, done
2026-12-23 00:06 UTC: fix d26565711 pushed: clause passes 3/3, dispatch TS 740/740 (decoder vendor absent, frame check skipped); next: vendor, rig whole again, gate --brief, line doc, draft PR
2026-12-23 00:05 UTC: clause aCloseDuringTheFirstDialsWaitEndsThem pushed on claude/first-dial-closed-wait e42a37925, fails on 2078a05de 3/3 (2 dials); next: if (closed) throw e; after sleep in firstDial, rig whole, gate
2026-12-23 00:05 UTC: claimed. Next: the brief.

## Result

Done. `claude/first-dial-closed-wait` `c851b1b1d`, draft PR 692 into `claude/release-v0` (over #686 at `2078a05de`).
Product: `if (closed) throw e;` after `sleep(redialMs)` in `firstDial` (`client/transport/downloader.js`), no other loop touched.
Clause `aCloseDuringTheFirstDialsWaitEndsThem` (`client/contract/dispatch-rig.ts`), from the review's probe: first dial refused,
`redialMs` 600, close 100 ms into the wait, dials counted 1 000 ms later. Measured (cloud container, headless Chromium, the
dispatch rig's fake transport; behaviour only, no time quoted): on `2078a05de` FAIL "(2 dials)" 3 of 3; with the line passes 3 of 3;
dispatch over TS 758/758; mutant (line dropped) 757/758, the clause the only FAIL. Its close lands inside the wait on the rig as is.
Also: the four `tsc` runs clean, `comment_budget.sh` ok, `check_links.py` the base's same 4 unresolved, the transport's node tests pass.
Not run: the dispatch rig over WASM and the gate whole: no `wasm-pack` nor wasm32 target here, the gate stops at its prerequisites
(`docs/queue/FIRST-DIAL-CLOSED-WAIT-FIX/gate.log`). The PR was opened through the REST route; `gh pr create` is refused here.
Line doc `docs/lines/transport.md` updated (12 285 bytes). Review next: FIRST-DIAL-CLOSED-WAIT-FIX-REVIEW.
For the owner, plainly: if a viewer was closed while the client was waiting to retry a failed first connection, it still made one more
connection attempt afterwards. Nobody saw it, but the server and the network paid for one pointless handshake. One line now stops it,
and a new test proves the extra attempt is gone. Nothing for you to decide.
