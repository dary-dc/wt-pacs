state: done
started: 2026-12-01 19:26 UTC
heartbeat: 2026-12-01 20:16 UTC
by: kj4jW5JG
outputs: `claude/release-label` `982410ed6`, draft PR 457 into `claude/eval-release`
## Resume
Done. Test `6c68a41e2`, fix `c23449392`, docs `0495e867a`, line doc `d2b7e933f`; mutants (`RELEASE-LABEL/mutants.txt`);
gate (`RELEASE-LABEL/gate.txt`, `gate-tail.txt`); draft PR 457; `982410ed6` drops the row's name from `client/README.md` and the line doc (`CLAUDE.md` §Docs).
CI on PR 457 is red only on the base's unlisted skip, fixed by PR 455 (commented on PR 457). Next:
RELEASE-FIXES-REVIEW reviews PR 457.
## Result
* The view's label is neutral (`visually-lossless` 2, the owner's answer, Amendment 1): *AV1 view*, *AV1 view ·
  fetching lossless…*, *Lossless check failed · AV1 view shown*; the button's way back reads *AV1 view*
  (`buttonOf`, now tested). *✓ Lossless* unchanged; state names and the concept *optimal quality* unchanged.
* Test first, failing on `709c30963` (measured); six mutants of `screen.js` caught (measured).
* Gate, local: every step passed but the decoders' rebuild, which Docker Hub refused (429, three tries). CI run
  46731383359 ran it: `GATE OK in 865 s`; the job is red only on the base's unlisted skip, PR 455's fix. Not timed: a
  constant string, no timed cell can move (theory). `demo-check.mjs` not run (needs ingested series).
* Fixtures and limits: Node 22 unit tests; headless Chromium on SwiftShader, one cloud container; no phone, no GPU,
  no real series on screen.
* Left: the ratio (*about N : 1*) of item 2, not in the owner's answer; the README's "meant to be visually lossless"
  wording is DOCS-SYNC-RELEASE's.
* For the owner: the green label over the AV1 picture now says *AV1 view* rather than *Optimal quality*: no quality
  claim, no "lossy". Only *✓ Lossless*, shown after the exact frame's checksum matched, claims quality. No decision.
