state: done
started: 2026-12-26 23:52 UTC
heartbeat: 2026-12-27 00:17 UTC
by: LA4QZXSN
outputs: claude/native-redial-owed 6f9a2ee8ea, PR 1042

## Resume

2026-12-27 00:14 UTC: Gate's product part cannot run here (client/transport/wasm/pkg not built: wasm-pack and the wasm32 target not in the container, not installed by rule); running scripts/gate.sh --quick --parts lab,native with INGEST_BUILD at the scratch decoders. Comment budget ok. Next: gate log to ledger, draft PR, done.
2026-12-27 00:03 UTC: 6f9a2ee8ea: fix, test, count (tip 3.00x, fix 1.00x), docs pushed. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/NATIVE-REDIAL-ASKS-OWED-FIX/gate.log, the line-doc size check on a scratch merge, draft PR into claude/release-v0, done.
2026-12-27 00:01 UTC: Fix and test pass locally (decoders built in scratch); test fails on the release tip and on the mutant (retain removed), 4/4 each. Protocol, before the counted run: a scratch test (not committed) on view.rs's synthetic 56-frame series, server idle timeout 300 ms, want 0..56 set once and never resent (the page store's contract), every job answered Done at once; count frame bytes reaching the decoders over 2.1 s (7 idle timeouts) per byte needed; arms tip (a) and fix (b), order a b b a b a a b, 8 runs. Predicts a about 1 + one whole fill per redial, b exactly 1.00x; b above 1.00x refutes the fix.
2026-12-26 23:56 UTC: 17de4d5c40 on claude/native-redial-owed: sessions keeps an owed want less delivered frames; test a_redial_asks_none_of_the_frames_delivered added, not yet run (needs ingest/tools.sh's decoders). Next: build decoders (pip meson), run cargo test -p native-client --features decode -- view::, mutate, gate, PR.
2026-12-26 23:52 UTC: claimed. Next: the brief.

## Result

Done: `client/native::view::sessions` gives a redialled session the view's want less the frames delivered under it (`claude/native-redial-owed` 6f9a2ee8ea, draft PR 1042 into `claude/release-v0`). `download`, `Asking` and the views unchanged; `lab/rn-app/core` gets it through `sessions`.
Test `view::tests::a_redial_asks_none_of_the_frames_delivered` (*measured*): fails on the release tip `2c2fc1849` and on a mutant that never removes a delivered frame, 4/4 each; passes 5/5 on the fix; the view's other tests unchanged and green.
Counted (*measured*; synthetic 56-frame series, 152 110 frame bytes, server idle timeout 300 ms, loopback in one container, want set once, jobs answered at once without decode, 2.1 s; a b b a b a a b): frame bytes delivered per byte needed 3.00x on the tip (all 4), 1.00x on the fix (all 4); sessions 3 vs 1. Payload bytes, not the wire's; the tip's ratio grows one fill per idle timeout. Rows and page: `docs/native/evidence/idle-session-redial.md` §A redial asks only what is owed.
Gate: `--quick --parts lab,native` green (log on the ledger); product part not run here (WASM client unbuilt: wasm-pack and wasm32 absent, not installed by rule); CI did not run. meson was pip-installed to build ingest/tools.sh's decoders for the direct test runs.
Not done here: the trial core's stand-in (`lab/shells/react-native-page/core/rust`) lives on PR 1011's branch, not on the release: it is removed there once this lands. Also seen: `tests/exit.rs` fails under `--features decode` on the tip too (SIZ marker on `us_cine_smoke`); no gate step runs it so, nothing the reader pays: no fix row.
For the owner: when a quiet connection was replaced, the new one asked the server again for every image wanted at the start, even those already in hand, so a 56-image series came 3 to 4 times. The downloader now remembers what it handed on and asks a new connection only for the rest; once all is in it does not reconnect. On the test series: 3.00x the bytes needed before, 1.00x after.
