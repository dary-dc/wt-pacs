# APP-TRIAL-REACT-NATIVE-FIX-REVIEW: PR 720, `claude/app-trial-react-native` at `c53d696d6`

Blind (by `Zv1tRNoc`; the fix was `yQ7bCLUk`, the trial `13fSgzSa`, its review `ZeNrDAGE`), 2026-12-23, by §Reviews
of `docs/queue-measure-2026-12-22.md` and the brief: the fix commits `8aa4761c7`, `612e43a35`, `0bab35b0b`, `c53d696d6`
read against `docs/queue/APP-TRIAL-REACT-NATIVE-REVIEW/findings.md`.

## B1: closed

On a scratch merge of `c53d696d6` onto `claude/release-v0` at `d38be878b` (merge `fce9e3153`, no conflict),
`scripts/dep_audit.py`'s `lab_lock_follows_root()` prints:

```
[]
```

With `e6a551666`'s `lab/Cargo.lock` put back on the same tree it returns 26, `indexmap` 2.15.0, `jni` 0.21.1, `naga`
30.0.2 and `wgpu` 30.0.2 among them: the check sees the drift and the fix removes it. Between the two lab locks 29
entries go and 22 come, every one that comes at a version the root lock holds; the only lab-only crate gone is
`cesu8` 1.1.0 (jni 0.21's). The root `Cargo.lock` is untouched. `cargo metadata --locked` in `lab/` resolves.
`android.rs` on jni 0.22's `EnvUnowned`/`with_env`, every entry point through one `answer` that resolves errors as a
Java `RuntimeException`; the Android job of run 51272740727 built it and its four visits passed, which is the check
that counts (a host-side `cargo check` of `rn-app-core` here stops at `client/native`'s `build.rs`: no
`ingest/.build/payload/libdecode.so`, a docker build this container does not run).

## The repeated run, read and recomputed (*measured*)

CI run 51272740727 at `612e43a35`, created 07:08:00 UTC, success, three jobs green. Its artifacts `rn-app-android`,
`rn-app-ios` and `demo-series`, downloaded by `gh api`:

* The 13 files committed under `run-51272740727-612e43a35/` are byte-identical to the artifacts' (`cmp`), and
  `ios/Podfile.lock` committed in `c53d696d6` is the artifact's.
* `sums.txt` holds: 24 Android and 12 iOS SHA-256 lines, each matching its file (`sha256sum -c`, the `out/` prefix removed).
* All 18 kept `.samples` (3 per visit, 6 visits) hash by XXH3-64 (`xxhash-rust` 0.8.19, `xxh3.rs` beside this file) to
  the ingest's digests of frames 0, 28 and 38 in `dbts_a1.metadata.json`: the kept samples are the source's frames.
* All 18 kept `.rgba` equal `client/paint/reference.js`'s `paintReference` of their samples with the display and side
  the visit's rows hold: **0 of 3 686 400 bytes differ** in each (`paints.mjs` beside this file). Each frame's paint is
  one image on both systems (SHA-1 `d59f4d51ea10`, `d9ec37c45f0f`, `bab4423cb24e`). Mutant: one bit of Android
  1-plain `jump.rgba` flipped, 1 byte reported.
* `verdict.jsonl`: 6 of 6 `pass`; first, jump, scroll and screen `worst 0, count 0`; `errors` and `ended` empty;
  `missing` the same two globals; `collectThread` `net` in every visit; the change visits 3 dials and 2 network events.
* The page's rerun table recomputes from `change.json`: 1-change word 1 971, asks (`go` − `open`) 2 161, new session
  2 973; 2-change 1 620, 1 966, 1 622; the second change at 26 352 and 26 049; the emulator's 37.3.10.0 (build
  16970787) and image `BE2A.250530.026.F3` in `device.txt`.
* Line counts at `612e43a35`: `App.js` 149, `metro.config.js` 17, `android.rs` 80, the four Kotlin files 153 (the
  template's two 48), the runner's scripts and verdict 253, `rn-app.yml` 212: as the page says.

## M1 and the minors: as the findings asked

M1 by wording (allowed by the fix's brief): R5, the plain words and the verdict's scope now say the second change
carries no frame and only its re-dial is shown. m1 per visit with the "owed across the re-dial / after it" split and
"which session carried which frame is not in the rows". m2 the field renamed `collectThread` in `App.js` and
`verdict.mjs`, the page saying which thread it is. m3 the `.rgba`/`.samples` uploaded with SHA-256. m4 Xcode 16.4
chosen, the emulator's version recorded, `Podfile.lock` kept; the page says what stays unpinned. n1 the counts named,
n2 the comment's clause dropped, n3 `|| true` said.

**Nothing else changed.** Against `e6a551666`: `.github/workflows/rn-app.yml`, `lab/Cargo.lock`, `lab/rn-app/` (`App.js`,
`verdict.mjs`, `.gitignore`, `core/Cargo.toml`, `core/src/android.rs`, `ios/Podfile.lock`), the page, the rerun's rows
and `docs/lines/native.md`; nothing in `client/`, `server/`, `ingest/`, `common/`, the root lock or another workflow.

## Minors (wording; none blocks, for the row that gathers minors)

* **m1. The clock bound is not what the rows show.** The rerun section says the app's and Rust's origins "differ by
  under 0.25 s (Rust's open dial at 32–230 ms)". The dial's time is on Rust's clock from its own `started`; it bounds
  nothing between the app's `open` step and `started`. Rust's origin is after the app's (`step("open")` precedes
  `Core.open`, which sets `started`), so a Rust time reads at least that late on the app's clock; the rows bound the gap
  only by the first paint (under ~0.8 s). The claims that need a bound: 2-change "asks after the session" (a 344 ms
  margin) and the first section's "asks after the system's word" (113 ms, 164 ms; 190 ms in the rerun). Wi-Fi going
  before the asks holds regardless: the asks follow the runner's `go`. Say the gap is not recorded, or record
  `started` on the app's clock.
* **m2. The gate's own run is still owed.** `scripts/gate.sh --quick` on the merged tree stops at its prerequisites
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; log beside this file); the steps the branch can move
  were run one by one: comment budget ok, line docs within 12 288 bytes (`native.md` 9 648), no personal path, links 3
  unresolved as on the base, the drift check above. `cargo audit` is not installed here, so `dep_audit.py`'s audit
  itself was not run; CI's gate runs it on the push to `claude/release-v0`.

## The tip's run (not counted)

Run 51277170714 at `c53d696d6` (the committed `Podfile.lock`), still running when the fix ended: three jobs green,
6 of 6 visits `pass`, every check `worst 0, count 0`, and its `sums.txt` the same 36 SHA-256 as the rerun's on both
systems.

## Verdict

No blocker. This review added one commit, `1b0dc4e8e`, to `docs/lines/native.md` only (the line's status).
**Ready to merge: `claude/app-trial-react-native`, `1b0dc4e8e`** (reviewed through `c53d696d6`).
