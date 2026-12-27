state: done
started: 2026-12-27 02:52 UTC
heartbeat: 2026-12-27 03:02 UTC
by: YQPyMoKN
outputs: ready to merge: claude/native-redial-owed 6f9a2ee8ea (PR 1042); fix rows WINDOW-REDIAL-ASKS-OWED, -REVIEW

## Plan

Reviews PR 1042 (`claude/native-redial-owed` 6f9a2ee8ea) blind, against the FIX brief and §Reviews; writes no product code.
1. Read `sessions`' owed want against `download` and `Asking`: delivered = `Done` (after the view's send), the running session untold, a view change replacing the owed want whole; look for a lost frame (an owed frame dropped by a race) and a duplicate left (a frame at a decoder when the session ends).
2. Build the decoders (`ingest/tools.sh`) in scratch; run `view::` tests on the fix, 3 runs; the new test on the release tip `2c2fc1849` (expect fail); the mutant (no `retain`) redone (expect fail).
3. A new want after a redial: the test's last step covers one frame; add a scratch mutant that drops the view's change (owed never replaced) and check the test fails.
4. Recompute the counted table from `redial-asks-owed.txt`; check nothing outside the brief changed (diff stat), the stand-in's removal claim, comment budget, gate `--quick` on the branch.
5. Look for the simpler form. Verdict: "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-27 02:59 UTC: 03:20 UTC: claims rerun: view:: 11/11 x3 on the fix; new test fails on tip 2c2fc1849 3/3 and on the no-retain mutant 3/3; a mutant dropping the view's change fails it 3/3. Found: the window's redialling re-asks the whole last want each idle timeout (scratch test, 14 deliveries of 2 frames in 2.1 s); design.md now claims otherwise. Next: gate --quick, verdict, fix row.
2026-12-27 02:55 UTC: 02:59 UTC: plan pushed; decoders built in scratch (INGEST_BUILD=/tmp/claude-0/-home-user-wt-pacs/e61682e7-2eb9-5c34-8d43-3aeac81a137d/scratchpad/ingest-build, meson in a scratch venv). Next: cargo test -p native-client --features decode -- view:: on the fix, the tip, the mutants.
2026-12-27 02:52 UTC: claimed. Next: the brief.

## Result

Ready to merge: `claude/native-redial-owed`, `6f9a2ee8ea` (PR 1042). The window's `redialling` has the same defect: WINDOW-REDIAL-ASKS-OWED and its review appended.
Read (*theory*): `sessions` keeps the view's want less each frame `Done` under it, unannounced to the running session, replaced whole by a new want; `download` and `Asking` unchanged; the view's drop still ends it. No lost frame found short of the view re-wanting a frame within the microseconds between its receipt and its `Done`; a frame still at a decoder when a session ends is asked again (the test pins this; bounded by the jobs queue and the decoders).
Rerun (*measured*, one cloud container, `view.rs`'s 4-frame synthetic series, server idle timeout 300 ms, decoders built by `ingest/tools.sh` in scratch): `view::` 11/11 three times on the fix; the new test fails on the tip `2c2fc1849` 3/3 (frame 0 asked again) and on the mutant without the `retain` 3/3; a new mutant that drops the view's change fails it 3/3 at "a new want's frame was not asked", so a new want after a redial still asks what it names. A mutant announcing the owed change to the running session passes: equivalent here, not a defect.
Counted table recomputed from `redial-asks-owed.txt`: 456 330 / 152 110 = 3.00× (a, 3 sessions), 152 110 / 152 110 = 1.00× (b), arms a b b a b a a b as stated. Minor: "seven idle timeouts" in the page should read three sessions in 2.1 s (each cycle is the idle timeout plus the 500 ms retry).
Found (*measured*, behaviour, scratch test): `redialling` with no cache and a want of 2 frames set once, as `window.rs` sets it: 14 deliveries in 2.1 s. Minor tied to it: PR 1042's design line names `redialling` under "asks only that", true once the fix row lands.
Gate: `--quick --parts lab,native` green here (log on the ledger); product part not run here (no wasm32 target, no wasm-pack); CI on `6f9a2ee8ea`: gate (product, lab, native), deploy, parts all success. Merges cleanly onto `claude/release-v0` `2c2fc1849`. Comment budget ok. Nothing outside the brief changed; the trial core's stand-in lives on PR 1011's branch only.
For the owner: the fix is right — a phone app's downloader now asks a new connection only for images it has not yet handed on, and a test proves it (it fails on the old code and on two deliberately broken versions). The desktop window uses a second, older downloader that still re-downloads everything it asked for each time an idle connection is replaced (or re-decodes it from disk with a cache); a fix row for it is queued.
