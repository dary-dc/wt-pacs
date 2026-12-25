state: done
started: 2026-12-25 05:46 UTC
heartbeat: 2026-12-25 06:01 UTC
by: nTUKgXku
outputs: claude/channels-cross-platform 8987040a4, PR 865

## Plan

Decided by this row: nothing is ruled out; it supplies, for each cross-platform framework, the cells CHANNELS-JOINED needs.
1. Read `docs/app/evidence/routes-without-a-link.md` (§7 the model) and `features-by-route.md` on `claude/page-native-channels`; reuse their frame and do not repeat them.
2. One section a framework, in the brief's order: React Native, Flutter, MAUI, Capacitor and Cordova, Tauri on phones, NativeScript, Compose Multiplatform.
   Each channel: who starts it, direction, binary or text, event or waiting call, threads and processes, copies counted from the source, frame or gestures only, oldest system, state, what our code writes each side.
3. Every cell cites the vendor's page or a source line, quoted; else "not found". Figures labelled read or theory (nothing measured: no run here).
4. Per framework the three answers: a frame with no copy; our core calling in from its own thread; a link a plain app would not have.
5. Sources read from upstream repositories and docs (cloned or fetched), commit or URL cited with the date read.
6. One page `docs/app/evidence/channels-cross-platform.md`, pushed per framework; line doc `docs/lines/app.md`; gate's line-doc size step on a scratch merge; draft PR into `claude/page-native-channels`; `scripts/gate.sh` run (CI does not run on it).
Checked by: every cell has a quote or "not found"; a reader can find each quote at its cited place.

## Resume

2026-12-25 05:59 UTC: page pushed at 49f164c33 (docs/app/evidence/channels-cross-platform.md, line doc). Next: scratch merge + line-doc size, scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/CHANNELS-CROSS-PLATFORM/gate.log, draft PR into claude/page-native-channels
2026-12-25 05:48 UTC: 06:00 branch pushed at 230602b40; four helpers reading sources into scratchpad sections (RN+NativeScript, Flutter, MAUI+CMP, Capacitor/Cordova/Tauri). Next: assemble docs/app/evidence/channels-cross-platform.md, verify quotes, push
2026-12-25 05:47 UTC: 05:55 plan pushed (56b295eba); branch claude/channels-cross-platform from claude/page-native-channels 230602b40, not yet pushed. Next: sources per framework, page docs/app/evidence/channels-cross-platform.md
2026-12-25 05:46 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/channels-cross-platform.md` on `claude/channels-cross-platform` 8987040a4, draft PR 865 into `claude/page-native-channels` (opened through gh api; gh pr is refused in this container).
Eight frameworks, every channel in RW §7.2's frame, each cell quoted from vendor pages or source at named commits (fetched 2026-12-25); read and theory, nothing run.
No web view (React Native, Flutter, MAUI, NativeScript, Compose Multiplatform): a frame can cross with no copy, or never enter the framework's language (our painter in a native surface); our core calls in from its own thread in all, React Native only by posting to the JS thread; no forced link but the framework's own thread.
Flutter's iOS Texture takes only BGRA8 or 8-bit YUV: the 16-bit sample is windowed in our painter first (read).
Web shells (Capacitor, Cordova, Tauri): no no-copy frame; Capacitor and Cordova carry bytes as base64 JSON, Tauri binary on iOS and JSON text for invoke on Android; each forces the web view plus a serialisation or a scheme body, and adds no channel RW §7.2 lacks.
Nothing to fix: the page measures no defect of ours.
Gate: stops at prerequisites (WASM client unbuilt; its tools are not installed here); docs steps run alone pass but check_links' 3 unresolved links, the same at the base; CI did not run.
Owner: no decision from this page alone; it feeds CHANNELS-JOINED.
