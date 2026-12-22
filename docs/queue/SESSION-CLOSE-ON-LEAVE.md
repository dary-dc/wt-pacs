state: done
started: 2026-12-22 23:32 UTC
heartbeat: 2026-12-22 23:49 UTC
by: 9XwdVL8e
outputs: claude/session-close-on-leave 979ffb86f, PR 690

## Resume

2026-12-22 23:47 UTC: 979ffb86f pushed, draft PR 690. Gate --quick stopped at prerequisites (no wasm-pack/wasm32 target here for the WASM client): running --quick --no-browser; CI runs the browser steps. Next: gate log to ledger, done.
2026-12-22 23:46 UTC: a95d4817a pushed: docs. Next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/SESSION-CLOSE-ON-LEAVE/gate.log, then draft PR into claude/release-v0, done.
2026-12-22 23:45 UTC: c2c3482f4 pushed: pagehide fix; --leave green 3/3 under 141 and 159 interleaved. Next: docs (admission.md §2026-12-22, client/README §The viewer, design line), line doc, gate --quick, draft PR into claude/release-v0.
2026-12-22 23:41 UTC: 67dd7408e pushed: --leave red under Chromium 141.0.7390.37 (both ways: Opening handshake failed 1 s after), green under Chrome for Testing 159; in run_check.sh. Next: pagehide closes the view in viewer.js; bfcache source; rerun both browsers; README §The viewer + admission.md dated section.
2026-12-22 23:33 UTC: 013bd74f9 pushed: check.mjs --leave (not yet run). Next: release build, run --leave under Chromium 141 (playwright@1.56.1 into scratchpad, CHROME_PATH) expecting red, then pagehide fix in viewer.js.
2026-12-22 23:33 UTC: Claimed; branch claude/session-close-on-leave from release-v0 524e57ed0 (not pushed yet); Chromium 141 got via playwright@1.56.1 into the scratchpad. Next: a --leave arm in client/viewer/check.mjs that fails at release-v0 under 141.
2026-12-22 23:32 UTC: claimed. Next: the brief.

## Result

Done. `claude/session-close-on-leave` 979ffb86f, draft PR 690 into `claude/release-v0`; review SESSION-CLOSE-ON-LEAVE-REVIEW next.
Check first (013bd74f9, 67dd7408e): `check.mjs --leave`, server at one place an address, a reader's page (no ?check=1) left or its tab closed, a fresh-profile page 1 s later must fill. Measured: red at 524e57ed0 under Chromium 141.0.7390.37 (playwright 1.56.1's, the CI's), both ways, "Opening handshake failed"; green under Chrome for Testing 159.
Fix (option a): `pagehide` closes the view, and `View.close()` posts `close` to each downloader itself; the close through the view worker alone stayed red under 141 (2 runs). With it: green 3 of 3 under each browser, interleaved; --cine, --fill 0, --phones, --tabs, --strip, level, finger and series checks green under 141.
Back-forward cache (source, not measured: headless playwright restored no page, a plain one included): Chromium's back_forward_cache_features_browsertest.cc caches a page whose WebTransport is closed in pagehide and not one with it open, so the page never had the cache; a page restored now reloads (`pageshow` persisted).
Fixtures: 4-core cloud container, loopback, the gate's 3-frame grey-16 series, TS client; other engines not run; the place's return not timed under 1 s; a reader's reopen wait not timed (the close runs on the page left).
Not run here: scripts/gate.sh stops at its prerequisites (no wasm-pack or wasm32 target for the WASM client): CI's run owed. Comment budget ok.
Docs: admission.md §2026-12-22 (with the 12-16 section corrected in place), client/README §The viewer, client design Rules, lines/client.md.
For the owner: an older Chrome kept a left page's connection open about half a minute and the server counted it against the reader's address; the page now hangs up as the reader leaves, and going back reloads it as before.
