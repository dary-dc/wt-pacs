state: done
started: 2026-12-27 17:14 UTC
heartbeat: 2026-12-27 17:18 UTC
by: xJa9RK3t
outputs: claude/route-a-phone-cost-joined, 602b2245ec, draft PR 1069 into claude/app-docs-gather

## Resume

2026-12-27 17:17 UTC: 602b2245ec pushed on claude/route-a-phone-cost-joined (README gap 1, §Results row, line doc 12 286 B). Next: gate --quick --no-browser, draft PR into claude/app-docs-gather, done
2026-12-27 17:15 UTC: branch claude/route-a-phone-cost-joined pushed at app-docs-gather's tip; next: README gap 1, §Results row, the 1.21/1.82 row's pointer, plain words, line doc, then draft PR into claude/app-docs-gather
2026-12-27 17:14 UTC: claimed. Next: the brief.

## Result

Text only, nothing run on a phone or the lab host. `docs/app/README.md` on `claude/route-a-phone-cost-joined` at `602b2245ec`, draft PR 1069 into `claude/app-docs-gather`.
* §Results: a new row, A's cost on one S23, every figure from the record as ROUTE-A-PHONE-COST-FIX corrects it (`207e9c8782`): 28 of 28 exact, none killed; (a) ÷ (c) 0.90 (0.85–0.93) peak, 0.93 (0.88–0.99) processor; (a) ÷ (d) 1.33 (1.31–1.37), 1.83 (1.71–1.91); (a) ÷ (b) 1.01 and 1.01; after 15 s (a) − (b) 7 MiB (−2.7 to 48.4); bytes 1.05/1.04/1.14/1.33 × each byte needed; the protocol (`1458f17e7d`, pushed before the first counted visit) reads "stands". Measured.
* Its limits beside it: the loopback WebSocket arm (no upper bound on memory), Compose a trial and no whole viewer, the 2.2 s sampled peak (a post-fill transient read once: no (a) − (b) at peak, no 0.9 edge; the bounds carried by the derived 474–576 / 633–684 MiB margin). The review's m1 ("27 of 28" as transients) not carried.
* The 1.21 × / 1.82 × row points to it; gap 1 marked measured with what stays open (shared-memory link, long session, slow or lossy link, a phone with less memory); owner's choice 1, §What is not in yet and §In plain words follow. No viability word above §Results changed.
* `docs/lines/app.md` updated, trimmed to 12 286 bytes (limit 12 288).
Gate: `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container (the WASM client's build missing; not installed by rule). Run by hand: comment budget, line-doc size, links (the base's same 3 unresolved, none new), personal paths (red on the base's committed emulator and simulator logs, identical with and without this change). CI did not run.
Fixtures: one S23 (Android 16), one series `dbts_a1`, one 5 GHz Wi-Fi at close range, one day, cold visits, memory read about every 2.2 s, WebView 159, Chrome Beta 161.
For the owner, in plain words: the app page now says what the way you asked for first costs on your Android phone, measured with our network code inside the app: about what Chrome costs (a little less), a third more memory than the small native trial and almost twice its processor, and the same as the web view's own network code. It passed every pre-written test that could have failed it. It does not yet say anything about a long session, a slow network, a smaller phone, the other link through shared memory, or the iPhone.
