state: started
started: 2026-12-01 22:46 UTC
heartbeat: 2026-12-01 22:59 UTC
by: Gq1MKM9t
outputs: (pending) claude/simplify-build-settings, a draft PR into claude/eval-release
## Resume
Branch claude/simplify-build-settings from claude/eval-release 014822c5e. Pushed: 3d9e25c4e (C3, C4), 9cc11ddfe (C5;
the rig's openingAsk default dropped; adopt() now watches a fill riding a re-dial, a gap the default hid), a07b0fec5
(refuseWebCodecs kept: README.md Demo's fallback check uses it, which the audit missed). Node tests and the four browser
rigs green; every new or changed test mutated and killed. Next: timed cells with client/viewer/check.mjs on a 200-frame
series (fill page/worker, on demand), ABBA against a parent worktree at 014822c5e (/home/user/parent, vendor and wasm
pkg copied in; CARGO_TARGET_DIR=/home/user/target); then docs (client/README.md, ARCHITECTURE.md, client/design.md,
defaults.md, WIRE.md, CLIENTS.md, asking-policy.md, glossary, decode/av1 READMEs, lines/client.md), gate, draft PR.
Setup in a fresh container: rustup target add wasm32-unknown-unknown; cargo install wasm-pack --version 0.15.0 --locked;
bash client/transport/wasm/build.sh; bash client/decode/wasm/fetch_openjph.sh; bash client/decode/wasm/fetch_xxh3.sh.
