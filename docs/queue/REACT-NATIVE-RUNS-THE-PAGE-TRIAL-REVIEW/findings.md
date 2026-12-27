# REACT-NATIVE-RUNS-THE-PAGE-TRIAL-REVIEW: findings

Blind review (this session wrote none of the trial) of `claude/react-native-runs-the-page` at `4fcf98491` (PR 1011, draft
into `claude/app-docs-gather`), 2026-12-27, against the row's brief and plan and §Reviews of `docs/queue-measure-2026-12-22.md`.

## What was checked, and how

* **Order.** The protocol (§10) is at `70e6fffa2`, an ancestor of the counted run's commit `334706678` (*read*, `git
  merge-base --is-ancestor`). Between them §10 changed in three places: react-native-webgpu's version and C5's form,
  both labelled *corrected* with their reason; the iOS C2 mutant's process (`launchd_sim` to `SpringBoard`), not labelled (m3).
* **The verdicts recomputed** from the committed rows with the branch's `verdict.mjs`: run 52020444626 (both systems)
  byte for byte equal to the committed `verdict.jsonl`; run 52024681096 equal but for `done.json`, which its rows do not
  carry; run 52015946694 gives C5 false in both launches, as §11 reports. Deliveries recomputed from `run-counted.json`:
  224, 224, 224, 209 (at `334706678`) and 56 in every counted run (at `e0e8a17df`); Android's received bytes from
  `netstats.txt`: 70.7 MB and 71.1 MB at launch 1's hold, as quoted.
* **C1, the diff of each module against `client/`.** At `2c2fc1849` (still `claude/release-v0`'s tip) the 8 files the
  bundle holds equal the release's; `unchanged.sh` rerun here (Node 22, `npm ci --ignore-scripts`): holds, and its own
  mutant fails it. **A mutant of my own**: one rewrite of `controller.js` added to `transformer.js`'s `REWRITES` (a
  line inserted before `export class Controller`): C1 still **holds** (`changed: []`). See B1.
* **Written anew, read and counted** (code lines as §Fixtures counts them): view-scope.js 92, worker-scope.js 22,
  painter.js 137, App.js 147, lib.rs 162 plus 11 attribute lines, as §11 says. Not in §11's list:
  `wasm-glue.js` (a stand-in Metro puts in place of `client/decode/wasm-glue.js`, B1), `view-worker-entry.js`,
  `rn-globals.js`, `index.js` (2, 1 and 4 lines: m4).
* **C4, C5, C6 read in the code.** C4: Rust's XXH3 over the store's own buffer against the metadata's digests; the
  flip mutant changes a byte after the decoder's own check, as §10 says. C5's corrected form: an address in the set the
  C++ object lent and has not had back; a copy, from Hermes or from the copy mutant, cannot share a live Rust
  allocation's address, so the form is sound. C6: `paint.wgsl` read back against `voi.js`'s table at each sample; it
  tests the shader's sampling and lookup, not the table itself (the table is `voi.js`'s, unchanged).
* **C7 and the mutants redone in CI** (*measured*, behaviour only): the trial's workflow copied to
  `.github/workflows/react-native-page-review.yml` on `claude/react-native-runs-the-page-review` (a push to that branch
  only; `571a165a1`, then two fixes to the read steps alone, `8e990c58e` and `4e955db84`), the built app then read for a web
  view. Three runs, 52046951968, 52050304797, 52051088519, each two launches per system, each launch the counted run and
  its four mutants (rows in `run-*/` here; the same fixtures as §10: `dbts_a1`, 56 HTJ2K frames; GitHub's `ubuntu-24.04`
  Android 36 `google_apis` x86_64 emulator under SwiftShader, `macos-15`'s iOS simulator):
  * every mutant fails its check in all 12 launches; C1 runtime, C3, C4, C5, C6 hold in all 12 (56 of 56 each,
    56 deliveries for 56 frames, 30 or 31 shown in 3 s at 10 fps in order, painted max |Δ| 0 against the shader mutant's 1);
  * **C2 held in 11 of 12**: Android launch 2 of 52046951968 holds the socket but reads 0 bytes received (B3);
  * **C7, read in the built app.** Android: the 14 dex files name 10 `android.webkit` types; the only instruction naming
    `android.webkit.WebView` is `androidx.core.text.util.LinkifyCompat`'s `invoke-static WebView.findAddress` (text
    address matching); no `new-instance` of it, no class extending an `android.webkit` class (`webview-read.txt`).
    React Native 0.89.1's own `react-android` classes name only `CookieManager`, `ValueCallback` and `MimeTypeMap`
    (*read*, its Maven AAR, `javap`). iOS: none of the app's four Mach-O files (the app, `React`, `ReactNativeDependencies`,
    `hermesvm`) links WebKit, SafariServices or AuthenticationServices, imports a `WKWebView`, `UIWebView`,
    `SFSafariViewController` or `ASWebAuthenticationSession` symbol, or holds one of those names as a string.
    **No web view in the built app, on either system (read)**, wider than the trial's read (the APK's file list, the
    main binary's links).
* **Nothing outside the brief changed**: the diff is the app, its workflow, its rows, the evidence page, the line doc,
  and the lab workspace's member line. Merged onto `claude/app-docs-gather` in a scratch tree: no conflict, every line doc
  within 12 288 bytes, `scripts/comment_budget.sh` ok.

## Blockers

**B1. C1 cannot see what the bundle changes, and the list misses a swapped module.** C1 (`unchanged.sh`) compares the
work tree's files that the source map names with the release; the bundle's text passes through `transformer.js`'s
`REWRITES` and `metro.config.js`'s `SWAPPED`, which C1 does not read. Shown: a bundle-time rewrite of `controller.js`
passes C1. And `SWAPPED` replaces two modules, not one (`metro.config.js`'s comment says "the only module swapped is
the painter"): `client/decode/wasm-glue.js`, which `controller.js` imports for its ledger, is replaced by a three-line
stub. §11's list names neither the stub nor the swap; the brief asks "each change written down with its reason".
*Fix, the simplest form:* `unchanged.sh` reads both tables from the two config files and its row names every swapped
and every rewritten `client/` file, holding only when the row's list is the page's; its new mutant (a rewrite added to
a file the page says runs unchanged) must fail it. §11's list names `wasm-glue.js` as replaced by a stand-in, with its
reason; the `metro.config.js` comment is corrected. Run on a laptop or a runner, C1 alone: no emulator needed.

**B2. The measured result did not reach the page's answer, §1 or the app page.** §10's outcome table says "all hold →
§1's verdicts corrected to what ran"; §11 lists the corrections, but §1's rows still say `consumer.js` "changed: its
port…" and `view-worker.js` "changed: its messages and its painter", The answer's counts (738 unchanged in form B)
still leave `consumer.js` among the seams replaced, and `docs/app/README.md`'s React Native row still calls the no-web-
view route *derived*. CLAUDE.md §Docs: a result changes, in the same commit, the line it moves. *Fix:* §1's two rows
and The answer's form-B counts corrected in place (*corrected*, with the trial's run), the README's row moved to
*measured* (emulator and simulator, behaviour only), with its link.

**B3. Android's C2 does not reproduce.** In 1 of the review's 6 Android launches (52046951968, launch 2) C2 is false:
the app's process holds its UDP socket, the visit filled 56 of 56, and `netstats.txt` carries no `rb=` row for the
app's uid (the `-A4` after the uid's name caught a list of uids instead of its history). The bytes part of the check
reads a per-uid bucket of 7 200 s that, read at all, is cumulative over the launches (m2), and every protocol's. *Fix,
simplest first:* the bytes read as the difference of the uid's received bytes across the counted run (read before its
open and at its hold, both in the rows), retried until the uid's history is there, a reading never found written as
unread rather than as 0; ruled out if the emulator's counters lag the hold, then the iOS form (packets from the
socket's local port to the server's) on the emulator's interface. *Checked by* four Android launches with C2 holding
in each, and its mutant failing.

## Minors (for the gathering row)

* m1. §Fixtures and limits still reads "Nothing built or run; no phone, emulator or simulator" (the theory page's);
  the trial's fixtures are in §10 and §11 only.
* m2. (with B3) §11's C2 cell "the uid received 70.7 MB by the hold" stands under "launch 1 / 2"; launch 2's `netstats.txt` is
  cumulative over launch 1's five runs (990.5 MB, 354.4 MB at `e0e8a17df`), so only launch 1's is the fill's.
* m3. The iOS C2 mutant's process changed after `70e6fffa2` without a *corrected* label.
* m4. Small files written anew not counted in §11's list (entry, globals, index; 7 lines).
* m5. The Rust core is built from the branch's `client/native` (its base, `claude/app-docs-gather`, carries the client
  socket's receive buffer, 37 lines not in the release), while the JavaScript is the release's; §10 names only the latter.
* m6. (with B3) Android's C2 ties the app's UDP socket and the uid's received bytes, not the bytes to that socket (iOS does, by
  the packets' source port); the uid's bytes are every protocol's.

## Verdict

Not ready to merge: three blockers, fixed by REACT-NATIVE-RUNS-THE-PAGE-TRIAL-FIX on `claude/react-native-runs-the-page`
(PR 1011), its review REACT-NATIVE-RUNS-THE-PAGE-TRIAL-FIX-REVIEW. What stands, within the fixtures: React Native 0.89.1
ran the release's planner files unchanged on a worker runtime, with our Rust QUIC in the app's process, every frame's
hash equal to the server's, lent with no copy and painted equal to the table; every mutant failed; and the built app
holds no web view on either system (*read*). Nothing here is a phone's, and no time is quoted.
