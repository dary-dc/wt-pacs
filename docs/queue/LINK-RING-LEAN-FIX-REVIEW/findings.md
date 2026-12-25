# LINK-RING-LEAN-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/link-ring-lean` at `fa0e58fd8` (draft PR 910 into
`claude/app-docs-gather`) against `4accf0e18`, the brief, and `docs/queue/LINK-RING-LEAN-REVIEW/findings.md`. 2026-12-25.
Labels: **derived** (read from the code), **rerun** (run here: a Linux cloud container, headless Chromium for the rigs).

## Verdict

Ready to merge: `claude/link-ring-lean`, `fa0e58fd8`. Every finding is closed at its source; no blocker, no major.

## The findings, at their source

* **B1** (*derived*): `MainActivity.server()` returns the transport file's `wt_url` as written; `Carrier.SERVER_HOST` is
  gone; `serve.sh` writes `SERVER_HOST` (127.0.0.1 unless set) into `wt_url` for every link, and `link-ring-lean.yml` sets
  `10.0.2.2`. `git grep 10.0.2.2 -- lab/viewer-shell/android/app/src` finds nothing (the hits left are `h3_switch.sh` and a
  comment in `udp_dropped.sh`, both emulator scripts outside the app).
* **B2** (*derived*, *rerun*): `dispatch` keeps each shared view in `d.held`; the decoder's answer gives back only a
  view it holds (`d.held.delete`); `replace` gives back every view the dead decoder held. The real decoder answers
  `done` and `failed` with `index`, `buffer`, `at` (`decoder.js:69,72`), which the fake decoder now matches. A delta frame
  that fails is given back by its answer, then the frames queued behind it by `replace`.
* **M1** (*derived*): `onDestroy` closes `current`; `current` moved from a local to a field so it can. Each mapping
  is held in `MainActivity.mappings` for the process, and both SAFETY lines (`lib.rs`, `android.rs`) and `Native.kt` say so:
  the option the findings allowed.
* **m1** (*rerun*): `a_reader_stopped_before_telling_the_envelope_whole_gives_its_place_back`.
* **m2** (*rerun*): the contract clause "a frame told whole after the session ended is given back" (`fake-app.ts`).

## Rerun here

| test | `fa0e58fd8` | `4accf0e18`'s code under the new test | the mutant |
| --- | --- | --- | --- |
| carrier `cargo test` | 11/11 | 11/11 (the code was right: m1 is a test that pins it) | `told_whole` above the send: the new test fails |
| dispatch rig, the two new tests | 2/2 | 0/2 (9 of 40 frames: the memory stops) | no give-back in `replace`; not held at `dispatch`; held kept after the answer: 0/2 each |
| dispatch rig, whole (ts) | 283/283 | | |
| contract `transport-app-shared` | 71/71 | 71/71 (`app-session.ts` unchanged: m2 is a test that pins it) | `if (ended) return;`: the new clause fails, 1 of 71 |
| contract, other clients | app-port 74, app-scheme 74, ts 87, ws 72 | | |

The new B2 tests fail on `4accf0e18`'s `downloader.js`; m1's and m2's tests pass there by design, since the code they
pin was already right, and fail on the findings' mutants. `run.mjs` refuses to start without the WASM client
(`wasm-pack` absent, not installed): its guard was lifted in the untracked build output, for the non-WASM clients only.

Setup run 51846979990 at `84ca23c8b` (*read*, one round, Android 16 x86_64 emulator, behaviour only): 12 rows; every
`first` and `again` check received 56, exact 56; `native.link` messages on stock and snapshot-messages, shared on
snapshot-shared; `crossOriginIsolated` false on stock, true on snapshot. The page's correction says the same.

Gate: the product part does not start here (no WASM client); `--parts lab,native` green with 5 named skips
(`gate-lab-native.log`). CI's gate did not run. Scratch merge onto `claude/app-docs-gather`: clean, every line doc within
12 288 bytes (`native.md` 12 283).

Nothing outside the brief changed: 19 files, each one of B1, B2, M1, m1, m2, the page's correction, the line doc, or
the setup run's rows.

## Minor (for the row that gathers them, no fix row)

* **n1** `MainActivity.mappings` keeps a new 16 MiB mapping on every `onPageFinished` (`givePort`) for the process's life.
  The lab shell loads one page per activity and handles rotation itself (`configChanges`), so this costs nothing in its runs
  (*derived*). A product shell that reloads the page would want the ring freed after its last session (the findings' first
  option for M1).

## In plain words

The fixes do what the review asked. The app now dials the server named in its settings file, so a phone can reach a
real server. A decoder that crashes or stalls now hands back the shared memory it held, so the viewer no longer
freezes. Two new tests pin the order of steps that was already right. Each new test was broken on purpose and failed.
The branch is ready to merge; nothing was merged here.
