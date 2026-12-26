# PAGE-KEPT-WHOLE-FIX-REVIEW: findings

Blind review, 2026-12-26, of `claude/page-kept-whole` `e97022228` (PR 933, draft, into `claude/app-docs-gather`) against
its parent `95c8959a0`, the brief of PAGE-KEPT-WHOLE-FIX and `docs/queue/PAGE-KEPT-WHOLE-REVIEW/findings.md`. Reading,
recounting and re-fetching the sources only; nothing built or run on a device. Code read at `b9af2ae54`, the page's
named commit. The reviewer wrote none of the work.

## Verdict

No blocker. B1, M1 and m1–m8 are closed as the findings ask; every changed count recomputes; nothing outside the findings
changed (word diff of the page: §Answer, §1, §2, §4, §5's signing, §6 step 4–5 and its lists, §7, §Fixtures, the plain
words; `docs/lines/app.md` one entry). Four minors, none blocking, below. **Ready to merge: `claude/page-kept-whole`,
`e97022228`.**

## Each finding

* **B1 closed.** §1 now names `AssetServer.kt` as a loopback door, keeps the fixed page port 47200 with the bind checked
  (origin, OPFS, IndexedDB and `localStorage` kept), and requires one per-launch token at both doors: a `CookieManager`
  cookie at the page server, the token in the relay's `ws_url` query. §6 step 4 says the same and adds checks that decide
  the WebView's conformance (an `adb shell` `curl` refused at both; a run without the cookie fails). Forms (1′), (2), (3)
  are weighed, each with its reason. The token in the query works with the page as shipped (*source*, the code):
  `openingAskUrl` appends `&ask=` when the URL has a query (`client/transport/ts/frame-session.ts:457-458`), and the
  relay finds `ask=` among `&`-split fields (`lab/loopback-relay/src/main.rs:158-159`). So "0 lines in the page" holds.
* **M1 closed.** First usable version: steps 1–5, with the reason.
* **m1** no queue-row name left in the page (`grep -oE '\b[A-Z][A-Z0-9]+(-[A-Z0-9]+)+\b'`: none). **m2** one Kotlin
  figure, 120, in §Answer, §4 and the plain words; none of 100/110/275 left. **m3** §2's path and the relay's
  accept-before-dial added. **m4** the dependency change named; `connect`, `rustls-tls-native-roots` and
  `rustls-tls-webpki-roots` are features of tokio-tungstenite 0.28.0's published `Cargo.toml` (read 2026-12-26).
  **m5** the split by named lines; **m6** the `#[cfg(test)]` rule and its commands; **m7** iOS's two costs in §6 and §7,
  `aPageNotIsolatedStarts` present at `b9af2ae54` and on `claude/release-v0`. **m8** GitHub's page quoted; making the
  certificate without a Mac still labelled unsourced, as it should be.

## Counts recomputed (at `b9af2ae54`, the page's rule and commands)

```
for p in <the .rs and .kt files>; do  # Rust: sed '/^#\[cfg(test)\]$/,$d' | grep -vcE '^\s*$|^\s*//'
  ...                                 # Kotlin: grep -vcE '^\s*$|^\s*(//|/\*|\*)'
```

`main.rs` 220, `lib.rs` 310, `android.rs` 133, `MainActivity.kt` 232, `AssetServer.kt` 36, `Carrier.kt` 39,
`Native.kt` 14: all as the page. `MainActivity.kt`'s split by its two line lists, `sed -n` on each and `sed` deleting
both: **128, 42, 62**, as the page. Sums: Kotlin 36 + 3 + 62 + 5 + 15 = 121 ("about 120"); Rust 220 + 30 + 15 + 10 + 8 =
283 ("about 285"). Both hold.

## Sources re-fetched 2026-12-26, verbatim as quoted

RFC 6265 §8.5 ("Cookies do not provide isolation by port. …"); socket(7) ("To prevent port hijacking, all of the
processes binding to the same address must have the same effective UID."); Fetch ("Unless stated otherwise, it is
"same-origin"", "Append a request `Cookie` header for httpRequest"); HTML `WorkerOptions` (`RequestCredentials
credentials = "same-origin"`); WHATWG WebSockets (`credentials mode is "include"`); `CookieManager` (both sentences);
GitHub's "The signing process involves storing certificates …" (its page is titled "Installing an Apple certificate on
macOS runners for Xcode development"; "Sign Xcode applications" is its heading). All match.

## Minor (none blocks; for the gathering row)

* **n1.** §4: "Two of them change in the first version (55 …; 59 …) and none is added by the split." Two more of the 62
  name code the lab list deletes: line 50, `headers(serverOrigins())` (`serverOrigins` is lines 101–106), and line 66,
  `webView.webViewClient = Client()` (the class is lines 200–244). They change or go. The count moves by at most 2;
  "about 120" holds.
* **n2.** §4 still writes `carrier/src/lib.rs` and `carrier/src/android.rs` bare. The first resolves to the top-level
  `carrier/` crate, the other crate m3 named; the second is one of `scripts/check_links.py`'s 5 unresolved paths on this
  branch (5 at the parent too: the fix adds none). m3 was fixed in §2 only. Write `lab/viewer-shell/android/carrier/src/…`.
* **n3.** `Channels.kt` (108 by the Kotlin rule, the lab's `channels` visit) is not in §4's Kotlin row. It goes with the
  lab's visits, so the first version's count is unchanged; a reader recomputing "today in the lab" misses it (it was
  missing before the fix too).
* **n4.** "The app ends with a message if the bind fails" (*theory*): an activity made again right after `onDestroy` closed
  the port may meet it still held, and the app would then end with no squatter. Whether Android's `ServerSocket` binds
  with `SO_REUSEADDR` was not read here. Step 4's check could add an immediate relaunch.

## Checks

`scripts/check_links.py` and `scripts/check_personal_paths.sh` run on a scratch tree at `e97022228` and at `95c8959a0`:
the same 5 unresolved links and the same personal path in a lab log (`lab/page-through-our-proxy/rows/…/series-server.log`)
at both, so neither comes from this fix. Line docs on the branch are all under 12 288 bytes; `claude/app-docs-gather` is
an ancestor, so the merge onto it is this tree. Whole gate not run (docs-only change; the container has no `wasm-pack`).
CI did not run. This review changes no branch.

## In plain words, for the owner

The fix does what the review asked. On Android the app now keeps the viewer page on one fixed address inside the phone,
so the viewer keeps its cache and settings, and it refuses to start if another app holds that address. A fresh secret
made at each start guards both inside servers, so other apps on the phone cannot read the page's files or its frames.
The standards it relies on say the web view will send that secret with every request of the page; whether this phone's
web view does is checked by the first Android build, as the page says. The first usable version now includes noticing
network changes. I recounted every line figure and they hold. Four small wording and counting slips remain, none of
which changes the answer: a small app, with no change to the page's network code.
