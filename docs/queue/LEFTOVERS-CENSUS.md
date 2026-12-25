state: done
started: 2026-12-25 00:40 UTC
heartbeat: 2026-12-25 00:53 UTC
by: YbS8hxh8
outputs: claude/leftovers-census f012a120e, draft PR 851

## Resume

2026-12-25 00:51 UTC: Page pushed: claude/leftovers-census 8a41b6821 docs/lab-only-in-the-product.md. Next: verify claims (lines), line doc release.md, glossary check, gate --quick, draft PR, fix row appended held
2026-12-25 00:43 UTC: Reading done (paths-inventory, surface-census, isolation-need, decode README, decision.md §7). Next: write docs/leftovers-census.md on claude/leftovers-census, push
2026-12-25 00:41 UTC: Claimed; branch claude/leftovers-census from release-v0 2b7610d05. Next: census part (1) threads/shared pixels, then (2) the tree; page docs/leftovers-census.md
2026-12-25 00:40 UTC: claimed. Next: the brief.

## Result

Done. `docs/lab-only-in-the-product.md` on `claude/leftovers-census` f012a120e, draft PR 851 into `claude/release-v0`; docs only, nothing removed.
Threads on one frame (read): nobody in the product sets them; shipped dav1d and OpenJPH are single-threaded, their glue names no SharedArrayBuffer/Atomics/pthread. Left in the product for the lab: `d.threads ?? 1` (av1-dav1d.js:16) and `mainScriptUrlOrBlob` (av1-dav1d.js:15, htj2k.js:38; also the contract's flip-glue.js channel).
Gain (measured, desktop headless Chromium, 4 cores): 17–30 % off one frame ≥ 1914×2572 with a lab OpenJPH patch the product does not carry; a fill < 3 %; dav1d ×1.00 without tiles and the ingest writes none. Not shown on a phone; on the iPhone app's page possibly unreachable (derived, PR 841).
Shared pixels: kept until the phone sitting's cell M (pre-registered). Isolation headers: still the owner's (isolation-need); no product use found.
Rest of the tree: `--fill-resumes-after-asks`, `--hold-sessions`, `--advise-tile-names` have no runner (searched over the tree and 225 open branches); the rest has a user, a pending row, or is cited from paths-inventory, surface-census, decision.md §7.
Carried into the app routes: only the iOS page's threads work (IOS-PAGE-THREADS, its RUN in flight, its FIX held). IOS-PAGE-THREADS-FIX and its review re-marked: not run unless the owner asks for a threaded decoder.
Fix rows: folded into SIMPLIFY-NOW as steps 4–5 (same files), held with it. Dav1d README's stale isolation line corrected in place.
Fixtures and limits: no run; code at 2b7610d05; gains from their pages, none from a phone; "last edit" is not a run date.
Gate: --quick stops at prerequisites (no WASM pkg); repo steps by hand green but 3 unresolved links in untouched files; CI did not run. Log: docs/queue/LEFTOVERS-CENSUS/gate.log.
Plain words: the product never splits one image over several threads; the lab built it, the product kept two tiny hooks, and they can go. It helped only one huge image on a desktop, barely a whole series, never tested on a phone.
Owner decisions: yes to SIMPLIFY-NOW with steps 4–5; whether the iOS threads simulator run continues.
