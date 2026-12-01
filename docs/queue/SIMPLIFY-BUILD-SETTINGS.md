state: started
started: 2026-12-01 22:46 UTC
heartbeat: 2026-12-01 22:50 UTC
by: Gq1MKM9t
outputs: (pending) claude/simplify-build-settings, a draft PR into claude/eval-release
## Resume
Branch claude/simplify-build-settings from claude/eval-release 014822c5e. Pushed 3d9e25c4e: C3 and C4 in downloader.js
and the view (waitAhead, span, holdEveryOther, refill, openingAsk, wireBuffers), node tests green, lab/viewer/levers.js
refuses the removed names. Next: C5 in client/decode (refusedDeep, mixed, refuseWebCodecs, the layer preview; contract
dispatch-rig.ts's openingAsk default and scalable clauses), mutate each test, run_browser.sh, then timed cells
(fill and jump, interleaved against 014822c5e), docs (client/design.md, client/README.md), gate, draft PR.
Setup in a fresh container: rustup target add wasm32-unknown-unknown; cargo install wasm-pack --version 0.15.0 --locked;
bash client/transport/wasm/build.sh; bash client/decode/wasm/fetch_openjph.sh; bash client/decode/wasm/fetch_xxh3.sh.
