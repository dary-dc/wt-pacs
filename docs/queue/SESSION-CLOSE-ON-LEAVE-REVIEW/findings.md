# SESSION-CLOSE-ON-LEAVE-REVIEW: findings (2026-12-23)

Blind review of `claude/session-close-on-leave` `524e57ed0..979ffb86f` (PR 690, draft into `claude/release-v0`), by
§Reviews and SESSION-CLOSE-ON-LEAVE's brief. The reviewer wrote none of the work.

## Against the brief

* A check that fails first: `check.mjs --leave` (server at `--max-sessions-per-address 1`, a reader's page without
  `?check=1` left by navigation or by closing its tab, a fresh-profile page 1 s later must fill in 15 s). It stands in
  for the brief's "place given back within 1 s" by the next page's fill; equivalent for the claim made.
* Option (a), simplest first: `pagehide` → `View.close()`, which now also posts `close` to each downloader itself.
* The back-forward cache answered with a source, quoted; quotes checked verbatim against
  `content/browser/back_forward_cache_features_browsertest.cc` on main, read 2026-12-23 (lines 273-274, 3164, the
  `window.onpagehide = event => { transport.close(); }` test and its `IsInBackForwardCache` / `ExpectRestored`).
* `--max-sessions-per-address 64` stays in the other arms. Nothing outside `client/` and `docs/` changed (8 files, every
  hunk read).

## Claims rerun (measured)

Fixtures: 4-core cloud container, loopback, the gate's 3-frame `grey-16` series, TS client; driver playwright 1.63.0;
c141 = playwright 1.56.1's Chromium 141.0.7390.37 (full binary by `CHROME_PATH`, as the gate's `require_browser` picks),
c159 = Chrome for Testing 159.0.8154.112. Variants differ only in `client/view/view.js` and `client/viewer/viewer.js`;
the check is the tip's. 24 runs, seeded order (20261223), interleaved. Rows: `leave-rows.txt`, script `run.sh`.

| variant | c141 | c159 |
| --- | --- | --- |
| `524e57ed0` (base) | red 3/3, both ways no fill in 15 s | green 3/3 |
| tip `979ffb86f` | green 3/3 | green 3/3 |
| mutant: tip without the `pagehide` line | red 3/3 | green 3/3 |
| mutant: tip without the page's own `close` to each downloader | red 3/3 | green 3/3 |

Both mutants are killed under 141 only; under 159 the check cannot tell, as the author said (the browser closes the
session itself). The worker's finding that the close through the view worker alone stays red under 141 is reproduced.
Tip's other viewer arms under c141, TS client: `--cine`, `--fill 0`, `--strip` (plain, `--window v0`, `--fill 0`),
`--phones`, `--cine --tabs`: all green, once each. Comment budget ok; `view.test.mjs`, `view-worker.test.mjs` pass.

Not rerun: the server log's `closed by peer`; the WASM client's arms, Firefox and the rest of `run_check.sh`.
`scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no WASM client build; nothing installed to get
past it), log `gate.log`. CI's gate does not trigger on this branch (`gate.yml` pushes: `main`, `claude/release-*` and
three others): its run is owed by the merge into `claude/release-v0`.

## The simpler form

Looked for: the direct post is the one that works under 141 and the route through the view worker still does the
consumer's own teardown, so neither goes; a second `close` is harmless (`consumer.close()` keeps its first reason, the
downloader's `close` re-sends `closed` and `#end` is idempotent). The `pageshow` reload is one line against a page
restored with no session. No simpler form found.

## Minor (no blocker)

* m1. `client/viewer/check.mjs:67`: "a closed page's session can stay counted: … §2026-12-16" now reads stale for a
  reader's page; the 64 stays because the check opens pages faster than a reader (admission.md §2026-12-22 says so).
* m2. admission.md §2026-12-22: "Closing on `pagehide` makes the page eligible" is derived. The close is posted to a
  dedicated worker at `pagehide`; whether it lands before the cache decision is not shown. The reader's cost is nil
  either way (the base page was never cached; a restored page reloads), so the label is the only thing at stake.

Why no fix row: neither changes what a reader, the server or the network pays; both are one-line wording a merge can
carry or leave.

ready to merge: claude/session-close-on-leave, 979ffb86f (not merged).
