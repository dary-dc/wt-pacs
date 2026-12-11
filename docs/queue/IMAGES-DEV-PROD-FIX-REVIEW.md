state: done
started: 2026-12-11 00:36 UTC
heartbeat: 2026-12-11 00:37 UTC
by: vLUggStT
outputs: claude/images-dev-prod 5666712e3 (docs/lines/release.md, one clause); this file. Nothing built, nothing run, no PR. Gate not run: documents only
## Resume
2026-12-11 00:37 UTC: done. Nothing to resume.
2026-12-11 00:36 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled, H3-ASK-FILL-RUN blocked so its review waits, HOST-LOCK held by TCP-WAYS-RUN so H2-ARM-RUN waits; docs/queue-client-2026-12-09.md: this row, IMAGES-DEV-PROD-FIX done 00:32 by e53qi4BQ). This session wrote none of IMAGES-DEV-PROD, its review or its fix.
## Result

Read: `claude/work-ledger` e3f449716 (the fix's one commit: `docs/queue/IMAGES-DEV-PROD.md` only, 39 lines added, one split) against
`docs/queue/IMAGES-DEV-PROD-REVIEW.md` §Result, each claim re-read at `claude/release-v0` `62a084283`. Fixtures: none; nothing built, run or timed.

1. **B1 closed (read)**: the 10-16 words quoted verbatim, matching `docs/CLIENTS.md` lines 461-465; framed as a reversal; the
   `CLIENT=wasm` break holds (`compose.yml` passes `CLIENT` to `server` and `exact`; `server-start.sh` lines 24-34 write it into the
   transport file, through `.dev-transport.json` renamed to `dev-transport.json`); recommendation "prod keeps `wasm`" in item 10 and the plain words.
2. **M1 closed (read)**: `check.mjs` line 104 routes `**/lab/**` under `--url`, in `chromium()` only; the Firefox branch of `open()` spawns the
   browser with no route; `exact.mjs` adds `overlay` to a `?series[&client]` URL, none in `head.js` line 5's `asked`.
3. **m1 closed (read)**: `server_start_test.sh` line 64 compares the prebuilt stage with the Containerfile's; `build-arm64.sh` line 22's
   `cargo build` has no features; `compose.yml` line 3's `x-build` args carry `SERVER_FEATURES`, so `WEB_SET` belongs there.
4. **m2 closed (derived, as labelled)**: CSP `connect-src 'self' ${WT_ORIGINS}` (template line 51); `levers.js` lines 31-34 fetch `?metadata`,
   dial `?wt`, post to `?post`; the rest of `asked` makes no connection.
5. **n1 closed (read)**: `cc_trace.rs` lines 229-234.
6. Nothing else changed: the diff adds only dated correction lines; the old text is kept.

No blocker. **n1 (nit)**: item 4's correction sits mid-paragraph, so the old "Whether compiled-in-but-off code costs ..." sentence now
reads after it; a reader can still tell old from new by the italic date. Not worth a fix row.

**For the owner, in plain prose.** The fix did what its review asked: the proposal for dev and prod images now shows you your own
October word, "We want two product clients", beside the newer "one candidate per seam", and says that dropping the WASM client from
prod would reverse that word and break the switch to it by a restart. Its smaller corrections are each true of the code. The one
decision still yours: keep the WASM client in the prod image (the recommendation), or reverse the October word.
