state: done
started: 2026-12-26 14:30 UTC
heartbeat: 2026-12-26 14:36 UTC
by: uyCyCXp1
outputs: claude/cache-copy-off-wait db9ba4fe2, PR 992 (reviewed, not merged); findings docs/queue/CACHE-COPY-OFF-WAIT-REVIEW/findings.md

## Resume

2026-12-26 14:33 UTC: 2026-12-26 14:33 UTC: reading PR 992 at db9ba4fe2; downloader tests green; mutants copy-at-dispatch, whole-buffer, release-first, keep-failed caught; running keep-false, no-release. Next: findings, ledger.py done
2026-12-26 14:30 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 992 (claude/cache-copy-off-wait at db9ba4fe2), no blocker; not merged, as the row says.
Checked by reading: dispatch posts the wire's bytes with no copy; the copy is taken in the done handler after the picture is posted and before the buffer returns to the ring, the frame's own length; nothing is kept on a failed or false decode; a frame lost with its decoder is read from the cache or asked of the wire once; a corrupt cache entry is still rewritten (cache.read drops it); decoder.js is the only sender, and no decoder writes into its input.
Measured here (this container, Node, the cache's tests run with XXH3 built): the downloader's tests green; five mutants redone, each caught. CI on db9ba4fe2 green (gate product and lab, deploy, parts). The local gate was not run here (no wasm-pack, no decoder vendor). The branch merges onto claude/release-v0 with no conflict.
Minors in docs/queue/CACHE-COPY-OFF-WAIT-REVIEW/findings.md: m1, no test catches the wire buffer not being handed back to the ring (a gap that predates this PR, on a line it renamed); m2, a misplaced parenthesis in docs/client/design.md; m3, the derived gain has no evidence file on the release yet (PR 931 is not merged).
For the owner: the change does what it says. The cache's copy of each new frame now happens after the picture is shown, not before, and a crashed decoder's few frames are fetched again. Nothing needs your decision.
ready to merge: claude/cache-copy-off-wait, db9ba4fe2
