state: done
started: 2026-12-23 18:50 UTC
heartbeat: 2026-12-23 18:55 UTC
by: rXEP8wsN
outputs: findings docs/queue/BY-HAND-ANY-HOST-REVIEW/findings.md (claude/work-ledger 48d30518b); reviewed claude/new-machine 0db2ceb9c, PR 769; fix rows appended

## Plan

*Decides:* whether `claude/new-machine` (PR 769) is ready to merge into `claude/release-v0`, against its brief and §Reviews.
*Checks, in order:* (1) the diff: only the page, its two links, its workflow, its evidence and line doc; nothing of the product changed (`server/`, `client/`, `deploy/Containerfile`, compose files);
(2) the page against the brief: fresh Ubuntu, no nginx/clone/compose/compiler on the host, each step one sentence of why, the two `docker run` against `deploy/compose.yml` + `compose.host.yml` (env, mounts, ports, health checks), renewal hook, update, way back, check;
(3) the table: every item of the usual deploy the brief lists, kept or left out with a reason;
(4) the workflow runs the page's own blocks (extracted, not retyped), Docker and nginx removed first, test certificate said; permissions read-only, actions pinned, push-only trigger;
(5) the claims against the raw rows (run 51408384061) and CI's runs at the tip; the command count recounted;
(6) a mutant: break one page block and show the workflow's extraction would carry it (by reading, or a local extraction run);
(7) the simpler form looked for. Blockers append fix rows; else "ready to merge: branch, commit". Not merged (brief).

## Resume

2026-12-23 18:52 UTC: read page, workflow, compose diff, raw rows, CI run 51409384279 (green); no blocker so far; next: gate --quick on new-machine merged onto release-v0 in a scratch tree, a mutant of the extraction, findings
2026-12-23 18:50 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/new-machine` at `0db2ceb9c` (draft PR 769): **no blocker. ready to merge: claude/new-machine, 0db2ceb9c**; better merged with M1's fix after its review. Findings: `docs/queue/BY-HAND-ANY-HOST-REVIEW/findings.md`.
Checked: the diff (7 files, nothing of the product changed); both `docker run` against `compose.yml` + `compose.host.yml` (every value given or the image's default equal to compose's; health-check timing differs, m1); the renewal hook against `deploy/renew.sh`; the proof workflow (own branch, read-only, pinned; every page block run or named as not run); a mutant (`--websocket` cut from the page reaches the extracted script, which the WebSocket browser check fails on, by reading); the raw rows of run 51408384061 (3 runners: the whole sequence, before = after, downtimes 6.6–8.9 s, Chromium 3/3 exact over WebTransport and the WebSocket) and CI run 51409384279 at the tip, green; 15 commands recounted.
Gate: `--quick --no-browser` on the merged tree `fb0a2ad8a` stops at the WASM-client prerequisite (wasm-pack absent here, as for the worker); comment budget, line-doc size (largest 12 279), personal paths ok by hand; 3 unresolved links, the same 3 on `claude/release-v0` alone. No CI gate runs for this branch.
M1: the update keeps the first commit's seccomp profile (step 5 fetches it at `COMMIT`; the update never refetches); `BY-HAND.md` has the same gap. Safe failure (theory: the check fails, the way back restores), but the update cannot then succeed by the page. Fix row BY-HAND-ANY-HOST-FIX and its review appended (one line in each page's update, after BY-HAND-REPORTS-FIX-2-REVIEW), gathering m1–m3 (health flags, "Ubuntu 24.04" named, "as it came" narrowed to the snapshot).
Limits: read and recomputed from the rows; no workflow rerun by this review; the real certbot request remains unproven, as the work says.
For the owner: the new-machine page is sound and was shown working end to end on fresh runners; one gap — an update would keep using the old security profile — gets a one-line fix in both by-hand pages before merging.
