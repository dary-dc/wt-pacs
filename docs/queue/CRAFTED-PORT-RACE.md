state: done
started: 2026-12-23 01:26 UTC
heartbeat: 2026-12-23 02:25 UTC
by: 5x7BTtSS
outputs: claude/crafted-port-race, d278782da, PR 696

## Resume

2026-12-23 02:05 UTC: waiting on CI run 51222972477 (claude/release-crafted-port-race-ci, tip d278782da + release.md trim), then done
2026-12-23 01:55 UTC: d278782da red only on release-v0's own release.md (run 51221769151). CI-only mirror claude/release-crafted-port-race-ci (tip + release.md trimmed, not for merge) to read the rest of the gate; then done
2026-12-23 01:47 UTC: CI 51219336567 red only on line-doc size: client.md (my PR line) and release.md (base's). Trimmed client.md to 12288. Next: read CI on the new tip, then done
2026-12-23 01:46 UTC: PR 696 at 4097308b6; waiting on CI gate run 51219336567 (claude/release-crafted-port-race), then ledger.py done
2026-12-23 01:32 UTC: 4097308b6 (line doc), PR 696 draft into claude/release-v0. CI gate on claude/release-crafted-port-race at 4097308b6: wait, read whole, then ledger.py done
2026-12-23 01:31 UTC: 28523d062: 4 mutants killed, old shape fails test; crafted.mjs green 4/4 here; local gate stops at missing WASM pkg (container). CI gate run 51219186042 on claude/release-crafted-port-race. Next: read it whole, draft PR into claude/release-v0, line doc, done
2026-12-23 01:28 UTC: 28523d062 on claude/crafted-port-race: one-port.mjs + test, crafted.mjs wired. Next: mutants, gate --quick --brief, draft PR, line doc
2026-12-23 01:26 UTC: claimed. Next: the brief.

## Result

Done: draft PR 696, `claude/crafted-port-race` `d278782da` into `claude/release-v0`; test only, no product change.
* `client/viewer/one-port.mjs`: TCP takes a free port, UDP binds the same number; a number taken in either is given up and another tried (8 tries). `crafted.mjs` uses it; the transport file still names the one number both listen on.
* `client/viewer/one-port.test.mjs` (in the gate) holds the first number tried in UDP, then in TCP. Measured: the pre-fix shape (UDP first, no retry) fails it with `EADDRINUSE`; 4 of 4 mutants killed (no retry on either side, retry on the same number, UDP on its own number).
* Fixtures: one cloud container, x86_64; `crafted.mjs` green 4 of 4 there. The local gate stops at the missing WASM client build (`gate.log` here), so the whole gate was CI's.
* CI: run 51221769151 on the tip (`claude/release-crafted-port-race`) is red only on `claude/release-v0`'s own `docs/lines/release.md` (12 676 bytes, over 12 288), still there. Run 51222972477 on `claude/release-crafted-port-race-ci` (the tip plus one commit trimming `release.md`, for CI's read only, not for merge): gate OK in 1140 s, `one-port: ok`, crafted step green; deploy green.
* `docs/lines/client.md` carries PR 696's line and sits at exactly 12 288 bytes (three wordings shortened, nothing dropped).
For the owner: the crafted-link check sometimes failed because it picked a free UDP port and then assumed the same number was free for TCP; it now takes TCP first and moves to another number if UDP has it, and a test makes that collision happen on purpose. `claude/release-v0` stays red on its own `release.md` size until someone trims that line doc; the branch `claude/release-crafted-port-race-ci` only served that CI read and can be deleted by you.
