state: started
started: 2026-12-18 13:39 UTC
heartbeat: 2026-12-18 13:59 UTC
by: 5ujNkNkF
outputs: claude/release-v0 ce9f2ad55 (PR 567 merged), b6b19c4e4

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
