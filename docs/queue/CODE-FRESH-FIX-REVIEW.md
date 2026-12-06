state: done
started: 2026-12-06 06:07 UTC
heartbeat: 2026-12-06 06:24 UTC
by: wdYVdXN3
outputs: findings here; gate log CODE-FRESH-FIX-REVIEW/gate-quick.log; nothing pushed to claude/code-fresh; not merged (the owner's choice)
## Resume

Done. No blocker. PR 502 (claude/code-fresh at e18f7b12b) waits for the owner's choice of the key.
## Result

Reviewed `claude/code-fresh` 1f4c938eb..e18f7b12b (draft PR 502 into `claude/release-2026-12-07`), the diff whole: 4 files.

1. **B1 closed** (*measured*). `client-key.sh` writes `sub_filter_last_modified off`; `client-key.test.mjs` stamps every file with
   one date across both deploys. Here: the test passes on e18f7b12b; with `on` restored it fails (`actual: 'one', expected: 'two'`);
   with the line deleted (nginx's default) it passes. The page's headers probed on the test's site: `off` sends neither
   `Last-Modified` nor `ETag` (only `Cache-Control: no-cache`); `on` sends both (`W/"..."`).
2. **The old test was not a reliable guard either**: CODE-FRESH's test (at 1f4c938eb) run here against `on` failed once (one run),
   its two deploys falling in one second; the fixed date removes that dependence on timing.
3. **Source checked** (nginx, ngx_http_sub_module, read 2026-12-06), verbatim: "Allows preserving the “Last-Modified” header field
   from the original response during replacement to facilitate response caching. By default, the header field is removed as
   contents of the response are modified during processing." Default `off`: matches the evidence file.
4. **Nothing else changed**: the script (one word and one comment line, `stale-client-code.md` pointer), the test, the evidence
   file's new §2026-12-06 subsection, `docs/lines/client.md`. Comment budget ok.
5. **Nit**: the evidence file names a queue row (`CODE-FRESH-REVIEW (B1)`), which CLAUDE.md §Docs keeps out of `docs/`; the file
   already carried two before this fix. Not blocking. The 3 346 B / 855 B costs not re-measured (the author's, *measured* there).
6. **Gate `--quick`**: OK in 773 s, 57 steps, on e18f7b12b (`CODE-FRESH-FIX-REVIEW/gate-quick.log`); skipped by name: the
   ingest's build (DICOM to .sbnd, optimal quality, native decode, two ingests), lavapipe and Xvfb (native painter and window),
   the stacks' fixtures, the viewer's cross-codec arm and Firefox, and the decoders' rebuild (`--quick`).
7. **Fixtures and limits**: the test's scratch site (a page, a module, a module worker and its import); nginx 1.24.0 (Ubuntu),
   headless Chromium from Playwright; the image's nginx 1.29 (Alpine) not run; the viewer not opened over the keyed site.

**For the owner, in plain words.** The fix does what the review asked. The server no longer tells a browser "the page has not
changed" based on the page file alone; it simply sends the small page (about 3 KB compressed) every time, so a browser always
learns the current build key and loads the current code. I checked it by turning the old setting back on: the test then fails
exactly as the review predicted, and passes again with the fix. The whole quick gate is green. Nothing is merged: which way the
client's code is kept fresh is still your choice (PR 502).
