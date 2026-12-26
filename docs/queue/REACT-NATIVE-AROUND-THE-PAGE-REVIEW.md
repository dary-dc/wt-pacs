state: done
started: 2026-12-26 17:58 UTC
heartbeat: 2026-12-26 18:03 UTC
by: DtXFcpCF
outputs: docs/queue/REACT-NATIVE-AROUND-THE-PAGE-REVIEW/findings.md on claude/work-ledger; fix rows appended; PR 1006 not merged

## Plan

Blind review of `docs/app/evidence/shell-react-native.md` on `claude/shell-react-native` at 0a71b65ed (PR 1006, into `claude/app-docs-gather`).
1. Every quote and *read* line reference opened at its named commit: RN website `ae08c875ac4b`, `react-native-webview` `d6af9c17273d`, WebKit `3bc7b87e74f9` (sparse clones), Android and store pages fetched; mismatches are findings.
2. The frame's way (§2) checked step by step against `docs/app/README.md` §A and the library's source for both systems.
3. Each term checked for being explained before its first use; the derived release-pace sums recomputed.
4. The brief's six plan items each located on the page; nothing outside the brief changed (diff limited to the page, README line, line doc).
5. Findings in `docs/queue/REACT-NATIVE-AROUND-THE-PAGE-REVIEW/findings.md`: blockers append a fix row and its review; else "ready to merge: branch, commit". Not merged.

## Resume

2026-12-26 17:58 UTC: claimed. Next: the brief.

## Result

Done 12-26: blind review of `docs/app/evidence/shell-react-native.md` on `claude/shell-react-native` at 0a71b65ed (PR 1006); not ready to merge: three blockers, findings in `docs/queue/REACT-NATIVE-AROUND-THE-PAGE-REVIEW/findings.md`; REACT-NATIVE-AROUND-THE-PAGE-FIX and its review appended.
Held (each opened at the work's commits): every React Native, `react-native-webview` and WebKit quote and line; the release pace recomputed; the frame's way matches `docs/app/README.md` §A; React Native is on no step of it.
B1 (read + source): on iOS the library uses the default data store (`cacheEnabled` defaults to true), and `proxyConfigurations` on that store "override networking in all WKWebViews that use" it, so the proxy link is open with no patch; the page and the README line say iOS needs our own component.
B2 (source): Apple's Developer Program License Agreement §3.3.1 B allows downloaded interpreted code within limits; §5 cites only Guideline 2.5.2 and says no exception is named.
B3: `scripts/check_links.py` on the merged tree has 9 unresolved against the base's 4; the five are the page's outside-repository paths.
Minors m1–m6: terms used before explained (scheme, loopback, proxy, the door's key, cookie, Metro), the WebRTC link missing from §2, a method swap as a way round the patch, three citations.
Gate: only the repo steps run on a scratch merge (links, line-doc size 12 282 of 12 288, comment budget ok; personal-path red on the base already); documents only, CI did not run; no line doc changed (the output branch is not this review's).
In plain words: the page is right that React Native never touches the frames. But on the iPhone the ready-made web view can already take our proxy without changes, so the "we must write our own" conclusion is too strong; Apple does allow app code updates within limits; and five file references break the docs check. A short fix row corrects these.
