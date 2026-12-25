# SIMPLIFY-NOW-REST-REVIEW: findings on PR 895

Blind review (this session wrote none of the work) of `claude/simplify-now` `32f265844` (PR 895, draft into
`claude/release-v0`), the first-parent commits from `41a9c39d9` (SIMPLIFY-NOW-REVIEW's commit). `claude/release-v0`
`9c7399ff8` and `claude/uncalled-code` `1fd30a51b` (PR 894) are merged in, so the scratch merge onto the target is the
tip itself. 2026-12-25.

## The brief's checks

* **`--hold-sessions` is in the tree and its test runs.** The 18 lines that name it at `e20ce657d^` are all back
  (field, warning, `hold_session`, the accept-loop branch, `a_held_dial_neither_connects_nor_fails`, both parse tests,
  the absence check's pattern, `Cargo.toml`, `server/README.md`, both bench patches, `docs/ARCHITECTURE.md`); one moved
  from a local to the struct the tip's `server.rs` holds. `cargo test --features lab-levers`: 205 passed. Mutants, each
  seen to fail: the accept loop's `if hold` made false; `hold_session` dropping the request instead of pending
  (both fail `a_held_dial_neither_connects_nor_fails`); the flag renamed (fails
  `every_lab_lever_parses_under_its_feature`). `--fill-resumes-after-asks` has no name left in `server/`, `client/`,
  `lab/`, `scripts/`, `.github/`.
* **B2 closed.** `aRecycleAsksOnlyWhatIsOwed` runs with and without asks. `recycle()`'s `issueFill()` dropped: fails
  ("asks : … fills "), as the brief asked; `reaskOwed()` dropped: fails too. `docs/ARCHITECTURE.md` §Recycling before
  the stall corrected in place, the earlier text named.
* **m1 closed.** `docs/defaults.md` names `server.rs:421`, the `parse_opening_ask` line at the tip.
* **m2 closed.** The fod test reads `/?ask=fill:1-2&ask=fill:5-6` as `1-2`; `find_map` replaced by the last match:
  fails `an_opening_ask_reads_back_as_written`.

## The rest of the brief, redone

* Item 5 (`posted`, `tick`): `Cine.run()` dropped from the worker's `play` fails `view-worker.test.mjs` ("the cine
  painted frame 0"); `run()` ticking a period early fails `clock.test.mjs`. No reader of the log's `vsync` field left.
* Item 20 (`readMin`, `startOnNeed`): the decoder pool started at one fails `downloader.test.mjs` (three checks).
* Step (4), `arrived`'s `wanted.delete`: dropped, the suite crashes at `aFrozenPageKeepsItsDecoder` before reaching
  the new test; run alone (a copy keeping only it, deleted after), `aLandedFrameIsNotAskedAgain` fails ("asks
  1,3,5,7,8,9"). The claim holds.
* Items 21 and 23 are removals with no new test; no reader of a session's `stats().inFlight` (the harness's is the
  consumer's own) and no sender of the start option `decodeFirst` (`View.dial` sends `want` alone) at the tip.
* The two merges' resolutions read with `--remerge-diff`: each keeps the side the brief asks for; the dropped
  `no_transport_flag_parses_to_the_default_tuning` is PR 894's move (`12dbeed1a`, to `tuning.rs`), reviewed there.
  Every file of the PR's diff is touched by a non-merge commit.

## Rerun (cloud container, Linux x86-64; behaviour only, no time quoted)

The gate's single-line steps outside the browser and ingest blocks, 134 of them, one at a time: 118 green, among them
the comment budget, the line-doc size (within 12 288), the TS bundle at its pin, `ts/test/run.mjs`, both telemetry
tests, `downloader.test.mjs`, `consumer.test.mjs`, every `client/view` and `client/viewer` unit test, the four `tsc`
checks, the server's default and `lab-levers` tests, the lab's node tests. Red for this container only: no wasm32
target or `wasm-pack` (the contract, the wire rig, the worker-safe and telemetry-absent checks), no `xxhash`,
`pydicom`, `ip`, `cargo-audit`, Vulkan or the native build's input; `check_links.py`'s three unresolved are two queue
records it checks against git history, and this clone is shallow. Not run: the browser rigs, the decoders' rebuild,
the lab scripts the gate does not run. **CI on `32f265844`: green**, run 51825446568 (gate product, lab, native,
deploy, parts, gate-passed), read by `gh api`.

## Minors (none blocks)

* **m1. A user the author's search missed.** `client/transport/ts/app-session.ts` on the app line's trials
  (`claude/app-trial-no-socket` PR 735, `claude/app-trial-named-buffer` PR 764, `claude/app-trial-paint-under-page`
  PR 776, `claude/web-view-own-transport` PR 754, and `claude/link-iphone-lean`) calls
  `super({ ...options, readMin: undefined })`, copied from `ws-session.ts`. Once they meet PR 895 that is an excess
  property: TS2353, seen on a minimal file here (*measured*, the trials themselves not type-checked against 895).
  The fix is theirs, one line each (`super(options)`), when they next take `claude/release-v0`; nothing in 895 changes.
* **m2. A port race, not this PR's.** `quic_and_the_websocket_present_one_certificate` failed once in three default
  runs, under the gate's other steps: the WebSocket's TCP bind on the QUIC port's number found it taken (os error 98).
  The test and the bind are unchanged by 895. A test-only flake: it costs a rerun, not a reader, so no fix row here.
