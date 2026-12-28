state: done
started: 2026-12-27 21:29 UTC
heartbeat: 2026-12-28 01:13 UTC
by: q4ytEMJM
outputs: claude/route-a-phone-kit-2 a3b295fe9, draft PR 1083 into claude/app-docs-gather; run 52194751341 (kit artifact)

## Resume

2026-12-28 01:03 UTC: 2026-12-28 01:03 UTC: run 52194751341 in its sitting; next: read it, done
2026-12-28 00:38 UTC: 2026-12-28 00:38 UTC: run 52194751341 at 6d56f8d28 running; result drafted; next: read it, done
2026-12-28 00:26 UTC: 2026-12-28 00:26 UTC: 6d56f8d28: run 52188828695 12/12 exact, proved both sides; latency reader removed; BROWSER-FRAMES fix row + review appended (0a325629d); PR 1083 body updated; run at 6d56f8d28 running (kit unchanged); next: read it, done
2026-12-27 23:56 UTC: 2026-12-27 23:56 UTC: run 52188828695 in its sitting; next: its rows into the doc's dry-run section, done
2026-12-27 23:36 UTC: 2026-12-27 23:36 UTC: b7e656bdb: draft PR 1083 into claude/app-docs-gather; dry-run section written from runs 52177998678 and 52182774965; run 52188828695 (86cb8ecf2) running for the wire proof and the browser's presents; next: its rows into the doc, done
2026-12-27 23:34 UTC: 2026-12-27 23:34 UTC: 86cb8ecf2: run 52182774965 (cfd424fa0) read: 10 of 12 counted visits proved app-side, wt unproved by the relay's appended log (fixed), capture empty (tshark's folder, fixed), presents' layer list format (fixed); debug sitting 4 of 4; rerun 52188828695 86cb8ecf2; next: its rows, results section, draft PR
2026-12-27 23:24 UTC: 2026-12-27 23:24 UTC: rerun 52182774965 at cfd424fa0 in its sitting since 22:56; next: rows, results section, draft PR
2026-12-27 22:56 UTC: 2026-12-27 22:56 UTC: rerun 52182774965 at cfd424fa0 building; first run's visits committed 8e86409da; next: its rows, results section, draft PR
2026-12-27 22:41 UTC: 2026-12-27 22:41 UTC: cfd424fa0: dry run 52177998678 read (whole visits all exact, burn's idle excess 3.07 s against its thread's 3.07; bugs: stale app cost results, empty capture, browser frames unseen by the frame timeline, canvas 1575 vs 1916, debug install) and fixed; rerun on cfd424fa0 next
2026-12-27 22:17 UTC: 2026-12-27 22:17 UTC: dry run 52177998678 at 246b55e1f in its sitting step (kit built); next: its rows (gh api artifacts route-a-phone-kit-2-dry-run), fix, results section, draft PR
2026-12-27 22:01 UTC: 2026-12-27 22:01 UTC: 246b55e1f: first dry run 52176177149 built the kit (release not debuggable, profileable; debug debuggable; both ABIs) and stopped at run.sh's mode; dry run 52177998678 at 246b55e1f running; next: read its rows, fix, results section, draft PR
2026-12-27 21:45 UTC: 2026-12-27 21:45 UTC: c2fb9f9f4: protocol docs/app/evidence/links-on-a-phone.md pushed before any run; kit lab/page-whole/phone; workflow route-a-phone-kit-2 dry run on the emulator started; next: read its run (gh api actions/runs?branch=claude/route-a-phone-kit-2), fix, rows, results section, line doc, draft PR into claude/app-docs-gather
2026-12-27 21:38 UTC: 2026-12-27 21:38 UTC: 8b1ff0912 on claude/route-a-phone-kit-2 (from route-a-app-shared-memory bdd11dd8e): Lab visits whole/cost, burn arm, external files, sample.sh/collect.py/cdp.py/frames.py; next: page host, build.sh, run.sh, read.py, workflow, protocol page
2026-12-27 21:29 UTC: claimed. Next: the brief.

## Result

Done. The protocol and the phone kit, no phone run: `docs/app/evidence/links-on-a-phone.md` (protocol pushed at `c2fb9f9f4` before any run), `lab/page-whole/phone/`, workflow `route-a-phone-kit-2` (artifact `route-a-phone-kit-2`: release and debug APKs, both ABIs), on `claude/route-a-phone-kit-2`, draft PR 1083 into `claude/app-docs-gather`, stacked on PR 1076; tip `a3b295fe9`.
* Arms in the one app: journal, port, ws, wt, and `burn` (journal plus a known 100 ms of processor a second and 64 MiB) as the sensitivity arm; Chrome Beta beside them. `run.sh` refuses any browser but Beta, Dev, Canary or the Chromium build. Release builds, not debuggable, profileable; a debug sitting once beside them. No `pm clear`: a warm visit first, the page's storage emptied after each visit.
* Read: processor by process and thread every 0.5 s, RSS and PSS, softirq stated out; start, fill, scroll, cine and idle apart; a 1 GiB cost visit. Frames: asked and painted by the page, shown by SurfaceFlinger's frame timeline. Each arm's predicted interval is derived with its sources. The bearable memory and energy are left to the owner.
* Dry runs (the last, 52194751341 at `6d56f8d28`, 12 of 12 and 4 of 4; its artifact is the kit): API 36 emulator, WebView 162, the snapshot's browser, one round, 256 MiB, behaviour only. Runs 52177998678 and 52182774965 found eight kit defects, each fixed (`docs` §The dry run). In run 52188828695 (`86cb8ecf2`), 12 of 12 counted visits were exact and proved by both the app's facts and the server's ALPN; the debug sitting was 4 of 4.
* Sensitivity on the emulator: start and idle within about 0.1 s, memory within 4 MiB. Scroll and cine are not resolved, because the emulator's processors saturate there.
* Owed, appended with its review: the browser's shown frames (ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES). The frame timeline and `--latency` see none of them. That latency reader is removed.
* Gate: `--quick --no-browser` stops at its prerequisites (no WASM build here). By hand on a scratch merge: comment budget, line-doc size, links (none new), `read_test.py` (tests mutated) are green. Personal paths has one more hit than the base, from PR 1076's `tshark.log`. CI's gate did not run.
* Fixtures: one emulator, one series `dbts_a1`, the server on the runner. No figure here is a phone's, and no earlier figure moves.
In plain words: the phone test is written and its tools are built and tried on an emulator. On a phone it can now tell whether one way of passing pictures inside the app costs less than another. It does this by first checking that it can see a small cost added on purpose. One piece is still missing: counting the frames Chrome actually shows on screen. That piece is queued. You will still need to say how much memory and battery use is acceptable.
