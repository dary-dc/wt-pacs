state: done
started: 2026-12-25 14:49 UTC
heartbeat: 2026-12-25 14:58 UTC
by: p7Jcq2tU
outputs: claude/features-native-routes, dfe0cfb66, PR 888

## Plan

Decides nothing by itself: the owner's table of which product feature each route with our own transport gives, and at what cost to reach today's viewer.
1. Rows: the brief's 19 features we have (read from `client/viewer`, `client/view`, the release's tip) and 10 we want; columns A, B, C-Swift/Kotlin, C-Compose, C-RN, C-Flutter, C-Rust, C-Valdi, iPhone and Android apart where they differ.
2. Sources, read not run: `client/native` (what our Rust has, each claim with a file), PLAN-PARITY-RUST (`claude/plan-parity-rust`), the trials' evidence under `docs/native/evidence/` and `docs/app/evidence/`, `features-by-route.md` for the web engine's side.
3. Each cell one of five marks (works today: trial/file; our Rust has it; to write: lines, from what; needs the platform: named; not possible: source). Estimates labelled *theory* with what they are counted from.
4. Close: per route the sum of lines to write to equal today's viewer; the wants only some routes give.
5. Checked by: every "our Rust has it" cell names a file and symbol; every "works today" names a trial page; a sample of 10 re-opened before ending.
One evidence page `docs/app/evidence/features-native-routes.md` on `claude/features-native-routes`; `docs/app/README.md` gets its one line; draft PR into `claude/app-features-by-route`.

## Resume

2026-12-25 14:53 UTC: 15:25 sources read (release 851d5130c, client/native, plan-parity, swift-app unreviewed, trials on claude/app-docs-gather 71a22ae33). Next: write docs/app/evidence/features-native-routes.md, push, PR into claude/app-features-by-route
2026-12-25 14:51 UTC: 15:05 plan pushed; reading sources (release tip, client/native, plan-parity, app evidence on claude/app-docs-gather). Next: write docs/app/evidence/features-native-routes.md on claude/features-native-routes
2026-12-25 14:49 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/features-native-routes.md` on `claude/features-native-routes` dfe0cfb66, draft PR 888 into `claude/app-features-by-route`. Read, not run.
Table: 19 features at the release's tip (851d5130c) and 10 wanted, against A, B, Cn (Kotlin/Swift), Cc, Cr, Cf, Cu, Cv. Each cell is works today (trial named), ours has it (file named), to write (lines, from what), the platform (named) or not possible (source).
Shared by every route (theory): naming the series on the raw connection (~30 lines), retrying past one failed dial (~8 lines, fix row queued), and hearing the network change (tens of lines per system).
To equal today's viewer (estimates, theory): A ~500-700 lines (the part and its carrier); B ~340 Rust plus each control as a message; C ~530 Rust (~380 where the browser's planner runs: RN, Valdi in theory), plus ~860 lines' worth of controls once per toolkit, twice for Kotlin+Swift.
Only some routes give: a threaded decoder on the iPhone (not A: the app-scheme page is never isolated), the cache below iOS 26 (not A), memory signals (only B and C directly). The network wants are the same work in every route.
Fixtures: the trials' one 56-frame HTJ2K series, emulators and simulators only. No phone, no AV1 series, no native gesture. The Swift trial (1c84df7b6) is unreviewed.
Gate: --quick --no-browser stops at prerequisites (no WASM build). Repo steps run by hand: comment budget and line-doc size green; links show the 3 unresolved from the base; the personal-path flag is a committed log this change does not touch. CI did not run.
No fix row: the two defects the page rests on already have their actions.
For the owner: whichever route you pick, our Rust does the networking, so the features we want on the network side cost the same in all of them. The routes differ in the screens. Keeping our page as the thing that draws keeps today's viewer whole, and the iPhone's decoding stays on one thread. Dropping the page means rewriting about thirteen controls in the new toolkit, twice if Kotlin and Swift.
