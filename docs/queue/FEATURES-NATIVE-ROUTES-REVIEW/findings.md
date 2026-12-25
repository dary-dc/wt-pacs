# FEATURES-NATIVE-ROUTES-REVIEW: findings

*2026-12-25, a blind review (this session wrote none of the work).* Reviewed: `docs/app/evidence/features-native-routes.md`
on `claude/features-native-routes` `dfe0cfb66` (PR 888, into `claude/app-features-by-route`), against its brief and its
status file's plan. `client/native` read at the release's tip `851d5130c`, as the page read it.

## The cells of "our Rust has it", opened (22)

Each read at `851d5130c` unless named. **Holds** means the file and symbol say what the cell says.

| # | cell | where | verdict |
| --- | --- | --- | --- |
| 1 | opening, Cu: `transport.rs` `dial` | `dial(url, cert_sha256, windows)` over raw QUIC | holds |
| 2 | kept ready: the dial needs only the URL and the hash | the same signature; the metadata is not an argument | holds |
| 3 | Cn: the trials read the metadata from a bundle | `window.rs` `--bundle`: "Stands in for the metadata a viewer would be served" | holds, verbatim |
| 4 | stepping, Cu: arrows and the wheel | `window.rs` 591-597 `ArrowRight\|ArrowDown`, `MouseWheel` | holds |
| 5 | cine, B/Cn: `clock.rs` `Cine` | a timer cine, "the lab's clocks in the window" | holds; a lab timer from the window's opening, no pause (the cell says "the lab's timer cine") |
| 6 | cine, Cu: `--cine-hz` | `window.rs` `cine_hz` | holds |
| 7 | contrast: `paint.rs` `Voi` | `pub struct Voi` | holds |
| 8 | contrast, Cu: a drag sets the window | `window.rs` `Intent::Drag` moves width and centre | holds |
| 9 | zoom and pan: `paint.rs` `View` zoom, pan, rotate, flip | `View { fit, zoom, pan_x, pan_y, rotate, flip_h, flip_v }` | holds |
| 10 | Cu: fit and 1:1 only | `Intent::Fit` toggles; `zoom: 1.0` fixed | holds |
| 11 | the check of every frame: `verify.rs` | `digests`, `Exact` | holds; **run**: 3 tests pass |
| 12 | AV1: `decode.rs`, its test covers AV1 payloads | `every_committed_frame_decodes_to_its_digest` reads `av1/payloads/{plain,optimized,lossy}` | holds as read; **not run** (below) |
| 13 | the cache: a file a frame, checked on read | `cache.rs` "one file per frame"; `get` runs `check` and removes a failing entry | holds; **run** and **mutated** (below) |
| 14 | Cu: `--cache` | `window.rs` `cache`, `Cache::open` | holds |
| 15 | two side by side: `Painter::draw` to any target | `draw(&self, target: &wgpu::Texture, …)` | holds |
| 16 | network change: `view.rs` `sessions`, make-before-break | the new session is dialled after the old downloader is set to abort in 2 s | holds in effect; m1 |
| 17 | the ordered want: `view.rs` `Asking` | "the want, newest first replacing the last" | holds |
| 18 | memory: `Store::new(budget)` | `view.rs` 350 | holds |
| 19 | threaded: `view.rs` `decoders` runs N threads, `min(3, cores)` | `decoders(n, …)` in `view.rs`; the `min(3, cores)` default is `window.rs` 402 | holds; m2 |
| 20 | dav1d one thread a core: `av1_threads(0)` | `decode.rs` 44; `decode.cpp` `settings.n_threads = threads` (dav1d's 0 is automatic) | holds |
| 21 | the WebSocket: `client/native` speaks raw QUIC only | no WebSocket crate or code; `transport.rs` "A session over raw QUIC" | holds |
| 22 | moving: the lab rebinds, `client/native` does not | `lab/switch-client/src/run.rs` 317 `rebind_abstract`; no `rebind` in `client/native` | holds |

## What the tests could show (run here, 2026-12-25)

* `cargo test` in `client/native` at `851d5130c`, default features: **17 passed, 1 ignored** (`kill_child_writes_frames`,
  a helper). That covers rows 11, 13 and the transport and clock rows.
* **Mutant**: `cache.rs` `get` with its `fs::remove_file` removed: `a_flipped_byte_is_refused_and_its_entry_removed`
  **fails**; restored, it passes. Row 13's "checked on read, its entry removed" is tested.
* **Not run**: the `decode` feature (row 12, and `view.rs`'s tests of rows 16 to 19, which it gates). It links
  `ingest/tools.sh`'s libdecode, whose build needs meson, absent from this container; the worker's procedure forbids
  installing it. CI's gate runs it.

## B1: the loss longer than one dial is not owed in the routes whose trials run `sessions` (blocks)

The page, §What every route shares: "A loss longer than one dial ... It needs about 8 lines in `redialling`", one of
"three pieces owed before any column can serve the deployment"; repeated in §For the owner: "the app must keep
retrying when the network stays away".

Read at `851d5130c`, `client/native/src/view.rs` `sessions` already retries: `match dial(...) { Ok(s) => break s,
Err(e) => { ...; tokio::time::sleep(RETRY).await } }` in a loop, `RETRY` 500 ms, with no limit; a session that ends is
dialled again once the want is not empty. Every app trial's core runs `sessions`: `lab/compose-app/core`,
`lab/rn-app/core`, `lab/flutter-app/core` (release tip), and the Swift trial's core re-exports the Compose core
(`lab/swift-app/core/src/lib.rs` at `1c84df7b6`: `use compose_app_core as core`). What dials once is the desktop
window's `redialling` (`dial_bounded(...).await?`), as `plan-parity.md` §4 says of "the Rust window", and B's painter
(`lab/app-painter/src/lib.rs` at `3b24e66a2`: `dial(url, cert, …).await?`, once).

So the 8 lines are owed in Cu (the window) and B (the painter), and nowhere for Cn, Cc, Cr, Cf (their trials' core
already does it); A and Cv depend on which function their part calls. The shared section, the owner's paragraph, and
the line "Two defects it rests on" say otherwise. *Fix*: the page's wording only: the piece moves from "every route"
to the columns that use `redialling` or a single `dial`, citing `sessions`; the owner's paragraph says "two small
things" plus the retry where the window or the painter is the core. Appended: FEATURES-NATIVE-ROUTES-FIX and its review.

## Minors (none blocks; for the row that gathers them)

* **m1** `view.rs` `sessions`, its comment "The old downloader runs until the new session is up, then stops": the code
  aborts it on a 2 s timer from the network's word, whether the new dial has succeeded or not. The page's
  "make-before-break" is right while a dial takes under 2 s; the code comment is the inexact one.
* **m2** Row 19: the `min(3, cores)` default lives in `window.rs` 402, not `view.rs`; the app cores choose their own N.
* **m3** *Lossless*'s "`pair.js`'s second series (62 + …)": 62 is `pair.js`'s non-blank lines (70 in all), as counted
  in the Swift trial's table; the page could say so.

## Against the plan

The plan's check, "every 'our Rust has it' cell names a file and symbol": each does. "Every 'works today' names a trial
page": each does. Nothing outside the three files of the brief changed (`git diff --stat` against the base: the page,
`docs/app/README.md`, `docs/lines/app.md`).

## For the owner, in plain words

I opened 22 of the page's claims that our Rust already has a feature and found each one in the code where the page
says it is. The tests that can run here pass, and one deliberately broken check of the cache was caught by its test.
The decoders' tests could not run here, because their build needs a tool this container lacks; CI runs them.

One claim is wrong, and it is in the summary meant for you. The page says every app must still be taught to keep
retrying when the network stays away. The code every app trial runs already does that: it tries again every half
second for as long as frames are wanted. Only the desktop window and the paint-under-page trial give up after one
failed try. A small fix row corrects the page's wording. Nothing else in the table changes.
