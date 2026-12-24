# VISIT-RECORDS-MACOS-BUILD-REVIEW: findings (2026-12-24)

Blind review of `claude/visit-records-switches` `7a282b7b8..58bc4e0bd` (PR 798) against the VISIT-RECORDS-MACOS-BUILD brief.
Fixtures: a cloud container (Python, Node), with no macOS compiler, no WASM build and no browser. GitHub's macOS runner is read for the build. Nothing was timed.

## Checked (measured unless marked)

* **Scope.** The net diff is the one stale swap removed from `lab/safari-session/macos_build.py` (3 lines) and the paragraph in `docs/transport/evidence/safari-session.md` §The server on macOS (+3/−1).
  `docs/lines/client.md` was edited at `5beca62fa` and restored at `58bc4e0bd`, so it shows no net change. Nothing else changed.
* **The script on the tip.** It exits 0 with "3 Linux-only calls replaced". `git diff --stat` shows only `frame_store.rs` (preadv2, posix_fadvise) and `websocket.rs:89` (`set_tcp_user_timeout`) changed.
* **Mutants (script).** With the stale `tcp_user_timeout()` swap restored, it exits 1 (the B1 message). With the kept swap's target altered in `websocket.rs`, it exits 1. Both mutants were killed.
* **Mutants (798's code).** The fix row's `mutants.py` was rerun on the tip: 8/8 were killed. The four suites are green before the mutants run.
* **Page sentence.** It is checked against `websocket.rs` on the tip. The call is on the WebSocket listener (line 89), and `USER_TIMEOUT` is that path's dead-peer bound (line 44's comment). The page's "the rows here ride WebTransport" is the page's existing scope, so the sentence is true as written.
* **CI read.** `breaks-across-drops` run 51570932729 at `5beca62fa` (macOS runner) completed every step green. That includes "The server and the packer, built for macOS", which runs the script and then `cargo build --release --no-default-features -p series-server`.
  `58bc4e0bd` changes only the line doc. Its build step is byte-identical to `breaks-pair-drop`'s (diffed), so the brief's check holds through the workflow that the push did trigger. This is behaviour only, and no row is quoted.
  `gate` run 51571582569 on `claude/release-g6-left-out-798` at `58bc4e0bd` is green (gate (product), parts, deploy).
* **Scratch merge** of `58bc4e0bd` into `claude/release-v0` at `8d8f81d40` (`--no-ff`) is clean. Every line doc is within 12 288 bytes, and the script exits 0 on the merged tree (3 replaced).
* **Simpler form.** None was found: the change drops a swap that has no target and adds no flag.

## Blockers

None.

## Nits (no fix row)

* n1: `breaks-pair-drop.yml`'s `paths:` leave out `lab/safari-session/macos_build.py`, so a change to the script does not re-run that workflow's build. Theory: harmless while `breaks-across-drops` lists it and shares the step. The fix row reported this as it was.

ready to merge: claude/visit-records-switches, 58bc4e0bd
