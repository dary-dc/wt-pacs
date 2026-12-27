# LINKS-LEANEST-FIRST-REVIEW: findings

Blind review, 2026-12-27, of `claude/links-leanest-first` at `390b08a33c` (draft PR 1067 into `claude/app-docs-gather`,
base `90916d34fe`). Read, recomputed and opened; nothing built or run on a device. The reviewer wrote none of the work.

## Checks

* **Figures traced to their runs (*measured*, recomputed).**
  * `ring-fewer-notices.md` §Rerun 3 (run 51896160970, one API 36 emulator, WebView 162, `bbr-bound`): `journal` 0.45 and
    0.79 × `ws`, `shared` 0.48 and 0.81, `port` 0.66 and 0.89; UI thread `journal` 0.34, `port` 0.84, `ws` 0.06 s a GiB;
    asked frame 10.2 against 14.2 ms and 28.1 against 37.3. Every figure the PR carries is that table's.
  * The S23 sitting: recomputed from `docs/phone-rows/raw/2026-12-26/links-phone/rows.jsonl` (fills window: processor,
    UI thread, renderer main a GiB, peak PSS, × `wt` by round) and `visits.tar.gz` (asked frame: each visit's median of
    `page.asks[].ms`, then the mean of the two rounds). All 50 cells of §1's table match, `shared` decode on as round 1
    alone (31.084; round 2 is the battery miss). The by-round asked frames 21.5/21.0 and 23.65/18.55 match; the bar
    21.75 is 1.10 × 19.775. The stall counts are carried verbatim from `docs/queue/PHONE-LINKS-2026-12-26.md`.
  * The 1.30: `link-total-cost.md` run 51845614987, `shared` decode off "1.43 → 1.30". `git grep` over `docs/app`: no
    other page gives 1.30 as a cost ratio (the "1.30 ms" in `routes-without-a-link.md` and `ways-into-an-app.md` is a
    paced frame's latency from `local-link-cost.md`, not this figure).
* **The two designs' pieces, in the code at `90916d34fe`.** `app-session.ts` (`port:`, `viewer:`, the journal reader),
  `head.js` (`CLIENTS.app` fetched only when the client is `app`), `downloader.js` (`let app = null`, the `kind === "app"`
  branch), `fake-app.ts`, `lab/loopback-relay`, `lab/viewer-shell/android/carrier`, `MainActivity.kt` (`givePort`,
  `allowlistOrigin`, `Document-Isolation-Policy: isolate-and-require-corp`, `Native.giveBack`), `Shell.swift`'s `Carrier`
  on `ws://127.0.0.1:47100/`: each as the page says. The lab shell's gap is real: `givePort` sets `shared` from
  `WEB_MESSAGE_SHARED_ARRAY_BUFFER` and the extra alone; the allowlist's answer is only reported.
* **Official quotes, opened 2026-12-27.** androidx webkit releases (the 1.18.0 / 1.19.0-alpha04 row; "Adds
  SharedArrayBuffer which supplies a ByteBuffer …" under 1.19.0-alpha03; 1.8.0's `ArrayBuffer` "from WebView version
  116"); `SharedArrayBuffer` ("Added in 1.19.0-alpha04", the isolation, accounting, "no notification" and "untrusted
  input" sentences); `Profile` ("allows you to set an allowlist of origins …", "renderer process isolation", added in
  1.18.0, `@UiThread`, `@RequiresFeature CROSS_ORIGIN_ISOLATED_ALLOWLIST`); `WebViewCompat` (`createWebMessageChannel`
  "Added in 1.1.0", `@UiThread`, "Creates a message channel to communicate with JS"); `WKURLSchemeTask` (iOS 11.0;
  `didReceive(_:)` "If you load the data incrementally, you may call this method multiple times to deliver each new
  portion of the data."); TN2277 ("your app should close the listening socket when it goes into the background and
  reopen it when it comes back into the foreground"). Every quote word for word.
* **Scratch merge onto `90916d34fe`:** no conflict; `check_links.py` 3 unresolved, the base's 3; every line doc within
  12 288 bytes (`docs/lines/app.md` 12 262); comment budget ok. Gate not run in full (documents only); CI did not run.

## Blocker

**B1. The page's own verdict and its words for the owner still give the retracted reason.** `page-kept-whole.md`
§In plain words, for the owner (l. 623–625): "Of the ways tried, that inside-the-phone socket is the only one that cost
no more than the browser's own connection on the test machines. The leaner-looking ways, Android's shared memory and its
message channel, cost more in total, and shared memory still rests on a test library." §1 now measures the opposite
(journal 0.37 and 0.77 × `wt` on the S23, the port 0.50 and 0.84) and recommends `app-session.ts`. The same section's
first paragraphs describe the socket as the design, and §The decision's *Answer* counts the native part as
`lab/loopback-relay` without saying it is the fallback's count. The head note ("§2 to §7 still describe the loopback's
form") does not cover these two sections, which are the page's verdict and the part the owner reads. Fix: correct both
in place, the old sentence quoted, the recommendation said to be this row's.

## Minors (for the gathering row; no fix row for them alone)

* **m1.** `features-by-route.md` l. 272 and `routes-without-a-link.md` l. 94 say shared memory is "WebView 162 only";
  the S23's WebView 159 offered it (§1's table). Best folded into B1's fix, which touches the same subject.
* **m2.** §1's piece "what the browser's page loads: nothing" is true of files; `downloader.js` also runs `isShared`,
  `giveBack` and `owned` on every record in a browser (a `SharedArrayBuffer` test, cheap). Name them beside the branch.
* **m3.** README §A's table gives Android's scheme copies as "not counted"; `link-share-or-pass.md` l. 122 counts
  4–5 + D (*LL* §2.1, not redone).
* **m4.** `docs/lines/app.md` is at 12 262 of 12 288 bytes: the fix must trim as it adds.
