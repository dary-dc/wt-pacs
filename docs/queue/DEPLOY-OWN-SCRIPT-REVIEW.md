state: done
started: 2026-12-18 15:27 UTC
heartbeat: 2026-12-18 16:06 UTC
by: 4bGpw4AD
outputs: claude/release-v0 ce2fbcf35 (merge 84069c7b5), PR 571 merged

## Resume

2026-12-18 15:43 UTC: 2026-12-18 15:43 UTC: CI on cd94c6891 red: gate at the line docs' 12288-byte check (release.md 12673 B), image at a ghcr 'unknown blob' push; trimmed release.md to 12005 B, pushed ce2fbcf35; next: read CI on ce2fbcf35, then done
2026-12-18 15:32 UTC: 2026-12-18 15:32 UTC: no blocker; merged PR 571 into claude/release-v0 --no-ff (84069c7b5, line doc cd94c6891), pushed; local gate stops at the missing WASM build (no wasm-pack); next: read the push's CI run, then done
2026-12-18 15:30 UTC: 2026-12-18 15:30 UTC: read PR 571 diff (61377c690, base = release-v0 tip 262f2969b); deploy_test, agent_test, host-setup_test pass; own mutants running; next: findings, merge --no-ff into claude/release-v0, gate --brief
2026-12-18 15:27 UTC: claimed. Next: the brief.

## Result

Done: PR 571 merged into `claude/release-v0` `--no-ff` at `84069c7b5`, no blocker; tip `ce2fbcf35`, CI green there (gate, deploy, image runs 50329796866, 50329796801).
Findings: `docs/queue/DEPLOY-OWN-SCRIPT-REVIEW/findings.md`. Four minor ones: m1 a commit on a diverged branch counts as "newer" (theoretical today, `main` is inside the release); m2 after a roll back below this change, the agent has no hand-over until a deploy by hand; m3 the blobless clone is a third the git data but about 2 s slower, and `host-setup.sh` and the agent were not run from one; m4 the README dates the change by a branch name.
Checked (measured, this container, stubbed docker and curl, real git): `deploy_test.sh`, `agent_test.py`, `host-setup_test.sh` pass; five mutants of my own (every commit handed over, no repeat guard, guard not passed, ancestry reversed, script read from the clone) each fail `deploy_test.sh`.
The merged tree's first CI run (`cd94c6891`) was red: the gate's 12 288-byte line-doc limit (`docs/lines/release.md` at 12 673 B, the PR's entry plus mine) and a registry "unknown blob" on the arm64 image push. Fixed by folding the 12-18 fixes into one line-doc entry (12 005 B); the image passed on the next push without change.
Local gate stops at the WASM client prerequisite (no wasm-pack here), as the build's did: `docs/queue/DEPLOY-OWN-SCRIPT-REVIEW/gate.log`. Not run on a real host.
For the owner, plainly: deploying forward now uses the new commit's own deploy checks, and rolling back keeps the newer ones, so a corrected check takes effect on the deploy that brings it. It works as briefed and its tests catch every break I tried. The one gap worth knowing is that after a roll back to before this change, the agent cannot deploy forward with new checks until one deploy is run by hand.
