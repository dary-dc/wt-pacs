state: done
started: 2026-12-16 17:08 UTC
heartbeat: 2026-12-16 17:22 UTC
by: CvwLkoMh
outputs: claude/line-docs-release d9b6adf58 (reviewed, not merged), PR 539

## Plan

Decided: blind review of the merge `d9b6adf58` on `claude/line-docs-release` (PR 539); not merged here.
1. Diff the merge against its two parents for `docs/lines/codecs.md` and `docs/lines/release.md`: every hunk the release
   side changed since `71550b59b` is kept or mapped (`docs/queue/LINE-DOCS-RELEASE-FIX-2/map.md`), nothing else changed.
2. Facts checked against `claude/release-v0` (shelved element, merged PRs, "Last verified" once).
3. `check_links.py`, byte bounds (12 288), comment budget; `gate.sh --brief` as far as the container allows.
Findings in this file, blockers first; checked by the commands run, named in the Result.

## Resume

2026-12-16 17:10 UTC: gate --brief stops at prerequisites (no wasm pkg), log pushed; findings so far: no blocker, m1 codecs.md:49 PR table still calls #536 a draft; next: read push gate run 49854083000 on e77ad7165, then ledger.py done
2026-12-16 17:09 UTC: 2026-12-16 17:09 UTC: hunks read, PR states by gh api, check_links 0 unresolved, bytes 12287/12108, budget ok on d9b6adf58; next: gate --brief in /tmp/claude-0/ldr, then the result
2026-12-16 17:08 UTC: claimed. Next: the brief.

## Result

Done, no blocker: `claude/line-docs-release` `d9b6adf58` (PR 539) is fit for USAGE-MERGES-2 to merge at that head. Not merged here.
Hunk by hunk (`git diff` of the merge against `71550b59b`, `5779699b6`, `e77ad7165`): the branch differs from `claude/release-v0` `e77ad7165` only in PR 539's five doc files; `plan.md`, `transport.md`, `docs/transport/design.md` are PR 539's side, unchanged on the release since `71550b59b`. Only `codecs.md` and `release.md` were resolved.
codecs.md: one element entry, the release's shelved form; `fda592905`, `040f763a1`, `3dc0bc3c3` are on the release; `lab/element/paths/README.md` no longer named.
release.md: one "Last verified" line; every release addition since `71550b59b` (front door 256/16, ARM64 and deploy and credit, IDLE-WORKER-FIX, presets, admission and CPU limit, GATE-NO-DAEMON, the 12-16 history) kept or mapped in `LINE-DOCS-RELEASE-FIX-2/map.md`, each checked; the dropped tokio measurement stands in `deploy/README.md` §Container settings, the Chromium 141 cause in admission.md §2026-12-16; the cut bbr bullet duplicates §V0's sentence.
PR states (`gh api`, 17:10 UTC): 536, 542, 545, 546, 547, 549, 553, 555, 556, 557 merged into `claude/release-v0`; 526 an open draft, as written.
Re-run here (*measured*): `check_links.py` 0 unresolved of 4510 links; bytes 12287 and 12108 (bound 12 288); `comment_budget.sh` 0. `gate.sh --brief` stops at its prerequisites (no WASM build in this container; log in this row's folder). CI's push gate on `e77ad7165`, whose tree differs only in those five doc files, green (run 49854083000); PR 509's pull_request gate red, the known `docs/worker-start.md` failure, not this change.
m1 (minor): `docs/lines/codecs.md:49`, §PRs still reads "#526, #536 ... drafts into `claude/release-v0`", against l.24 and `gh api` (536 merged). One cell; fix in place at the merge or leave to DOCS-PASS.
For the owner, in plain words: the shorter line documents now sit correctly on top of everything the release gained today; nothing was lost, the links resolve, and one table cell still calls an already-merged PR a draft.
