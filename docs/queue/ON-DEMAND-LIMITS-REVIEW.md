state: done
started: 2026-12-18 13:39 UTC
heartbeat: 2026-12-18 14:16 UTC
by: 5ujNkNkF
outputs: claude/release-v0 ce9f2ad55 (PR 567 merged), b6b19c4e4; findings docs/queue/ON-DEMAND-LIMITS-REVIEW/findings.md

## Plan

Decided: a blind merging review of PR 567 (`claude/on-demand-limits` 71d4e0234, docs only) against ON-DEMAND-LIMITS's brief.
Checks, simplest first: (1) the diff touches docs only; (2) every corrected number read against `admission.rs`, and
`docs/` + `deploy/` searched for a present-tense 64 or 1024 left; (3) the known limit's mechanism read against
`client/view/controller.js` `#arrived` and `FrameStore`'s budget; (4) the derived run re-run from its script on the
release tip, output compared; (5) the open question has the three options, theory per option and what decides it;
(6) glossary, comment and naming rules (no queue words in `docs/`); (7) link check, line docs in step.
A wrong number or a claim the code contradicts is a blocker. No blocker: merge into `claude/release-v0` `--no-ff`,
gate on the merged tree (`--quick`, docs only, say so), push, read CI green; then done.

## Resume

2026-12-18 13:59 UTC: CI gate on 905c06a12 red: docs/lines/client.md over 12 288 bytes (from PR 567); fixed at b6b19c4e4 (m4); next: read CI on b6b19c4e4, then ledger.py done
2026-12-18 13:58 UTC: line docs on claude/release-v0 905c06a12 pushed; CI on ce9f2ad55: images, arm64 tests, manifest green, gate and deploy cancelled by the 905c06a12 push; next: read CI on 905c06a12, then ledger.py done
2026-12-18 13:48 UTC: no blocker; merged into claude/release-v0 --no-ff at ce9f2ad55 and pushed; findings in docs/queue/ON-DEMAND-LIMITS-REVIEW/findings.md; next: read CI on ce9f2ad55 (gh api repos/dary-dc/wt-pacs/commits/ce9f2ad55/check-runs), then line docs and done
2026-12-18 13:40 UTC: review read: every number matches admission.rs, no present-tense 64/1024 left, fast-scroll re-run reproduces, links 3 unresolved = parent's; no blocker so far. Merged locally into claude/release-v0 (ce9f2ad55, not pushed); next: scripts/gate.sh --quick --brief on it, push, read CI
2026-12-18 13:39 UTC: claimed. Next: the brief.

## Result

Done, no blocker: PR 567 merged into `claude/release-v0` `--no-ff` at `ce9f2ad55`; line docs `905c06a12`, `b6b19c4e4`.
Checked: 256 and 16 against `admission.rs:8–9`, every corrected line in `deploy/README.md` and `transport/design.md`;
no present-tense 64 or 1024 left in `docs/` or `deploy/` (dated history only). The known limit read against
`controller.js` (`#arrived` paints only the current frame; `FrameStore`'s budget is the memory window in every preset;
on demand `decode: 1`); the derived run re-run, same output (fixtures: synthetic 64-frame 3×2 series, stub downloader,
five late decodes chosen, not measured). §Open: three options, theory, what decides it. Links: 3 unresolved, the parent's.
m1–m3 minor wording; m4: PR 567 put `docs/lines/client.md` over the 12 288-byte line-doc limit, missed locally (the
local gate stops at a missing WASM build a worker may not fetch) and caught by CI's gate on `905c06a12`; fixed at
`b6b19c4e4`. CI on `b6b19c4e4`: gate, deploy, arm64 server tests green; the amd64 image's push to the registry failed
with `unknown blob` (registry, not the tree: images green on `905c06a12`, which differs by two line docs), arm64
image cancelled with it; not re-run. Findings: `docs/queue/ON-DEMAND-LIMITS-REVIEW/findings.md`.
For the owner: the docs now say what on demand does when you scroll faster than frames decode (late frames not shown,
but kept in memory), list three fixes with the run that would choose, and quote the real session limits (16 per
address, 256 in all). For the owner: re-run the image job on `b6b19c4e4` if a green image there is wanted.
