state: done
started: 2026-12-25 06:04 UTC
heartbeat: 2026-12-25 06:14 UTC
by: CLw3vYeb
outputs: claude/app-routes-wide-search 14d9daa4c, PR 867

## Plan

Decided by the brief: one evidence page, `docs/app/evidence/routes-wide-search.md`, on `claude/app-routes-wide-search`
from `claude/page-native-channels`; a draft PR into it; nothing built or run, so every row is *source* or *theory*.
1. Read `routes-without-a-link.md` and `features-by-route.md` (and *WA* where it already holds a route) so nothing is repeated.
2. Search first: open-source medical viewers and apps that move many large pictures, which route each took, by its own word.
3. One paragraph and one table line per route the brief names and per route the search brings up: how it works, channels,
   network (own QUIC with migration), decoder and paint, bit depth, state and maintainer, what of our code stays.
4. Then the three to look at beside the present ones, and those that fall by a hard fact, the fact quoted.
Checked by: every cell a quoted source with its URL or "not found"; the page's line-doc pointer; gate `--quick` on the branch.

## Resume

2026-12-25 06:13 UTC: 06:45 UTC: page pushed at 14d9daa4c (docs/app/evidence/routes-wide-search.md, line doc, app README). Next: gate --quick, comment budget, draft PR into claude/page-native-channels, done.
2026-12-25 06:10 UTC: 06:25 UTC: two of three research reports in (medical viewers and large-picture apps; other engines and installed web apps), key Apple, Discord, Shopify, OHIF quotes re-fetched. Next: the drawing-layer report, then write docs/app/evidence/routes-wide-search.md.
2026-12-25 06:06 UTC: 06:15 UTC: plan pushed; branch claude/app-routes-wide-search at origin/claude/page-native-channels; three research subagents running (medical viewers, other engines and web apps, drawing layers and languages). Next: write docs/app/evidence/routes-wide-search.md from their quotes.
2026-12-25 06:04 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/routes-wide-search.md` on `claude/app-routes-wide-search` 14d9daa4c, draft PR 867 into `claude/page-native-channels`; reading only, every quote re-fetched.
By their own word, open-source medical viewers (OHIF, DWV, VolView, Stone) run in the phone's browser; OHIF calls iOS's memory reload past ~300 images "a known issue". Picture-heavy apps moved to native screens (Discord over a shared Rust core, Shopify to Swift and Kotlin, both 2026).
Each route not in routes-without-a-link.md has one paragraph and one table line: GeckoView, embedded Chromium, Servo, WPE Android, BrowserEngineKit (EU and Japan terms), TWA, Home Screen web app, Skia, wgpu, Slint, Qt, Godot, Unity, SDL3, Swift on Android, Skip, Lynx, Valdi, Kotlin/Native, server-side rendering.
Three for the owner's look: native screens per platform over our core (N-pl, now the field's answer), Valdi (TypeScript to native views, stable 1.0, a native-view slot for our painter), Skip (SwiftUI on Android, +60 MB).
Fall by a quoted fact: another engine on iOS (not "in-app browsing", EU or Japan only, Japan needs an engine steward); embedded Chromium on Android (none maintained); Unity as a library (full-screen only, 80–180 MB retained); Servo with our page (no WebTransport); server rendering (frames not exact).
Action: no defect or waste found; the next reading (Valdi's and Skip's native GPU view) is CHANNELS-JOINED's to weigh, so no row appended.
Gate --quick stopped at the prerequisite step: the transport WASM is missing and wasm-pack and the wasm32 target are not installed here (not installed, per the procedure). Links are as on base (3 unresolved there), the line doc is 8 040 bytes, and CI did not run.
Owner: whether Valdi or Skip joins the routes compared.
