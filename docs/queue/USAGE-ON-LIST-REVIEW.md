state: done
started: 2026-12-18 14:18 UTC
heartbeat: 2026-12-18 14:40 UTC
by: jCpwvijF
outputs: claude/release-v0 0570f4a1b (PR 568 merged); findings docs/queue/USAGE-ON-LIST-REVIEW/findings.md

## Resume

2026-12-18 14:34 UTC: merged at 0570f4a1b; its own gate/deploy cancelled by the next push 262f2969b (PR 569, another row); waiting on CI gate for 262f2969b, then ledger.py done
2026-12-18 14:23 UTC: no blocker; PR 568 merged into claude/release-v0 --no-ff at 0570f4a1b (release.md trimmed under 12 288 in the merge); findings in docs/queue/USAGE-ON-LIST-REVIEW/findings.md. Next: read CI on 0570f4a1b (gh api repos/dary-dc/wt-pacs/commits/0570f4a1b/check-runs), then ledger.py done
2026-12-18 14:19 UTC: 2026-12-18 14:31 UTC: diff read (PR 568, claude/usage-on-list 736ea9977 vs release-v0 b6b19c4e4): option (a) as briefed, presets.js unchanged, no blocker so far; list.test passes. Next: cargo build pack-series + series-server, series-check.mjs on the branch, mutants, then merge --no-ff into claude/release-v0, gate --quick --brief, push, read CI.
2026-12-18 14:19 UTC: 2026-12-18 14:30 UTC: diff read (PR 568, claude/usage-on-list 736ea9977 vs release-v0 b6b19c4e4): option (a) as briefed, presets.js unchanged, no blocker so far; list.test passes. Next: series-check.mjs on the branch, mutants, then merge --no-ff into claude/release-v0, gate --quick --brief, push, read CI.
2026-12-18 14:18 UTC: claimed. Next: the brief.

## Result

Done, no blocker: PR 568 (`claude/usage-on-list` 736ea9977) merged into `claude/release-v0` `--no-ff` at `0570f4a1b`.
Checked: option (a) as briefed (`choosePreset` from the list, `presetOf` and `presets.js` unchanged, `?preset=` and aliases still win); names and lines read from `PRESETS`, not copied; the viewer's select, styles, `dataUsageOn` and their imports gone; the choice never leaks into a link (`withExtras` keeps three keys).
Measured here: `list.test.mjs` passes, two mutants fail it; `series-check.mjs` passes (headless Chromium, 360×740 touch, local series-server and dev-server, 5-frame grey HTJ2K fixture; no phone, no real link), and a mutant with `#usage` back in the viewer fails it. Files-fetched comparison read, not re-run.
m1: the merge put `docs/lines/release.md` at 12 447 bytes (over 12 288); fixed in the merge commit (PR 568 folded into the fixes' bullet). m2 (minor): the radios have no fieldset/legend.
Local gate stops at its prerequisite (no WASM client build here); CI on `262f2969b` (this merge plus PR 569's, which cancelled the run on `0570f4a1b`): gate, deploy, both images, arm64 server tests, manifest green.
Findings: `docs/queue/USAGE-ON-LIST-REVIEW/findings.md`.
For the owner, plainly: the data usage choice now lives on the series list and the viewer no longer has the dropdown; it is merged into the release branch and CI is green. Nothing is on `main`.
