state: started
started: 2026-12-05 21:26 UTC
heartbeat: 2026-12-05 21:29 UTC
by: aUuGTTw8
outputs: commits on claude/release-2026-12-07 (PR 494)
## Resume
2026-12-05 21:29 UTC: fix pushed on claude/release-2026-12-07 (ff6323d05, 66ee3b71b): list.js dialPort (was trustedPort) gives no port unless the file names the TypeScript client or none; checkDial(dial, meta, file, client) refuses by name a file naming another client than the dial used; cacheOf moved to dial-link.js and tested (m1). Unit tests and 5 mutants killed (RELEASE-1207-FIX/mutants.txt); client probe re-run, wasm and ts files (client-probe.txt). Next: open-dial-first.md section 1 line; the whole gate on the tip (scripts/gate.sh, about 15 min); PR 494 body; result.
## Result
