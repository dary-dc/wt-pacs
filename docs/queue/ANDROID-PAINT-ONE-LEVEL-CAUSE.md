state: done
started: 2026-12-27 03:52 UTC
heartbeat: 2026-12-27 04:49 UTC
by: MnapCujh
outputs: claude/android-paint-level 250603db1, draft PR 1059 into claude/page-whole-iphone

## Resume

2026-12-27 04:47 UTC: aad40ca2e: rows of 52056130390: cause found, the place pass's LINEAR filter at texel centres on the demo-sized texture (172254 of 1931370 off; NEAREST 0; write pass 0; small textures 0). Next: cause section in page-whole-android.md, append FIX row + review, line doc, draft PR into claude/page-whole-iphone.
2026-12-27 04:41 UTC: still waiting on run 52056130390 (d11b3633e).
2026-12-27 04:21 UTC: d11b3633e: probe extended (place at the demo geometry 1142x1785 in 1082x2273 at -30,244; viewer module on a 12-bit frame that size), check-view read-backs list first differing pixels; local Chromium all exact (also viewer check at dpr 2.625, 412x866). Waiting on run 52056130390; then its rows into lab/page-whole/rows/paint-<run>/.
2026-12-27 04:18 UTC: rows of 52053596982 committed: every GL pass exact on the emulator (write, place, cells at whole device pixels but pan, viewer module at dpr 1); fill still worst 1 at 1082x2273, dpr 2.625. Next: the viewer check locally at dpr 2.625 (client/viewer/check.mjs, deviceScaleFactor patched), then the viewer's readbacks with differing pixels.
2026-12-27 04:07 UTC: waiting on run 52053596982 (android-paint-level at eacb232fa); then gh run artifact android-paint-level into lab/page-whole/rows/paint-52053596982/, the cause section.
2026-12-27 03:57 UTC: eacb232fa: paint visit + workflow android-paint-level.yml pushed; next: read its run (gh api actions/runs?branch=claude/android-paint-level), commit rows to lab/page-whole/rows/paint-<run>/, write the cause section.
2026-12-27 03:56 UTC: a52fb5010 probe page (lab/paint-level) pushed, local headless Chromium: exact cells 0 differ at dpr 1. Next: a paint visit in the plain shell (Lab.kt, run.sh) and a workflow android-paint-level.yml on this branch, then read its rows.
2026-12-27 03:52 UTC: claimed. Next: the brief.

## Result

Cause found (measured, API 36 emulator, renderer "Android Emulator OpenGL ES Translator (Google SwiftShader)", runs 52053596982 and 52056130390): the place pass's LINEAR filter. At 1:1 on the fill's geometry (a 1142x1785 texture into 1082x2273) it returns 172 254 of 1 931 370 pixels one level off. NEAREST returns 0. The window pass's b/255 write is exact (0 of 256). Small textures are exact. Every differing pixel samples a texel centre. So none of (a) the write's rounding, (b) a .5 boundary or (c) the compositor.
The fill still reads back worst 1, 4 of 4 per visit. The first differing values are all the reference less 1.
Theory, not isolated: the GPU carries the filter coordinate at about 16 bits.
Outputs: lab/paint-level (a probe page, as a 'paint' visit of the plain shell); check-view read-backs now list their first differing pixels; workflow android-paint-level; rows lab/page-whole/rows/paint-*; page-whole-android.md section "Why the paint is one level off", with the fill row corrected in place; docs/lines/app.md.
Action: ANDROID-PAINT-PLACE-FIX and its review appended. The fix: texelFetch plus the reference's weights in the place pass, its mutant, and 12 fill visits at worst 0.
Misses: 1 of 3 paint visits in 52056130390 timed out before its page loaded.
Not run: scripts/gate.sh. It stops at its prerequisites (WASM client unbuilt, wasm-pack absent here). Run locally instead: paint check green, viewer check exact on dbts_a1 (also at DPR 2.625), comment budget, line-doc size on a scratch merge. CI did not run.
Fixtures and limits: dbts_a1, the suite's generated frames and seeded noise; one emulator image on one runner; behaviour only; no phone's GPU measured.
In plain words: on the Android emulator our viewer showed some grey levels one step darker or lighter than the decoded picture. Our own code computes the picture correctly. The emulator's graphics, asked to read a pixel exactly at its centre, mixes in a little of the neighbouring pixel once the picture is large. We can make the paint independent of that by reading the pixels ourselves instead of asking the graphics to blend them. That fix is the next row. Whether real phones do the same is not measured.
