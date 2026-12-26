state: done
started: 2026-12-26 17:48 UTC
heartbeat: 2026-12-26 17:53 UTC
by: wLDHxeK7
outputs: claude/work-ledger c0de24c7b (findings, fix rows, holds); PR 1010 reviewed, not merged

## Plan

Under review: `claude/which-toolkits-run-our-page` at `ef3b0ed79` (PR 1010 into `claude/app-docs-gather`), the page
`docs/app/evidence/which-toolkits-run-our-page.md` against its brief's six-step plan.
1. The page's list of what our page asks of a browser, checked against `client/` at the release's tip (grep for each API).
2. Every "runs as it is" and every "cannot" cell opened at its cited source; a quote not found there, or a cell with no source, is a finding.
3. A web view hidden inside a component (Expo DOM, Lynx, NativeScript, Valdi, WebF and others) checked for each "runs itself"/"runs part" class.
4. An own search for a missed candidate, the words written down.
5. The shell rows: which of FLUTTER-SHELL, CAPACITOR-SHELL, COMPOSE-SHELL, MAUI-SHELL still decide something; the others marked held, their reviews out of APP-ROUTES-JOINED's needs (a queue-file edit on the ledger).
Findings in `docs/queue/WHICH-TOOLKITS-RUN-OUR-PAGE-REVIEW/findings.md`; ends "ready to merge" or fix rows appended. Not merged.

## Resume

2026-12-26 17:51 UTC: client/ checked, own search done (Cefrium missed, verified at cefrium.com); waiting on the source check; next: findings.md, hold marks, fix rows
2026-12-26 17:49 UTC: plan pushed; reviewing ef3b0ed79 (PR 1010): sources opened, client/ checked, own search; next: findings.md under docs/queue/WHICH-TOOLKITS-RUN-OUR-PAGE-REVIEW/ on the ledger
2026-12-26 17:48 UTC: claimed. Next: the brief.

## Result

Done: `ef3b0ed79` on `claude/which-toolkits-run-our-page` (PR 1010) is **not ready to merge**. It was read, not run. The findings are in `docs/queue/WHICH-TOOLKITS-RUN-OUR-PAGE-REVIEW/findings.md`, and the fix rows WHICH-TOOLKITS-RUN-OUR-PAGE-FIX and its review are appended.
* B1: the page missed Cefrium, a port of the Chromium Embedded Framework to Android (LGPL, SDK 0.24.0). The page says CEF has "no phone build"; Cefrium refutes that. On Android it is a bundled engine whose upstream has WebTransport, the need GeckoView lacks.
* B2: the "1 325 lines" are not the planner. They leave out `controller.js` (425 lines), and most of the count is telemetry.
* M1: the "X in Hermes" cell for WebAssembly is out of date. Hermes' creator announced an interpreted Wasm preview on 2026-02-17, without SIMD.
* M2: Android's JavaScriptEngine runs on the installed WebView's engine. Node.js on phones packs the page rather than running part of it.
* M3: the list of needs drops n10, n14, n25, n28, n32 and n35, and the table has no P10 column.
* M4: some cells marked "runs as it is" give no source.
* Checked: every quote listed under "Checked" in the findings holds. Every item P1 to P10 was found in `client/`. The packers' classes and the iPhone answer hold.
* Shells: only CAPACITOR-SHELL still decides something. FLUTTER-, COMPOSE- and MAUI-SHELL (and their reviews) are **held**, and their reviews are out of APP-ROUTES-JOINED's needs.
For the owner: the page's main answer holds. Nothing runs our whole page by itself on an iPhone, and the frameworks only pack it or run a small part. Two things need correcting: a missed Android engine that brings its own Chromium, and a size given for "what is left" that measures the wrong code. Three of the four shell trials are now held, because they would only re-test the same web view.
