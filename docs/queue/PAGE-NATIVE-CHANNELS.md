state: done
started: 2026-12-25 01:18 UTC
heartbeat: 2026-12-25 01:25 UTC
by: ZbnSqBYj
outputs: claude/page-native-channels, b982449c5, PR 853

## Resume

2026-12-25 01:23 UTC: 0fa622a7f pushed: routes-without-a-link.md §7 and glossary; next: line doc, the Android trial brief + review appended to queue-measure-2026-12-22.md, gate, draft PR into claude/app-routes-without-link
2026-12-25 01:18 UTC: claimed; branch claude/page-native-channels from origin/claude/app-routes-without-link 61f8a94e4; next: read sources, write docs/app/evidence/page-native-channels.md + a section of routes-without-a-link.md
2026-12-25 01:18 UTC: claimed. Next: the brief.

## Result

done. `routes-without-a-link.md` §7 on `claude/page-native-channels` at b982449c5, PR 853 (draft into `claude/app-routes-without-link`). Read and theory; nothing run.
Yes, the page can talk to a native part: Android recommends `addWebMessageListener`, two-way, binary from WebView 116, its listener on the UI thread, and "the system copies data across the inter-process communication (IPC) boundary" (source). It is the message channel already measured (S23: 3.52 ms a paced frame). Kotlin calls the Rust part by JNI. No API runs a native function inside the page's process on either platform (not found, beside the vendors' isolated-process lines).
A port from `createWebMessageChannel` can take a callback on the app's own handler, and per HTML it can be handed to our worker (theory, not run). iOS has no binary message channel to 26; named buffers from 27 go one way only.
With no native part, Android's web view already runs its network code in the app's process, so a part adds 0–2 copies and the UI thread's hop (theory).
Messages only (K-h, network, decode and paint native): about 11 bytes a step, no frame through the page (measured on iOS simulators, behaviour only). It eases WebKit's paint stall and the page's 256 MiB window, keeps the engine's memory at rest, costs a native decode with no SIMD on Arm and a second copy of the paint code. Order, provisional: on iOS ahead of the page with its link; on Android after K-e, beside the others.
Appended: PAINT-UNDER-PAGE-ANDROID and its review. Words fixed: "frames through the page", "messages" (glossary; §2's row corrected).
Gate: full gate not run (wasm-pack absent); link, line-doc and path steps pass; CI did not run.
Owner: whether messages only (K-h) becomes the form for the page-kept routes from here.
