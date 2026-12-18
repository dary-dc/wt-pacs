state: done
started: 2026-12-18 16:23 UTC
heartbeat: 2026-12-18 16:51 UTC
by: A3w7api6
outputs: claude/release-v0 f21afa5b1 (merge of PR 572), 52b4bf95c line doc; findings docs/queue/REPORTS-BY-CHOICE-REVIEW/findings.md

## Plan

Blind review of `claude/reports-by-choice` (PR 572, 3 commits on `claude/release-v0` ce2fbcf35) against REPORTS-BY-CHOICE's brief (docs/queue-deploy-2026-12-18.md) and the release-fixes §How these rows land.
1. Read the diff: deploy/ (entrypoint, nginx template, README, check scripts), client/viewer telemetry and list, dev-server, lab hosts' settings, CI gate.yml, docs (ADR §7 §8, defaults, client README, line docs).
2. Check each brief item: (1) on unless 0, empty kept, other values refused; (2) list offers only on 204, list not delayed; (3) ?telemetry=1 panel without claim to send, hide-send kept; (4) no trim/rotate/copy, crontab line gone, worst case stated; lab/check settings written out off; rules-out untouched (report contents, question words, rate limits, server telemetry).
3. Run what this container can: entrypoint_test.sh, telemetry-check.mjs against dev-server, mutate one test of each; gate --brief.
4. No blocker: merge into `claude/release-v0` --no-ff, gate on merged tree, push, read CI (gate.yml runs on claude/release-* push) green. Blocker: findings, fix rows, no merge.

## Resume

2026-12-18 16:44 UTC: CI 52b4bf95c: deploy job green (web-image telemetry step ok); waiting on gate job and image run
2026-12-18 16:36 UTC: findings pushed (no blocker, m1-m3); waiting on CI runs 50339019558 gate, 50339019518 image for 52b4bf95c
2026-12-18 16:32 UTC: line doc 52b4bf95c pushed to claude/release-v0; waiting on CI for 52b4bf95c (gate.yml push run)
2026-12-18 16:31 UTC: merge f21afa5b1 pushed to claude/release-v0; local gate stops at prerequisites (no WASM client build, as the build's); next: read CI gate.yml run on f21afa5b1, then findings, line doc, done
2026-12-18 16:31 UTC: telemetry-check via series-check vs dev-server ok (10 ok), 2 more mutants caught (viewer box, list box); running gate --brief on merged tree f21afa5b1 (local claude/release-v0), then push merge, read CI
2026-12-18 16:27 UTC: entrypoint_test, runner_test pass, 3 mutants caught; merged locally f21afa5b1 (not pushed); building pack-series/series-server for telemetry-check, then gate --brief on merged tree
2026-12-18 16:24 UTC: diff read (17 files); next: entrypoint_test, runner_test, telemetry-check vs dev-server, mutants, then merge into claude/release-v0 --no-ff, gate, CI
2026-12-18 16:23 UTC: claimed. Next: the brief.

## Result

Done: PR 572 (`claude/reports-by-choice` a8e6d3f94) reviewed blind, no blocker, merged into `claude/release-v0` `--no-ff` at `f21afa5b1` (no conflict; the base was the tip), line doc `52b4bf95c`.
CI on `52b4bf95c` read green: gate (whole gate.sh), deploy (its new step "Telemetry offered and kept by default, neither at VISIT_REPORTS=0" against the web image, the container made anew included) and image.
Checked here (nothing timed): entrypoint_test and runner_test pass; series-check runs telemetry-check against dev-server with and without reports, 10 ok. Five mutants caught (empty no longer kept, other values accepted, lab export removed, the bar's box for any source, the list's box whatever the answer).
Fixtures: the grey 16-bit contract frame in 3 and 5 frame series; one headless Chromium in one container; CI's grey series for the image.
Not run here: the full gate (stops at prerequisites, no WASM client build: gate.log) and Docker; both read from CI instead.
Minor, none blocks (findings.md): m1 nothing tests a hide before the host's answer still sends; m2 a lab check's label says "without VISIT_REPORTS" for what is now VISIT_REPORTS=0; m3 defaults.md's ?telemetry row points at stale viewer.js lines.
For the owner: on the release branch, anyone who ticks telemetry now has their report kept by default. A host started with VISIT_REPORTS=0 keeps none and the page then offers telemetry nowhere, so nothing claims to send reports that are thrown away. The log is never trimmed: it grows (at worst about 71 MB a day, derived) until the operator moves it.
