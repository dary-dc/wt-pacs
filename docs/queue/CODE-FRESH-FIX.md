state: done
started: 2026-12-06 05:36 UTC
heartbeat: 2026-12-06 05:59 UTC
by: NrYxcydx
outputs: claude/code-fresh a52dd4497 (the fix), e18f7b12b (the client line); draft PR 502 into claude/release-2026-12-07; not merged
## Resume
Done. Next: CODE-FRESH-FIX-REVIEW (a session that wrote neither CODE-FRESH nor this fix).
## Result

Fixed B1 of `docs/queue/CODE-FRESH-REVIEW.md` on `claude/code-fresh` (from `1f4c938eb`).

1. **The fix**: `deploy/nginx/client-key.sh` writes `sub_filter_last_modified off` (nginx's default, written so the choice is
   visible, one comment line pointing at the evidence). Chosen over a validator that includes the key: that needs an `ETag` set
   by `add_header`, which drops the server's isolation headers at that level, and still meets the file's own `Last-Modified`.
2. **The test**: `client-key.test.mjs` stamps every file with one date (30 days before the run) across both deploys, so the page
   keeps its bytes and mtime and only the key moves. Mutants: `on` fails it (`actual: 'one', expected: 'two'`); the key held
   constant fails it; `off` passes; the line deleted passes (equivalent: the default).
3. **Cost, measured** (nginx 1.24 here, the release's real `client/` keyed, curl with gzip, a revalidation with the first
   answer's validators): `/` was a 304 with no body, now a 200 of 3 346 B gzip; `list.html` 304 -> 200 of 855 B. One request
   either way (*theory*); three segments, inside a 10-segment initial window (*derived*). Written in
   `docs/client/evidence/stale-client-code.md` §2026-12-06's new subsection; `docs/lines/client.md` updated.
4. **Gate `--quick`**: OK in 639 s on `e18f7b12b`, 57 steps (`CODE-FRESH-FIX/gate-quick.log`), its usual skips (ingest's build,
   lavapipe, fixtures). Prerequisites built here: the WASM client, OpenJPH and xxh3 vendors, `ingest/requirements.txt`; a first run
   stopped at ingest's `merge_test.py` for want of `xxhash` in this container, not the change.
5. **Fixtures and limits**: the test's scratch site (a page, a module, a module worker and its import); nginx 1.24 (Ubuntu) and
   headless Chromium from Playwright; the image's nginx 1.29 (Alpine) not run; the viewer not opened over the keyed site.

**For the owner, in plain words.** The build key now does what it promised in the case the review found. Before, nginx answered
"not changed" for the page whenever the page file itself had not changed, even if the code it points at had, so a browser could
keep running last week's code. Now the page carries no "last changed" stamp, so the browser simply asks for it whole each time it
opens: about 3.3 KB compressed, the same one request as before, too small to add a round trip. The test now reproduces the
failing case (same page file, new code) and catches it if the setting is turned back. Nothing merged: the choice of the key is yours.
