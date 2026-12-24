state: done
started: 2026-12-24 00:42 UTC
heartbeat: 2026-12-24 01:12 UTC
by: LEf8v1fm
outputs: claude/check-windowed-series-fix 7d4622077, PR 786 (draft into claude/release-v0); CI claude/release-check-windowed-series-fix-ci run 51476367984

## Resume

2026-12-24 00:59 UTC: CI run 51476367984 on claude/release-check-windowed-series-fix-ci (tip 7d4622077): lab, native, deploy green; product running. Next: read its stacks step, then ledger.py done.
2026-12-24 00:49 UTC: Gate CI fires only on claude/release-*: tip 7d4622077 pushed also to claude/release-check-windowed-series-fix-ci (the -ci precedent), run 51476367984. Next: wait on it (gh api actions/runs/51476367984), then ledger.py done.
2026-12-24 00:46 UTC: Draft PR 786 into claude/release-v0, tip 7d4622077. Local gate cannot run (wasm-pack absent; not installed by rule). Next: read CI's gate on claude/check-windowed-series-fix (gh api commits/<sha>/check-runs), then ledger.py done.
2026-12-24 00:45 UTC: Commits 51afa5d5f (the grep), 2cc10e67e (FIXTURES, line doc) on claude/check-windowed-series-fix; real summary line from check.mjs on a 40-frame series wider than its 32 window: new grep green, old red, dropped and inexact frame red. Line docs within bound merged onto release-v0. Next: gate --quick --brief, draft PR into claude/release-v0, read CI's product part.
2026-12-24 00:43 UTC: Commit 51afa5d5f on claude/check-windowed-series-fix (from 773's tip b60715f14): the grep reads 'client ts, nearby: W/W of n received, W exact'. Next: a real summary line from check.mjs on run_check's wide series, the line doc, the draft PR, CI's product part.
2026-12-24 00:42 UTC: claimed. Next: the brief.

## Result

Done. Plan (1), on #773's tip: `scripts/stacks_end_to_end.sh` has one grep for the new summary line, `client ts, nearby: W/W of n received, W exact,`. It claims the memory window of the default preset received and exact. Its header, its closing line and `docs/FIXTURES.md` §Stacks end to end now say "the memory window". Branch `claude/check-windowed-series-fix` 7d4622077, draft PR 786 into `claude/release-v0`.
Plan (2) ruled out. Derived: 256 MiB holds 1024, 341 and 65 frames of these sets, which have 64, 64 and 56, so the window is each whole set. `judge` already fails a run whose fill is not the metadata's window, and already checks whole series on run_check's wide series.
Mutants (measured, on a real `check.mjs` line in headless Chromium in this container; fixture: 40 frames of 160×160 whose metadata says 2048×2048 at 16 bits, a window of 32): the old grep is red and the new one green. With a frame dropped (31/32) or inexact (31 exact), the new grep is red.
CI: gate run 51476367984, all parts green on the same tip. The product part printed "stacks end to end, the memory window exact in the view, of: usb_cine 64, usb_cine_rgb 64, dbts_a1 56". The gate fires only on `claude/release-*`, so the tip was also pushed to `claude/release-check-windowed-series-fix-ci`. The local gate could not run here: `wasm-pack` is missing, and the rule is not to install it (gate.log).
For the owner: the release's end-to-end check of real ultrasound and breast-tomosynthesis series was failing only because it looked for the old wording of the viewer check's report. It now reads the new wording. For these three series the viewer's memory budget holds every frame, so every frame is still proven exact. Next, a later gather takes #773 and this fix together.
