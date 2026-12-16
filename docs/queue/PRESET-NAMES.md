state: done
started: 2026-12-16 06:46 UTC
heartbeat: 2026-12-16 07:18 UTC
by: ARSbiign
outputs: claude/preset-names c5cd36d7d, draft PR 547

## Resume

2026-12-16 07:03 UTC: bd438f103 pushed; page checks pass (viewer, level, crafted); first gate run failed only on missing xxhash (no venv), re-running with PYTHON=.venv/bin/python; next: line doc, draft PR
2026-12-16 06:48 UTC: Renamed in code, lab and docs at bd438f103 on claude/preset-names; next: gate --brief with the page check, line doc, draft PR into claude/release-v0
2026-12-16 06:46 UTC: claimed. Next: the brief.

## Result

Done: the presets are named on demand, nearby (was window, the default), wider (was read-ahead) and whole series in labels, saved values, `?preset=`, the telemetry report, the page checks, `lab/read-ahead/run.mjs`, the glossary, defaults, the telemetry ADR and client/README.md (`claude/preset-names` c5cd36d7d, draft PR 547 into `claude/release-v0`).
No aliases: a saved old name opens the default and a linked one is refused; presets.test.mjs holds both, two mutants killed (old name kept; old default). `?fill=0` and `?window=v0` stay as lab links.
`lab/view-dk/trace-presets.txt` regenerated: only the names changed (derived: identical behaviour).
Search for each old name: left only in history (evidence docs, measured rows, mutants.txt's recorded output, trace-release.txt, dk-exact.mjs, line-doc entries) and in the server's disk read-ahead, ruled out.
Checked: gate --brief OK, page checks included (one cloud container, headless Chromium, grey smoke frames, no phone, no real link; skips by name in docs/queue/PRESET-NAMES/gate.log).
For the owner, plainly: the data-usage menu now says Nearby and Wider; anyone who had picked Window or Read-ahead before simply gets the default (Nearby) the next time they open the page, and nothing else changes in what the viewer fetches.
