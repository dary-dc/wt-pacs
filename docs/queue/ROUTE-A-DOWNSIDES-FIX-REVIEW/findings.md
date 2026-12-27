# ROUTE-A-DOWNSIDES-FIX-REVIEW: findings

*Blind review, 2026-12-27, of `claude/route-a-downsides` `ffd7ff39d..2ae664969` (draft PR 1072 into
`claude/app-docs-gather`, open, head `2ae664969`) against `docs/queue/ROUTE-A-DOWNSIDES-REVIEW/findings.md`. This
session wrote none of the work nor of the review. Read, not run: WebKit raw at `283b9ea4d` and S25–S27 fetched
2026-12-27 19:04 UTC; nothing built.*

## Closed

* **B1 closed.** §1's *The iOS limit* is corrected in place (said / refuted by / now), as `docs/adr/disk-access.md` §2
  models. Each WebKit line reopened at `283b9ea4d` (*read*): `WebProcess.cpp:576` opens `#if ENABLE(PERIODIC_MEMORY_MONITOR)`
  around the kill callback; `PlatformEnable.h:513-515` defaults it to 0; `PlatformEnableCocoa.h` does not set it,
  `OptionsGTK.cmake:134` and `OptionsWPE.cmake:88` turn it on; `PlatformEnableCocoa.h:1017-1018` sets
  `ENABLE_UIPROCESS_PERIODIC_MEMORY_MONITOR 1` except Mac Catalyst; `MemoryFootprintMonitor.cpp:53` `30_s`, `:56-73`
  `configurationWithLimit(2 * GB)` with the quoted comment verbatim (the page stops the quote at "safe.", the comment
  goes on to `didDetectWebProcessWithoutPerProcessJetsamLimit`), `:76-93` the task limit and iPads;
  `WebProcessProxyCocoa.mm:163-169` the 3 GB check; `MemoryFootprintMonitor.cpp:323-335` dispatches
  `didExceedActive/InactiveMemoryLimit`, which `WebProcessProxy.cpp:2918-2929` answers with
  `requestTermination(ProcessTerminationReason::ExceededMemoryLimit)`. The "said" sentence reproduces
  `MemoryPressureHandler.cpp:111-130` fairly.
* **The figure reaches the old choices.** README §A and the memory-signals row, `resources-by-route.md` §5,
  `decision.md:274`, `ways-into-an-app.md` *mem =*, the page's owner paragraph: each marked *corrected 2026-12-27*.
  `docs/client/evidence/memory-window-by-device.md:78`, `docs/native/evidence/memory-that-follows-the-device.md:37` and
  `resources-by-route.md:32` say only that Apple does not document a limit, which still holds; the raw sources file
  already says it "could not confirm that it applies on iOS".
* **m1 closed:** §4 names the loopback's ports (*PK* §1) and Android's cleartext leave
  (`lab/viewer-shell/android/app/src/main/AndroidManifest.xml:7`, `android:usesCleartextTraffic="true"`, as cited);
  row 4′. **m2 closed:** `WKNavigationDelegatePrivate.h:48` `…ExceededSharedProcessCrashLimit WK_API_AVAILABLE(macos(15.2),
  ios(18.2))`. **m3 closed:** the line doc says PR 1072 and "from that run's kit".
* **The new quotes opened**, whitespace and typographic quotes normalised: S25's two sentences and both linker flags,
  S26's "Starting August 31, 2026: …", S27's 60 % / 15 % sentence (the page quotes it one clause longer than the
  findings did; that clause is in the source): all found verbatim.
* **Nothing else changed.** Six files, only the lines above. Merged onto `claude/app-docs-gather` `90916d34f` in a
  scratch tree (`4a0114f7f`): `docs/lines/app.md` 12 277 bytes, every line doc within 12 288; `check_links.py` 3
  unresolved before and after, the same three (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`, `:230`). Full gate
  not run (docs only); no CI check ran on `2ae664969`.

## Minors (none blocks; doc wording, for the gathering row)

* **m1.** `docs/app/README.md:295`, open question 3 ("What memory may WKWebView's web content process hold before iOS
  ends it? Apple documents no limit.") is left as written; it now has WebKit's 2 GB as a partial answer and could
  point to `route-a-downsides.md` §1, what stays open being jetsam's own per-device figure.
* **m2.** Item 9 says `shell-capacitor.yml` and `flutter-app.yml` pin r28; `react-native-page.yml:57` (and
  `lab/shells/react-native-page/android/build.gradle:8`) pin `28.2.13676358` too. "Most … pin r27" holds (12
  workflows). The page cites `PlatformEnable.h:513-514`; the block is 513-515.
* **m3.** The summary lines (README §A, the memory-signals row, the owner paragraph) say "on an iPhone WebKit ends it
  at 2 GB" without the page's own condition: a process that reports more than 3 GB available moves to the task limit.
  The page's body carries it; WebKit's *default* on an iPhone would be exact.

## Verdict

No blocker. Ready to merge: `claude/route-a-downsides`, `2ae664969` (not merged here, as the row says). No fix row:
the three minors are wording only (§Rules of this file, the line-doc rule's last sentence).
