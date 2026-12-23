# APP-TRIAL-FLUTTER-REVIEW: findings

Blind review, 2026-12-23, of draft PR 738, `claude/app-trial-flutter` at `52a8e62e1` (from `claude/release-v0`
`d38be878b`, still that branch's tip), against APP-TRIAL-FLUTTER's brief and plan and §Reviews of
`docs/queue-measure-2026-12-22.md`. This session wrote none of the work. Fixtures: the CI run's own artifacts
(`flutter-app-android`, `flutter-app-ios`, `demo-series` of run 51316723093), this container (x86_64 Linux, Node 22,
no wasm32 target, no `cargo audit`). Nothing here runs on a phone, an emulator or the lab host.

## What holds

* **The page before the rows** (*measured*, git): the protocol `844e3ce8c` (08:38 UTC) precedes the counted run
  51316723093 (created 11:06 UTC, at `c7d9e17a8`). `git diff 844e3ce8c 52a8e62e1` on the page touches only §Results
  ("Not yet run." replaced) and §For the owner; nothing above Results changed. `lab/` is unchanged between `c7d9e17a8`
  and `52a8e62e1`. The protocol and the code share a commit time; the earlier runs are named as build fixes, not counted.
* **The rows are the run's** (*measured*): the 13 committed files under `run-51316723093-c7d9e17a8/` are byte-identical
  to the artifacts; every SHA-256 of `sums.txt` (24 Android, 12 iOS) matches the artifacts' `.rgba` and `.samples`.
  `verdict.mjs` rerun on the artifacts gives the committed `verdict.jsonl` exactly, both systems, exit 0.
* **The paints recomputed** (*measured*, [`recompute.mjs`](recompute.mjs)): the product's WASM HTJ2K decoder
  (`client/decode`) on the run's `dbts_a1.sbnd` gives frames 0, 28 and 38 their metadata digests; each kept `.samples`
  equals the product's decoding byte for byte; each row's display equals `controller.js` `display`'s rule on the
  product's decoding (the frame's range, slope 1, intercept 0, no window in the metadata); each kept `.rgba` equals
  `client/paint/reference.js` on it, 0 bytes differ, 18 of 18 (6 visits × 3).
* **The numbers of the page** recomputed from the rows: fill 5 541–10 114 ms; first paint 975–1 630 ms, later paints
  65–283 ms; every paint `main` true, every present on `main`; dials open/network/network in each change visit, `ended`,
  `missing` and `errors` empty in all six; dpr 2.625 and 3.0, the view at (0, 300), 960 × 960. Lines by `wc -l` as the
  page says (shared 899, Android 89, iOS 91; scripts 255); `client/native`'s `Store` is `view.rs` 240–283.
* **Sources** (*source*): Flutter 3.50.4's release lists give the two pinned SHA-256s (`flutter_linux_3.50.4-stable.tar.xz`,
  `flutter_macos_arm64_3.50.4-stable.zip`), stable, 2026-12-21, Dart 3.14.4. `FlutterDartProject.mm` at tag 3.50.4,
  line 233: `<< "FLTEnableMergedPlatformUIThread=false is no longer allowed.";`, as F7 quotes.
* **Nothing outside the brief**: no change under `client/`, `server/`, `ingest/`, root `Cargo.lock`/`Cargo.toml` or an
  existing workflow. `flutter-app.yml`: push to its branch only, `docs/**` ignored, `permissions: contents: read`, no
  secret, every action pinned by commit.
* **On the branch merged onto `claude/release-v0`** (scratch tree, `--no-ff`, no conflict): `lab_lock_follows_root()`
  empty (the drift React Native's review found is absent); `cargo metadata --locked` in `lab/` clean; the gate's lab step
  (`cargo test --locked -p window-harness -p disk-access-bench -p telemetry-bench -p container-bench -p metadata-store`)
  green with the new member; comment budget ok; line docs within 12 288 bytes (`native.md` 9 483); links: the same three
  unresolved as on `claude/release-v0` alone, none new; no personal path.
* **The simpler form**: hand-written `dart:ffi` over six JSON calls, no generator, no plugin; the plan reused, not
  written. A simpler path for the picture (Rust painting the platform surface in place) is named by the page as untried.

## Mutants of the verdict ([`mutants.sh`](mutants.sh), on a copy of Android 1-change)

8 of 11 killed: a byte of `first`, `jump`, `scroll` `.rgba`; a sample of `first.samples`; frame 0 shown inexact; the
fill one short; the jump at the wrong frame; the scroll's last frame inexact. Survived: the screenshot removed, a frame
listed missing, an error logged (m1).

## Findings

No blocker, no major.

* **m1. `verdict.mjs`'s `pass` leaves out three of the page's conditions.** `pass` is first ∧ fill ∧ jump ∧ scroll; the
  screen (F6), `missing` and `errors` are reported beside it but a row with no screenshot, a missing frame or a logged
  error still says `pass: true` (the three surviving mutants). In this run all three are clean in every row, so no
  number of the page moves; inherited from React Native's `verdict.mjs`. Fold them into `pass`.
* **m2. "served by the new session" is not in the rows.** §Results, 1-change: "the asks were owed across the re-dial
  and served by the new session"; the same paragraph says "Rust records nothing per session, so which session carried
  which frame is not in the rows". In `core/src/lib.rs` `sessions` the old downloader is aborted 2 s after the system's
  word (≈ 4 835 ms in 1-change), whatever the new dial does, and the server keeps `quic.migration(true)`
  (`server/src/transport/server.rs`), so the old session may have carried frames by a passive migration until then
  (*theory*). Say "owed across the re-dial; which session served them is not recorded".
* **m3. The comment over the abort states what the code does not keep.** `lib.rs`: "The old downloader runs until the
  new session is up, then stops" over a fixed `sleep(2 s)` then `abort()`; the doc line above says
  "make-before-break". A dial slower than 2 s is break-before-make. Here the dial took ~1.0 s (both change visits), so
  nothing measured moves; inherited from React Native's `lib.rs` line 224.
* **m4. The line doc holds results.** `docs/lines/native.md`'s new entry ("every frame, paint and screen exact …, the
  paint runs on the main thread") is a result; `CLAUDE.md` §Docs: a line doc is "the work only … No design, no results".
* **n1.** `docs/native/design.md` Open 1 still says of option C "no candidate built"; this trial and React Native's build
  the native core under an app (emulated change, behaviour only). For whichever row compares the trials.

No fix row: m1 to m4 are wording or a check of the lab's own verdict, nothing a reader, the server or the network
pays for (the file's rule on a problem found); none moves a number. They wait for the row that gathers minors.

## Not run here

`scripts/gate.sh --quick` stops at its prerequisites: `client/transport/wasm/pkg/transport_wasm_bg.wasm` is missing and
building it needs a wasm32 target and `wasm-pack` this container lacks (installing them is not a reviewer's to do);
log: [`gate.log`](gate.log). `cargo audit` absent, so the dependency audit of the new `lab/Cargo.lock` entries is not
run; its drift half is (above). No CI gate run exists for this branch: CI's whole gate is read on the merge.

ready to merge: claude/app-trial-flutter, 52a8e62e1
