state: done
started: 2026-12-06 05:11 UTC
heartbeat: 2026-12-06 05:42 UTC
by: iQDbgBeT
outputs: findings here; CODE-FRESH-FIX and CODE-FRESH-FIX-REVIEW appended to docs/queue-2026-11-30.md; nothing pushed to claude/code-fresh; not merged
## Result

Reviewed `claude/code-fresh` at `1f4c938eb` (draft PR 502 into `claude/release-2026-12-07`), the diff whole (15 files).

1. **B1 (blocker, measured)**: `deploy/nginx/client-key.sh` writes `sub_filter_last_modified on`. nginx then keeps the page's
   Last-Modified and a weak ETag of the file, and its not-modified filter, which runs before the substitution, answers a
   revalidation 304 from the file's own mtime and size. A deploy that changes the key while `index.html` keeps its bytes and mtime
   leaves the browser on the page naming the old key; it runs the old code from its `expires max` copies, and a file it never cached
   answers 404. **Probe**: CODE-FRESH's own test with every file touched to one fixed date instead of "-30 days" fails
   (`actual: 'one', expected: 'two'`); with `sub_filter_last_modified off` the probe and the original test pass.
   **When it happens in the image (*derived*, not built: no container runtime)**: `web-files.sh` copies with `cp -R`, so the page's
   mtime is the bundles stage's run; a change that rebuilds only the wasm stage (`common/`, `server/`, `carrier/`, `patched/`, ...,
   which change `transport_wasm_bg.wasm` and so the key) leaves the bundles layer cached and the page's validators the same.
   The test passes today only because each deploy touches the page to a new second.
2. **Read and held**: every product script names its code relative to itself (the two HTML pages quote `"/client/` throughout, which
   the `sub_filter` reaches; no TS or WASM source names `/client/`; the `.mjs` hits are test files, not served); the keyed location
   inherits the isolation headers, the CSP, `types` and gzip; `^~` keeps the regex locations off it; `check_equivalence.sh` compares
   the keyed bytes and headers and refuses another key.
3. **Nit** (not blocking): an HTML file fetched under the keyed path gets both `Cache-Control: no-cache` (the server's map) and
   `max-age` (`expires`); the product never asks one there.
4. **Run here**: `client-key.test.mjs` OK; `list.test.mjs` OK; `web-files_test.sh` OK, and its mutant (head.js's `"/client/decode"`
   back) fails it. `scripts/gate.sh --quick` **not run whole**: this container lacks the WASM client's build (prerequisites step,
   exit 2); the author's gate `--quick` at the same commit is in `CODE-FRESH/gate-quick.log`. The fix row runs it.
5. **Fixtures and limits**: CODE-FRESH's scratch site (a page, a module, a module worker and its import); nginx 1.24.0 (Ubuntu, with
   `http_sub_module`), headless Chromium from Playwright; the image's nginx 1.29 (Alpine) not run; the image's mtimes derived from
   `Containerfile` and `web-files.sh`, not observed.

**For the owner, in plain words.** The build key works as designed when the page file itself changes on a deploy. But nginx is
told to keep the page's "last changed" date and fingerprint after rewriting it, and it answers a browser's "has the page changed?"
from those, before it rewrites anything. So when a deploy changes the code but not the page file (which happens when only the
Rust-built WASM client changes), the server says "unchanged", the browser keeps the old page pointing at the old key, and it runs
last week's code from its permanent copies, the exact problem the change is meant to cure. One word fixes it (`off`: the page is sent
whole on every open, a few kilobytes, instead of a "not changed" answer); the fix row also makes the test catch it. Nothing else
blocks.
