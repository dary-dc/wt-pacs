# APP-SHELL-TAURI-ARM-REVIEW: findings (2026-12-25)

Blind (this session wrote none of the work). Reviewed: `claude/app-shell-tauri-arm` at `7132991fe` (draft PR 847), the
row's outputs. The branch's later commits (`c01eedbe9`, `231dfd91b`) are APP-SHELL-TAURI-LOCALHOST-STALL's and are not
read as this row's work. Nothing was run on a device; every check below is a reading or a recomputation.

## Verdict

**No blocker. Ready to merge: `claude/app-shell-tauri-arm`, `7132991fe`** (the row is marked *not merged*; the
coordinator decides). Android's "which shell leads" is provisional until APP-SHELL-TAURI-LOCALHOST-STALL has run (m1).

## The brief's two questions

**1. Is the Tauri arm its best effort?** Read against the sources at the versions `lab/viewer-tauri/Cargo.toml` pins:

* *iOS, scheme*: every cell as the plain WKWebView shell (recomputed, below). Nothing to get round.
* *Android, scheme* (Tauri's default protocol): fails as predicted. Not the best arm by the row's amendment, so a
  way round it is not owed here. *Derived* from the rows: the localhost arm starts the decoders on stock 133 with no
  isolation, so the scheme arm's failure is the interception, not the missing `Document-Isolation-Policy`. *Source*:
  wry `0.58.2` `src/android/kotlin/RustWebViewClient.kt` serves custom-protocol hosts through `shouldInterceptRequest`
  and blocks their service workers ("`if (matches(serviceWorkerHosts, request.url)) forbiddenResponse() else null`");
  nothing in that file answers a nested worker's request. The cause stays untraced (m4).
* *Android, localhost* (the best arm): the headers come from `on_request`, as the amendment asks. The allowlist is set
  in `MainActivity.onWebViewCreate`. Checked at the source, wry `0.58.2`: `WryActivity.kt:44` has
  "`open fun onWebViewCreate(webView: WebView) { }`", `:80` calls it at the end of `setWebView`, and
  `main_pipe.rs:239–246` calls `"setWebView"` before `load_url(&mut self.env, &webview, &url, headers, true)`. The
  allowlist read back on 162 shows it works. **The way round the source shows**: `tauri-plugin-localhost` `2.4.0`
  `src/lib.rs` (downloaded from crates.io, read in full) answers every request from one thread inside
  `for req in server.incoming_requests()`, ending in `req.respond(resp).expect("unable to setup response");`. So the arm
  is not yet shown at its best on stock 133. The page names this as derived, and the row appended
  APP-SHELL-TAURI-LOCALHOST-STALL (one thread for each request) with its review before it ended. That follows the
  page's own outcome rule ("the arm is not its best and is fixed first"). No other way round was found in Tauri's
  configuration or in wry.

**2. Is any emulator or simulator time quoted as a phone's?** No. The page's times are "2 to 40 s on the simulator; no
time here is a phone's", the 240 s and 420 s waits (timeouts) and the trace's "first 0.5 s" (an order on the emulator).
None is given as a reader's wait. `design.md`'s line, the line doc, the README, the workflow's header and the plain
words carry no time.

## §Reviews checks

* The protocol was pushed at `05f506879`, before every run. The counted runs were named at `87c12fb83`, before their
  rows were read. From `05f506879` to `7132991fe` the page's passes, predictions and rules are unchanged. The one
  change is the return visit's `?preset=on-demand`, the release's name for `?fill=0`, declared as setup run 2.
* The rows are what the page says: `lab/viewer-shell/verdict.py` on `run-51683813039-237c79112/{ios,android}-rows.jsonl`
  and on `rerun-51691911916-0eca8986d/android-rows.jsonl` gives the page's table cell for cell. The two visits that
  never loaded are counted run line 6 (stock localhost, round 1, return) and rerun line 11 (stock localhost, round 2,
  again: `readyState` `"interactive"`, its last resource `/client/decode/wasm/built/xxh3/xxh3.wasm`). Both are as the
  page states.
* The claim stays inside its fixtures: the verdict's scope names the simulators, the one emulator, the two WebViews,
  CI, one series and one counted run.
* Code: the workflow is new, triggered by a push to the row's branch only, `contents: read`, no secret, its actions
  pinned by commit. No existing workflow changed. `macos_build.py` and `serve.sh` changed only to let the release
  build (setup run 1).
* On `claude/release-v0` merged with `7132991fe` in a scratch tree (no conflict): every line doc is at most 12 288 bytes
  and `scripts/comment_budget.sh` passes. The full gate was not run here. CI has no run on `7132991fe` (a docs-only
  push, which the workflow's `paths-ignore` skips).

## Minors (none blocks; to the row that gathers minors)

* **m1**: the counts alone cannot separate the Android shells. On stock 133 the stall count is 2 of 18 for Tauri and
  0 of 9 for the plain shell. *Derived*: with 2 stalls among the 27 visits, the chance that both fall among Tauri's 18
  is C(18,2)/C(27,2) = 0.44. "The plain shell, narrowly" therefore rests on the trace (the plugin stopped serving),
  not on the counts. The page should say this, and should mark Android's order provisional until the stall row has
  run.
* **m2**: §Count's 27 lines for `src/lib.rs` include the driver's three lines (`mod drive;`, `.setup(drive::open)`,
  `.run(drive::on_event)`). §What is counted says the driver is set apart. `MainActivity.kt`'s 10 include two lab
  lines (`setWebContentsDebuggingEnabled`, the `allowlist.txt` write). Without them Tauri is about 63 lines against
  about 127, so "about half" holds.
* **m3**: `serve.sh` now leaves out `ws-session.js` without a word when it is missing. Before, only
  `app-session.js` was the problem, and a missing `ws-session.js` made `tar -T -` name it on stderr. The script sets
  neither `-e` nor `pipefail`, so the old code did not fail either. The page then loads without its transport and
  fails later, further from the cause. Only `app-session.js` needed to be optional.
* **m4**: the scheme arm's cause ("the nested worker's imports pass the interception") is still *VS*'s, derived, not
  traced. The localhost trace's form would show it for the scheme arm too. Nothing turns on it while localhost is the
  best arm.
