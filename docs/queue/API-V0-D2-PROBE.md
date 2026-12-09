state: done
started: 2026-12-09 11:46 UTC
heartbeat: 2026-12-09 12:45 UTC
by: pkQr4ydG
outputs: claude/api-v0-d2 deb80c254 (from claude/release-v0 5ae01d87e): a3907b5fb tick out; 26f976163 + 825e589f9 the lab door; 281f35ae1 valueAt out; docs/client/evidence/view-lab-door.md with raw/view-lab-door/ (gate recaps, lab-run.mjs and its rows); docs/lines/client.md; docs/design/api-v0.md §4 a dated line; no PR, not merged (the owner reads it)
## Resume
Done 2026-12-09 12:45 UTC. Nothing to resume. Next: API-V0-D2-PROBE-REVIEW (a session that wrote none of it).
Environment note for the next cloud gate: the global playwright 1.56.1 wants chromium_headless_shell-1194, the container has 1243;
lab/page-open/stale-port.mjs (plain chromium.launch()) fails until a copy is made outside the repo:
mkdir -p /opt/pw-browsers/chromium_headless_shell-1194 && cd $_ && cp -as /opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64 chrome-linux && ln -s chrome-headless-shell chrome-linux/headless_shell && touch DEPENDENCIES_VALIDATED INSTALLATION_COMPLETE
## Result
D2's probe on `claude/api-v0-d2`, three steps, one commit each (evidence: `docs/client/evidence/view-lab-door.md` there):
* `tick` out (`a3907b5fb`, cherry-pick -x fa44282b1, clean): nothing broke.
* The lab door (`26f976163`, `825e589f9`): `View.lab(kind, args)` carries `ledger`, `check`, `cine`, `repaint`, `close`; anything else refused
  by name. `lab/viewer/hooks.js` (4 calls) and `levers.js` (1) moved. Broke only the comment budget at the first commit (fixed next).
  The door's test, 4 mutants killed. The constructor's `lab` and the worker's `CALLS` unchanged (the door is page-side; no second module).
* `valueAt` out of `View` and the worker (`281f35ae1`): nothing broke; `Controller.valueAt` kept (its tests; the planned measurement tools).
* Gate whole (docker rebuild included): OK on a3907b5fb, 825e589f9 and the tip a9db55f38, same 6 skips each; contract 244/244, viewer check
  whole on TS and WASM, perf counts 9 as baseline. `ledger` and `cine` (no gate step reaches them) run by an ad-hoc lab page: base and tip
  post the same result (3 exact frames, 14 boot stamps, cine 10 draws); with `cine` off the door, no result (mutant killed).
* Surface: View's public names 22 -> 16 (the page's 15 and `lab`); view.js 195 -> 174 lines.
* Fixtures and limits: one 4-vCPU container, headless Chromium (SwiftShader), the gate's 3-frame grey series; no Firefox, no real series; nothing timed.
* For the owner: `View` had seven names only the lab used; two are gone, five sit behind one `lab()` call that refuses everything else. The
  product page calls none of them, so it behaves as before; the gate is green after each step and the check still sees inside the worker.
  Decide V1 (keep the methods, drop `tick`) or V2 (this branch).
