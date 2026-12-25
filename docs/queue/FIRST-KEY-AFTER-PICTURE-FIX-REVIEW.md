state: done
started: 2026-12-25 17:26 UTC
heartbeat: 2026-12-25 17:31 UTC
by: npgbwgxG
outputs: none: reviewed claude/release-v0 9c7399ff8 (PR 862, 1e6d1208e); findings c40fb27d0 on claude/work-ledger

## Resume

2026-12-25 17:29 UTC: early-key-check passes at 9c7399ff8; both mutants (awaits above controls; showFrame(0)) fail. Next: the brief's extra question, controls acting before the view can take them (cine, lossless, drags, before any picture)
2026-12-25 17:26 UTC: claimed; reviewing at claude/release-v0 9c7399ff8: fix is PR 862 (fbfd41b60, d79d43cea). Next: rerun client/viewer/early-key-check.mjs, redo the mutant, check controls before connectView
2026-12-25 17:26 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: claude/release-v0, 1e6d1208e (already merged, PR 862); the fix row rightly changed no code.
Rerun at 9c7399ff8 (behaviour only; this container's headless Chromium, SwiftShader; 8 slices of the grey test frame; a local series-server held with SIGSTOP; not a phone): early-key-check passes; awaits moved back above the controls fails it in both presets; showFrame(0) for showFrame(view.current) fails it on-demand. CI green on PR 862's head e5fff3c49; run_check.sh not run here (decoder vendor absent).
The brief's question, whether an early control acts before the view can take it: no. Every control posts to the view worker, whose controller exists from the constructor's start message; lossless stays hidden until the pair; drags need a shown picture. Measured with the server stopped before load (no picture, slider hidden): ArrowRight, End and Space are taken and kept once frames arrive, both presets, no page error.
m1: the kit's simulator check without its 2 s wait still needs claude/release-v0 in the kit's branches (that line's merge). m2: pinch and pan before the first picture read, not run.
Findings and the check script: docs/queue/FIRST-KEY-AFTER-PICTURE-FIX-REVIEW/.
For the owner, in plain words: the fix that makes the first key press after the picture work is in the release branch and a test guards it; I broke it on purpose two ways and the test caught both. Pressing keys or cine even before any picture appears also works: the step is remembered and shown once the images arrive. The iPhone kit just needs the newer release branch to see it.
