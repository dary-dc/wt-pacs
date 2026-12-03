state: done
started: 2026-12-01 21:27 UTC
heartbeat: 2026-12-01 21:52 UTC
by: 8gmvdDJd
outputs: claude/eval-release 014822c5e (five --no-ff merges from 709c30963 and a line-doc commit; also at claude/release-fixes-review); findings in PRs 452, 454, 455, 456, 457 bodies (GitHub shows them merged)
## Resume
Claimed. Reading of the needs: "the six RELEASE-* PR rows above" are done but RELEASE-ASKS-FIRST, held by Amendment 3
(no brief to run, so never done); the five PR rows (FIX-438 PR 452, FIX-LAYOUT PR 454, FIX-CI PR 455, TEXTURE PR 456,
LABEL PR 457) and RELEASE-REMOVALS are done.
Done: the five diffs read against their briefs and CLAUDE.md; no blocker found so far. The five merged --no-ff in the
order 455, 454, 456, 457, 452 onto claude/eval-release 709c30963, conflicts resolved (docs/lines/*.md both sides kept;
paint-worker.js the null frame's clear before the texture limit; viewer.js buttonOf with 452's `about` guard), pushed
as claude/release-fixes-review bab469b82 (not yet claude/eval-release). Unit tests pass on it; 8 mutants re-run, all killed. Gate (full) running since 2026-12-01 21:35 UTC.
Was next: scripts/gate.sh on bab469b82 (in /home/user/rv: git checkout claude/release-fixes-review), then the findings
into each PR body (gh api -X PATCH repos/dary-dc/wt-pacs/pulls/N -f body=...), then
git push origin claude/release-fixes-review:claude/eval-release (fast-forward from 709c30963) if the gate is green.
Done. Nothing left to resume.
## Result
Reading of the needs: RELEASE-ASKS-FIRST is held (Amendment 3), so the five built RELEASE-* PRs were reviewed.
No blocker in any; merged --no-ff into claude/eval-release in the order 455, 454, 456, 457, 452, conflicts only in
docs/lines/*.md (both kept), paint-worker.js (452's null-frame clear before 456's size check) and viewer.js (457's
buttonOf with 452's overlay guard). Measured: unit tests pass on the merged tree; 8 mutants re-run, all killed;
scripts/gate.sh full, GATE OK in 874 s, the pair's skip gone, the painter's limit probe held (8192, SwiftShader).
Skipped: native painter and window, stacks end to end, cross-codec arm and Firefox, nginx. Not re-timed (authors'
timed rows stand). Fixtures: the gate's own; node rigs with fake transports and stub decoders; one 4-core container.
Minors in the PR bodies; 452 m3: PR 458 (the cache) now conflicts with the merged 452 in store/controller/downloader.
For the owner: five small fixes are now on the release branch: CI green, Firefox colour groups decoded on one
decoder, an over-size frame refused by name, the neutral "AV1 view" label, and a frame that cannot be delivered
shown blank instead of the previous slice. One risk to decide after the release (452 M1, derived, not measured): a link
drop longer than about 6-30 s leaves the frames then wanted blank until a reload, because the decided rule asks a
lost frame only once more. Owner question: keep one re-ask, or forget lost frames when the session resumes?
