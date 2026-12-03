## Review (SEVERAL-SERIES-REVIEW, blind, 2026-12-03): one blocker, not merged

**B1 (blocker). Under `EVERY_SERIES` the page without `?series=` cannot read its transport file in the image.**
`deploy/server-start.sh` sets `umask 077`; its new branch copies `/run/wt-pacs/$SERIES/dev-transport.json` to
`/run/wt-pacs/dev-transport.json` with `cp`, so the copy is written `0600` and owned by uid 10001. The web container's
nginx reads that volume as another user, so `/wt/dev-transport.json` answers 403 and `/` refuses to open. The branch
without `EVERY_SERIES` does `chmod 0644` for exactly this reason, and `scripts/series-root.sh` sets `umask 022` for the
per-id files for the same reason. *Measured*, two ways. First, the start script with its paths moved, as `deploy/server_start_test.sh` moves them:
`EVERY_SERIES=1 SERIES=b2` leaves `dev-transport.json` at 600, while `b2/dev-transport.json`, `b2/metadata.json` and
`index.json` are 644. Without `EVERY_SERIES` the file is 644. Second, those files owned by uid 10001 and served by a
local nginx 1.24 whose workers run as `nobody`, with the template's two locations: `/wt/dev-transport.json` answers
**403** and `/wt/b2/dev-transport.json` 200. After `chmod 0644` the first answers 200. Script:
`claude/work-ledger:docs/queue/SEVERAL-SERIES-REVIEW/b1.sh`.

That the image's nginx 1.29 workers run as its `nginx` user is *theory*: the official image's `nginx.conf`, not read
here. The image was not built, because Docker Hub answered 429 Too Many Requests. `server_start_test.sh` checks the
file's content, not whether another user can read it, so it stays green with the bug.
Fix: `chmod 0644` the copy before the `mv`, as the other branch does, and a check in
`server_start_test.sh` that the default transport file is `644`, mutated (drop the `chmod`).

Not blockers:

* **N1.** Turning `EVERY_SERIES` off again leaves the per-id directories and `index.json` in the `transport` volume, which
  is named and persists. nginx then still lists and serves them, and a `?series=<old id>` page dials the one-series
  server, which never reads the path. It would get the other series' frames against the old metadata, and is then
  refused as "series changed" or by the frame check, not shown wrong. Clearing the volume on every start, not only
  under `EVERY_SERIES`, closes it. That is one line moved, and the fix row may take it.
* **N2.** `scripts/series-root.sh`'s id check (1 to 22 of `[A-Za-z0-9_-]`) is tested by nothing. A mutant that drops it
  (`if false`) passes every test, since every fixture id is valid. A test with an id of 23 characters and a dotted id,
  both skipped by name, would cover it.
* **N3.** `dev-server.py`'s `BY_ID` uses Python's `\w`, which matches non-ASCII letters, where the page, nginx and
  `series-root.sh` take ASCII only. It is harmless (nothing is written under such a name), but `[A-Za-z0-9_-]` would
  say the same thing in all four places.

Checked and holding:

* **The page without `?series=`.** `head.js` fetches the same two strings the HTML preloads, so the preloads still
  match. The only change on that path is the `ok` check before `json()`.
* **Bad ids are refused before any fetch.** That covers `a.b`, `../x`, `x/y` (also `%2F`-encoded, since
  `URLSearchParams` decodes first) and the empty `?series=`. JS's `\w` without `u` is ASCII. An unknown id is refused
  with the path that answered 404.
* **Only the listed series' files are reachable.** On nginx, the exact locations still win over the two new regex
  ones, an id cannot spell `.` or `/`, and the bundle links under `root/` are matched by no location. On `dev-server.py`,
  `by_id` serves only `index.json` and the two files one level below the series directory.
* **The cache.** Its key is the transport's `wt_url`, now `…/id/<hex>`, so two series of one host keep their own
  frames. Both tests show it: `cache.test.mjs`, and the reopen in `series-check.mjs`.
* **Timing rows, read again** from `claude/work-ledger:docs/queue/SEVERAL-SERIES/time-rows.jsonl`: 60 pairs, 30 in
  each order, every load exact. The bootstrap gives the same numbers as the PR: first picture paired median 0 ms
  (95 % CI −9 to 9), fill +7.5 ms (−7 to 24), a tie by the rule. *Measured* by SEVERAL-SERIES, re-derived here. The
  fixtures: the contract's grey 160×160 frame ×24, loopback, one 4-core container, SwiftShader. No real series, phone,
  link or GPU.
* **The gate on the merged tree** (`claude/eval-release` `ca3383225` + `81317d41e`, `--no-ff`): see the status file.
