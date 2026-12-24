state: done
started: 2026-12-24 21:22 UTC
heartbeat: 2026-12-24 21:27 UTC
by: RANtnaBs
outputs: claude/app-on-computers 65330a87b, PR 831

## Resume

2026-12-24 21:27 UTC: Page written and pushed at 3c8146065 (docs/app/evidence/app-on-computers.md, README goal+Open 7, line doc). Next: gate --quick --no-browser, draft PR into claude/app-options, ledger done.
2026-12-24 21:23 UTC: Branch claude/app-on-computers = release-v0 c5089e005 + app-options 3c34c7426 merged (1ea89f688), pushed. Next: fetch official pages (Electron, Tauri, WebView2, WKWebView, Mac Catalyst/iPad on Mac, WSA end, Chrome local network access, Gatekeeper/notarization, MSIX), write docs/app/evidence/app-on-computers.md, README line, line doc, draft PR into claude/app-options.
2026-12-24 21:22 UTC: claimed. Next: the brief.

## Result

Done. `docs/app/evidence/app-on-computers.md` is on `claude/app-on-computers` as draft PR 831 into `claude/app-options`. It is theory only, quoting 15 official pages fetched 2026-12-24.
It frames seven ways: Electron, Tauri 2, the system web view held directly, a browser with a local program, the phone's app on the computer, none in version 1, and the browser kept.
The findings:
- A computer needs no native part for the network (theory: wired workstations do not change network; laptops change rarely, and the page's re-dial covers it).
- Electron ships the Chromium in which every row of the page is measured, on Windows, macOS and Linux, and its page dials by itself.
- Tauri is small and written in Rust. On a Mac it brings Safari's paint hold (measured on runners' virtual GPUs); on Linux, WebKitGTK leaves the page's shared memory off (measured), so the page does not run there as shipped.
- An iPad app runs on Apple-silicon Macs unmodified. Android on Windows ended 2025-03-05.
- A local program behind a browser hits Chrome's local-network permission prompt.
- Keeping the browser adds no code; its cost is supporting a second product.
Fixtures and limits: no Mac, Windows machine, managed computer or count of readers' devices. The quotations were extracted by a model and must be checked word for word before they are cited again.
No defect found, so no fix row.
Gate: stops at the WASM prerequisite (wasm-pack is not in the container); the line-doc size step passed by hand.
In plain words: computers can wait for the phones. Electron is the safe engine and Tauri the small one; the choice depends on which language the phone's network part is written in.
Owner decision (provisional): decide computers after the phone's network part, before the web viewer is retired; then Electron on Windows first, or Tauri if the phone's part is Rust.
