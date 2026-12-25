# CHANNELS-DESKTOP-FIX-REVIEW: findings

Blind review, 2026-12-25, of `claude/channels-desktop` f424c0e11 (one commit on draft PR 875 into
`claude/page-native-channels` 230602b40, which it contains) against `docs/queue/CHANNELS-DESKTOP-REVIEW/findings.md`
and the fix's brief. The reviewer wrote none of the work. Read only: each new source fetched again 2026-12-25 UTC at
the commit the page names. Nothing built or run.

## Each finding at its source

* **B1 closed.** Electron's addon row, §The answer 1, the pros table, `docs/app/README.md` §5 and the owner's paragraph
  each now say 0 copies only with the sandbox and context isolation off, else 1 through `contextBridge`. Re-read at
  electron 54b8578b4 `docs/tutorial/context-isolation.md` l. 5: "Context Isolation is a feature that ensures that both
  your `preload` scripts and Electron's internal logic run in a separate context to the website you load"; l. 9:
  "Context isolation has been enabled by default since Electron 12". Verbatim.
* **B2 closed.** Both sentences now read: every web-view route keeps the page and our Rust core behind each platform's
  channel; Tauri alone of the shells read does it with no second language and one bridge. Re-read at tauri 3da58562f
  `README.md` l. 16: "[`tao`] as a window handling library on macOS, Windows, Linux, Android and iOS"; §Platforms lists
  Windows, macOS, Linux, iOS/iPadOS, Android. Verbatim (D38).
* **m1 closed:** CEF's cell "0 if our core writes into the store, else 1", with "must be created on a thread with a valid
  V8 isolate" (D20). **m2 closed:** Qt WebView's quote now "On iOS, policies dictate that all web content is displayed
  using the operating system's web view" beside "uses native APIs where appropriate", both verbatim on
  `qtwebview-index.html`. **m3 closed:** WebKit d8e21fca1 `NetworkTransportSession.cpp` l. 231–234 returns `nullptr`
  under `#if !HAVE(WEBTRANSPORT)`; `PlatformHave.h` defines `HAVE_WEBTRANSPORT` once (l. 2074), in the Apple-only block;
  dropped from *Not read*. **m4 closed:** the Electron sources named beside 54b8578b4; `scripts/check_links.py` 3
  unresolved on the tip and 3 on the base.
* **Nothing else changed:** the commit touches the same three files, every hunk one of B1, B2, m1–m4 or the line doc's
  pointer. Line docs within 12 288 bytes (largest 12 278); `check_personal_paths.sh` clean.

## Minors (wording; none blocks)

* **n1.** §The answer 1 and the addon row give `contextBridge`'s "1 copy (D9)" unlabelled; the `contextBridge` row
  itself labels it *theory* for an `ArrayBuffer`. Carry *theory* to both.

## Gate

`scripts/gate.sh --quick --no-browser` stops at its prerequisites here (`missing
client/transport/wasm/pkg/transport_wasm_bg.wasm`), `gate.log` beside this file; the doc steps run by hand as above.
CI did not run: PR 875 is not into `claude/release-v0`.

## Verdict

ready to merge: claude/channels-desktop, f424c0e11 (into `claude/page-native-channels`; not merged by this row).
