state: started
started: 2026-12-18 13:39 UTC
heartbeat: 2026-12-18 13:39 UTC
by: 5ujNkNkF
outputs: (none yet)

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

2026-12-18 13:39 UTC: claimed. Next: the brief.

## Result
