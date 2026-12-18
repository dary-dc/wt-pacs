state: done
started: 2026-12-18 18:54 UTC
heartbeat: 2026-12-18 19:10 UTC
by: GhAiCbqQ
outputs: claude/scroll-report 0183df075, PR 574 (draft into claude/release-v0)

## Resume

2026-12-18 19:09 UTC: 20:20 338c7cf7a: waits a tie (ADR §8). Running the gate: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SCROLL-REPORT/gate.log. Next: line doc, draft PR into claude/release-v0, done
2026-12-18 19:05 UTC: 20:00 16dbb6ebe pushed: build, unit tests (mutated), telemetry-check --who passes on dev-server and fails on 3 page mutants; the waits' protocol pre-registered in ADR §8. Running: lab/scroll-report/waits.mjs 12 rounds into rows/waits-1218.jsonl (servers in ~/tc). Next: summary, deploy/README worst case, line doc, gate --brief, draft PR
2026-12-18 19:01 UTC: 19:40 3 commits on claude/scroll-report (tests mutated: 8 page mutants, 3 dev-server, today's nginx pattern each fail). Next: run telemetry-check.mjs locally on dev-server (--series-dir, --visit-reports), the waits A/B, docs (ADR §8 rows, deploy/README worst case, line doc), gate --brief, draft PR
2026-12-18 18:58 UTC: 19:20 ad53d83f7 on claude/scroll-report: telemetry.js steps/from/counts, viewer.js wiring, dev-server and nginx schema 4 at 16 KiB, deploy/visit_kept_test.py in the gate. Next: telemetry.test.mjs tests, telemetry-check.mjs (webdriver override, automated not kept, team marked), ADR §8 rows, README worst case, scripted scroll check
2026-12-18 18:55 UTC: 18:58 read the brief and the code (client/viewer/telemetry.js, viewer.js, controller telemetry, nginx, dev-server). Next: branch claude/scroll-report from release-v0 25a8a4f1b; build steps, view counts, from; receiver schema 4
2026-12-18 18:54 UTC: claimed. Next: the brief.

## Result

Done: draft PR 574 (`claude/scroll-report` 0183df075) into `claude/release-v0`. The report is now schema 4.
- `steps`: each reader step as [ms from the opening, frame, ms until its picture was painted, or null where the reader stepped on first]. Cine's steps and the opening frame are left out.
- `stepsLeftOut`: the report is at most 16 KiB and keeps the first steps that fit, about 1 000 (derived). `from`: user, team (a device marked once by `?team=1`) or automated (`navigator.webdriver`).
- Three of the view's counts the report dropped are in it now. The question names "how you moved through the slices"; a yes given under the old words is asked again, a no stands.
- Receivers (nginx and dev server): 16 KiB, schema 1 to 4, no automated visit kept. `deploy/visit_kept_test.py` (new, in the gate) fails on today's pattern.
- Checks: unit tests (8 page and 3 dev-server mutants each fail). `telemetry-check.mjs --who`: a scripted scroll gives its known steps, kept and marked the team's; an automated visit is not kept. It passed against the dev server here (3 mutants fail it); CI runs it against nginx.
- Waits of a fast scroll (pre-registered, 12 interleaved rounds against 25a8a4f1b): a tie with telemetry off (−0.08 ms [−0.63, +0.65]) and on (+0.68 [−0.10, +1.10]). Fixtures: one 4-core container, headless Chromium, SwiftShader, loopback, 256 copies of one grey frame. No phone, real link or other engine.
- The full gate did not run here: it stops at its prerequisites (wasm-pack absent, not installed). The steps that touch this change ran by hand, green (`docs/queue/SCROLL-REPORT/steps-run-here.txt`). CI does not run on this PR's branch; the review's merge push runs it.
- In plain words: each report now shows how a person scrolled and how long each slice took to appear. Lab runs are no longer kept, and your team's own visits are marked.
- Owner decision: the receiver's worst case a day rises from 71 MB to about 283 MB at the unchanged rate limits (`deploy/README.md` §Visit reports). Keep it, or lower the size or the rates.
