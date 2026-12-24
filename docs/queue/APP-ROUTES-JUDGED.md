state: done
started: 2026-12-24 02:11 UTC
heartbeat: 2026-12-24 02:23 UTC
by: ps3A1tYm
outputs: claude/app-options 05d449dd9, draft PR 707

## Resume

2026-12-24 02:19 UTC: raw rows pushed 276cc2535 (docs/app/evidence/routes-compared/). Next: write docs/app/evidence/routes-compared.md, README line, line doc; append the runner row; PR 707 body
2026-12-24 02:16 UTC: sources gathered in session scratch (deps.dev, osv.dev, git log of 30 repos since 2025-12-24, store and support pages); lines recounted at release-v0 8d8f81d40. Next: write docs/app/evidence/routes-compared.md, README line, line doc, push, PR 707 body
2026-12-24 02:11 UTC: taken 02:15; on claude/app-options (PR 707). Next: read WA §3/§5/§9, NATIVE-LOAD-RUN, gather deps' facts by gh api and official pages, write docs/app/evidence/routes-compared.md
2026-12-24 02:11 UTC: claimed. Next: the brief.

## Result

Done, read and not run: `docs/app/evidence/routes-compared.md` on `claude/app-options` `05d449dd9` (PR 707 updated, draft, not merged); raw rows in `docs/app/evidence/routes-compared/`; front page and `docs/lines/app.md` in step.
* One comparison, a row per way and sub-option of the front page (20 rows; every other §9 way mapped to the row it varies or out by its source): kept and rewritten (counted at release-v0 `8d8f81d40`: the page 6 071 lines), transport and its server cost, copies and change behaviour (cited from *WA*), each dependency's licence, maintainer, latest release, a year's committers, OSV advisories and fix path, App Store and Play rules quoted, exposure, what breaks it, code bases.
* Server cost (*measured*, NATIVE-LOAD-RUN; runners, kernel link, N ≤ 16): any QUIC 6–13 × the WebSocket's process CPU a MB, ~16 MB a session against 8.4–9.5. The phone's processor and memory: not measured for any way.
* Found: the React Native trial pins 0.81.6, now "Unsupported" (lab only, no product code: nothing to do); `wtransport` and `ring` under one person's account; quinn-proto had 10 advisories in 2026, none open at our patched 0.11.19 (the gate already audits patched crates).
* Appended: APP-CLIENT-COST-EMULATED and its review (the app's memory and CPU, page kept vs Compose vs Chrome, one emulator, ratios only). Phone checks listed for the owner in §9.
* Fixtures and limits: registry and repository state on 2026-12-24; committers are names, not people; Apple's CVE counts approximate; no phone, no iOS change.
* Gate: stops at its prerequisites here (no WASM build); comment budget, links (3 unresolved, already on base) and line-doc size on a scratch merge pass.
* Plain words: every way into an app is mapped, but only our server's cost is measured; keeping the whole viewer means showing our page in the phone's web view, which the platforms update on their own schedule; every other way is a second viewer to keep and moves encryption checks and decoders into our app.
* Owner: whether to run the phone checks listed in §9 (the three arms' memory and battery on one phone; a change with a frame on the wire; an iPhone change).
