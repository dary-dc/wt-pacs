state: done
started: 2026-12-25 14:09 UTC
heartbeat: 2026-12-25 14:14 UTC
by: zLuMB2Qn
outputs: findings docs/queue/CHANNELS-DESKTOP-REVIEW/findings.md on claude/work-ledger; PR 875 not merged; CHANNELS-DESKTOP-FIX appended

## Plan

Decides: whether PR 875 (`claude/channels-desktop` 627525365, `docs/app/evidence/channels-desktop.md`) is ready to merge into `claude/page-native-channels`.
1. Re-open the sources of the three no-copy cells: CEF D20 (`include/cef_v8.h` at 0b90c4d83), Electron D6 and D7, WebView2 D10; each quote must be there, at that commit or page.
2. Every absence ("not found", "not used") re-searched at its source: Electron, WebView2, CEF and Qt WebEngine on phones; WebView2 shared buffer to a worker; wry's `PostSharedBufferToScript`; WebKitGTK WebTransport; WKWebView shared memory.
3. The claim that Tauri alone shares the page and the Rust core on five systems: read against Tauri's platforms and the other shells' pages (Electron, CEF, Qt WebView, Compose).
4. §Reviews: labels, scope, the other quotes spot-checked (D15, D18, D25, D26, D31, D33, D35, D36), nothing outside the brief changed, merged scratch-tree gate line-doc size step.
5. Findings in `docs/queue/CHANNELS-DESKTOP-REVIEW/findings.md`; end "ready to merge: branch, commit" or append fix rows.

## Resume

2026-12-25 14:12 UTC: Sources re-opened: D20, D6, D7, D9, D10, D12, D15-D18, D25, D26, D30-D36, Tauri README; candidate findings: Electron 0-copy omits contextIsolation; Tauri-alone sentence in plain prose drops 'no second language'; D32 quote iOS-only; WebKitGTK WebTransport absent in source. Next: diff of README and line doc, scratch merge, gate size step, findings.
2026-12-25 14:10 UTC: Plan pushed; re-opened D20 (CEF zero-copy holds), D6/D7/D9 (Electron 0-copy omits contextIsolation: candidate finding), D10/D12 (WebView2 holds, no worker shared buffer). Next: absences (D0, D19, D33, D25 grep, WebKitGTK WebTransport), Tauri five systems.
2026-12-25 14:09 UTC: claimed. Next: the brief.

## Result

Blind review of docs/app/evidence/channels-desktop.md (claude/channels-desktop 627525365, draft PR 875 into claude/page-native-channels); not merged, as the brief says.
Holds (source, re-read 2026-12-25 at the commits and pages named): CEF's zero-copy backing store (cef_v8.h l. 436-445, 603); WebView2's shared buffer to the main frame, stable from 1.0.1661.34; Electron's D6 and D7 quotes; every "not found" (Electron, WebView2, CEF and Qt WebEngine on phones; no shared buffer on any WebView2 worker class; no SharedBuffer in wry 135609ef; WKWebView shared memory per RL §7.2); Tauri on five systems (its README); some 20 other quotes verbatim.
B1: Electron's 0-copy cell needs context isolation off as well as the sandbox (on by default since Electron 12; else +1 through contextBridge): the answer, the tables, the README sentence and the owner's paragraph.
B2: "Tauri alone keeps the page and the Rust core" (README, owner's paragraph) drops answer 5's qualifier (no second language, one bridge): every web-view route keeps both.
m1 CEF's 0 only if our core writes into the store; m2 D32's quote is about iOS only; m3 WebKitGTK's WebTransport is absent in source, not just not found; m4 four new unresolved paths in the link check (7 against the base's 3).
Action: CHANNELS-DESKTOP-FIX and its review appended (docs/queue-measure-2026-12-22.md). Findings: docs/queue/CHANNELS-DESKTOP-REVIEW/findings.md.
Fixtures and limits: read only, nothing built or run; the gate stopped at its prerequisites here (no WASM build), its doc steps run by hand; CI did not run (PR not into claude/release-v0). No line doc: the row has no output branch.
For the owner: the desktop page's sources check out, but two of its headline sentences say more than they show. Electron can only hand a picture to the page with no copy if two of its protections are switched off, not one. And Tauri is not the only way to keep the page and our Rust core on every system; it is the only one that does it in one language with one bridge. Both are wording fixes, not new research.
