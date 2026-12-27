state: started
started: 2026-12-26 23:52 UTC
heartbeat: 2026-12-27 00:01 UTC
by: LA4QZXSN
outputs: claude/native-redial-owed 17de4d5c40

## Resume

2026-12-27 00:01 UTC: Fix and test pass locally (decoders built in scratch); test fails on the release tip and on the mutant (retain removed), 4/4 each. Protocol, before the counted run: a scratch test (not committed) on view.rs's synthetic 56-frame series, server idle timeout 300 ms, want 0..56 set once and never resent (the page store's contract), every job answered Done at once; count frame bytes reaching the decoders over 2.1 s (7 idle timeouts) per byte needed; arms tip (a) and fix (b), order a b b a b a a b, 8 runs. Predicts a about 1 + one whole fill per redial, b exactly 1.00x; b above 1.00x refutes the fix.
2026-12-26 23:56 UTC: 17de4d5c40 on claude/native-redial-owed: sessions keeps an owed want less delivered frames; test a_redial_asks_none_of_the_frames_delivered added, not yet run (needs ingest/tools.sh's decoders). Next: build decoders (pip meson), run cargo test -p native-client --features decode -- view::, mutate, gate, PR.
2026-12-26 23:52 UTC: claimed. Next: the brief.

## Result
