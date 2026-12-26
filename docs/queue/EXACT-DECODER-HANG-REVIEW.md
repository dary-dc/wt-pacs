state: started
started: 2026-12-26 22:16 UTC
heartbeat: 2026-12-26 22:18 UTC
by: E9zu25Mi
outputs: (none yet)

## Plan
Decided: `claude/exact-decoder-hang` `cd98efd2e` (PR 1037) against its base `3b1d81a37` and its brief (EXACT-DECODER-HANG). Blind: this session wrote none of it.
1. Diff read: only `askExact` in `downloader.js` changes, plus tests and `docs/lines/client.md`.
2. The three new tests and the whole downloader suite rerun (Node 22, stand-in transport and decoders), all 30 client suites.
3. Mutants redone in a scratch tree: no `arm`; no `d.lost` line; `exact.decoder` read before the wire wait. Each must fail its own test.
4. Simpler form looked for; edge cases read (crash before up, replace while on the wire, deadline then respawn).
5. `scripts/gate.sh --quick --brief` on the branch merged onto `claude/release-gather-13` in a scratch tree; the line doc's size step; CI's run on PR 1037 read.
Ends "ready to merge: branch, commit" or fix rows, not merged.

## Resume

2026-12-26 22:18 UTC: 2026-12-26 22:18 UTC: downloader suite exit 0 at cd98efd2e; mutants (no arm, no d.lost, decoder read before wire wait) each fail only their test. Next: merged tree onto claude/release-gather-13, all client suites, gate --quick --brief, CI on PR 1037.
2026-12-26 22:16 UTC: claimed. Next: the brief.

## Result
