state: done
started: 2026-12-23 01:09 UTC
heartbeat: 2026-12-23 01:12 UTC
by: 5yLQuwEE
outputs: claude/app-frameworks, 67bb35c3d, PR 671

## Resume

2026-12-23 01:11 UTC: pushed 67bb35c3d on claude/app-frameworks (all findings fixed, quotes A25-A30 matched); next: gate --quick --no-browser, then ledger.py done
2026-12-23 01:09 UTC: claimed; checked out claude/app-frameworks at 1cf44dde3; next: re-fetch the findings' quotes into scratch, then edit docs/native/evidence/app-frameworks.md per B1, M1, M2, m1, m2, n1
2026-12-23 01:09 UTC: claimed. Next: the brief.

## Result

Done: `docs/native/evidence/app-frameworks.md` corrected in place on `claude/app-frameworks` at 67bb35c3d (draft PR 671, body updated), text only; `docs/lines/native.md` updated.
B1: the host's equivalence now stated per framework by the app's scheme (ios-shell.md i3, i4): a thin app and Compose (holds the WKWebView) reach it; Flutter through flutter_inappwebview's `resourceCustomSchemes` (community, A26), first-party not read; React Native's package names no scheme handler (A1, A25: not found), so `file://`, `https` (relay blocked) or a native module of ours. §The answer, §2, §4, a new §5 row and §6 changed; nothing eliminated.
M1: Expo DOM components in §2, §5 and §The answer (A27, with its `file://` release builds). M2: react-native-webgpu (A28, community) as a second 12-bit paint path, `r16uint` theory and not found in the package.
m1: Flutter's texture copy relabelled theory, its 32BGRA and 8-bit 4:2:0 formats named (A29). m2: Kotlin/Native C interop, "in Beta" (A30), beside UniFFI. n1: viewer 1 453 lines (.js/.html not tests or checks), 4 460 all.
Every new quote (10, A25–A30) re-fetched 2026-12-23 and matched by script. Nothing else changed.
Fixtures and limits: read only; nothing built, run or measured. Gate: not run here: its prerequisites step stops on the unbuilt WASM client in this container (text-only change); CI's run is the record.
For the owner: the review was right that "the four frameworks are one host" was too strong. On iPhone our page has to come from the app's own address to reach the network part; Compose and a plain app can do that, Flutter through a community add-on, and React Native only with a small native piece we would write (or a file-loaded page, untried). Nothing is ruled out; the next step is the second review.
