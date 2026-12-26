state: done
started: 2026-12-26 22:16 UTC
heartbeat: 2026-12-26 22:21 UTC
by: E9zu25Mi
outputs: docs/queue/EXACT-DECODER-HANG-REVIEW/findings.md at ac10021ec; reviewed claude/exact-decoder-hang cd98efd2e (PR 1037, no commit)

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

Done 12-26: a blind review of `claude/exact-decoder-hang` `cd98efd2e` (PR 1037) found no blocker. **ready to merge: claude/exact-decoder-hang, cd98efd2e** (not merged, as the row says).
Rerun (measured): the downloader suite passes with its three new tests. With the branch merged onto `claude/release-gather-13`, all 30 tracked client Node suites pass and the comment budget is ok.
Mutants redone (measured): no `arm`, no `d.lost` line, and the decoder read before the wire wait each make only their own test fail.
Scope: only `askExact` changed (two lines). Two older tests now answer a frame they left owed, after their checks. No simpler form was found.
Read, no action: an exact decoder that crashes before it comes up is not respawned, so its later frames fail by name. This matches the view pool's `lose` policy, and respawning would loop.
Minor m1 (gathered at the end, no fix row): `docs/lines/client.md` is 12 400 bytes, over the gate's limit of 12 288. About 120 bytes need trimming.
Gate: `--quick` stops at its prerequisites (no `wasm-pack`; nothing installed). No check-run was found on `cd98efd2e`, so CI did not run.
Fixtures: Node 22 with a stand-in transport and stand-in decoders. No browser, real decoder, network or time. Findings: `docs/queue/EXACT-DECODER-HANG-REVIEW/findings.md`.
For the owner, in plain words: before this fix, a full-quality decoder that froze could leave its picture waiting forever. Now the decoder is replaced after the decode deadline. A decoder that never started now says so instead of silently swallowing the frame. Both changes are one line each and correct, and the branch can be merged once its line doc is trimmed. Nothing is asked of you.
