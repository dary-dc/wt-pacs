# RUST-ONLY-HOW-FAR-FIX-REVIEW: findings (2026-12-25)

Blind review of the fix `e5fefd5e7` on `claude/rust-only-how-far` (PR 889, draft, into `claude/channels-joined`; a
fast-forward of it), diffed against the reviewed `cb3ade4a2`: `docs/app/evidence/rust-only-how-far.md`,
`docs/app/README.md` item 6, `docs/lines/app.md`. Reading only, like the row; nothing built or run. Not merged.

## Re-opened at the sources (12-25)

* B1. Android's `WebViewClient` page, fetched 12-25: "If a WebViewClient is not provided, by default WebView will ask
  Activity Manager to choose the proper handler for the URL." and "In particular, this is not called for navigations
  which the app initiated with `loadUrl()`" (*source*). Both quotes in S9 are verbatim. Answer 3, §1.1's start and
  web-view rows, §2's A and B cells, the closing sentence, the plain words, README item 6 and the line doc all now say
  no Java or Kotlin of ours on any Android route, labelled *theory*; the two unread points (NativeActivity's surface,
  loopback cleartext) are named. **Closed.**
* M1. netwatcher 0.8.0 crate (crates.io tarball): licence `MIT`, published 2026-08-17T02:02Z; README row
  "| Android  | 5.0         | ✅    | ✅     | Watch requires extra setup. See Android Setup instructions below. |"
  (S27 quotes it up to "setup."); `java/net/octet_stream/netwatcher/NetwatcherSupportAndroid.java` 81 lines, an
  anonymous `ConnectivityManager.NetworkCallback` with `onAvailable`, `onLost`, `onCapabilitiesChanged`,
  `onLinkPropertiesChanged`; `build.rs` dexes it, `watch_android.rs` `include_bytes!` the dex, writes it to the cache
  directory and loads it with `dalvik/system/DexClassLoader`; `src/android.rs` falls back to
  `ndk_context::android_context()`. Scope checked: `registerNetworkCallback` with a `NetworkRequest`, no
  `registerDefaultNetworkCallback`, so the page's "not the default network's change" holds (*read*). **Closed.**
* m1. crates.io: tauri `max_stable_version` 2.13.1, `max_version` 3.0.0-alpha.7. Recounted with `wc -l` from the
  3.0.0-alpha.7 crates: `MainActivity.kt` 11, template `.kts` 138, `buildSrc` Kotlin 159 (297), `main.mm` 6,
  `project.yml` 175, `mobile/android` Kotlin in `src/main` 2 279 and 49 elsewhere (2 328 in all), `ios-api/Sources`
  Swift 831: every number on the page reproduces; the first review's 2 345 does not, as the fix said. **Closed.**
* m2. objc2-ui-kit 0.3.2: `pub fn safeAreaInsets` in `src/generated/UIView.rs`, `viewWillTransitionToSize_withTransitionCoordinator`
  in `src/generated/UIViewController.rs` (*read*). **Closed.**

## Nothing else changed

`git diff cb3ade4a2 e5fefd5e7`: 3 files, every hunk maps to B1, M1, m1 or m2 or the dated "Corrected" section; the
line doc's one entry moved with it. Link check 3 unresolved before and after (the same three, none from this PR); line
docs within 12 288 bytes (largest 12 278, `client.md`). Author and committer as CLAUDE.md names. CI did not run on
`e5fefd5e7` (0 check runs); the gate was not run here (docs only).

## Minors (no fix row; for the row that gathers minors)

* n1: two owner-facing sentences understate the simple way's size. The plain words' "on Android at most a few dozen
  lines of ours on any route, possibly none" and README item 6's "a few dozen lines of ours as the simpler way" sit
  beside the page's own 100 to 300 lines (*estimate*) for the client classes on routes A and B. Say "none required;
  the simpler way is a few dozen lines on route C, 100 to 300 on A and B (*estimate*)".
* n2: B1 also named the UI-thread hop (`runOnUiThread(Runnable)`, an interface a prebuilt proxy implements); the fix
  does not carry it. It does not change the answer: a prebuilt proxy is T, and posting to the main thread's
  `ALooper` captured in `ANativeActivity_onCreate` is R (*theory*, not read on the page). Name it in §1.1's start row.

No blocker. Not merged (the row's table line).
