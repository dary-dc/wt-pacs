# STORE-FREES-OLD-SERIES-REVIEW: findings (2027-01-02)

Reviewed: `claude/store-frees-old-series` at `2ab444294` (PR 1121) against `claude/ordered-list-only` at `8e382b232`, blind
(this session wrote none of it). Fixtures: node 22 and the repository's OPFS stand-in (`client/transport/opfs-stand-in.mjs`)
only; no browser, so every browser claim below is *theory*. The probe is `probe.mjs` beside this file, run as `node probe.mjs <repository>/client/transport` at `2ab444294`; its output `probe.out`.

## The order of removal, read in the code

`freeOldest` (`cache.js`, after `seriesDir`) lists `coded/`'s directories but `own`, sorts them by their index in
`recent` (a name missing from it has index −1, so it sorts first), removes the first with `recursive: true`, and on
success rewrites `recent` without it. `seriesDir` puts the opened series last in `recent` at every open. `store` loops:
a write refused as full frees one series and retries, until the write lands, or nothing is left or a removal is refused,
and then goes to memory as before. Read so, the order is least recently *opened* first, as the plan asks, **as long as
`recent`'s own write lands** (B1). In one tab the series being read is the only one open (`viewer.js` holds one `View`,
one downloader, one `openCache`), so "never the one being read" is `name !== own`, and it holds.

## Claims rerun (measured, the stand-in)

* `node client/transport/cache.test.mjs` at the tip: ok. The tip's test file against the base's `cache.js` and stand-in:
  the new test fails, 3 checks.
* Mutants redone, each by hand on the tip: no removal (3 fail); removal by the order of creation (2 fail); `recent` not
  reordered on open (2 fail); removal without `recursive` (3 fail); the series being read among those freed (test 6, 2 fail).
  All five of the row's are caught.
* Two more, not the row's, **survive**: a directory missing from `recent` sorted last instead of first; and one retry only
  (a write that needs two series freed goes to memory after the first). Both are behaviours the docs (§11.20) state.
* The other node tests that reach the cache or the stand-in (`consumer`, `downloader`, `dial-link`, `screen`, `strip`,
  `telemetry`) pass; `scripts/comment_budget.sh` ok.
* Gate: `scripts/gate.sh --quick --brief` stops at its prerequisites here (`client/transport/wasm/pkg/transport_wasm_bg.wasm`
  missing, no wasm-pack; not installed), as it did for the row: `gate.log`. CI's gate does not run on a PR into this base.

## Findings

**B1 — the open's own writes bypass the free-and-retry, in the one state this change is for.** The store this row serves is
full at steady state: each visit ends with a write refused as full. The next open writes `recent` (and, for a new
series, its `manifest`) before any frame, and neither write frees anything:

* a refused `recent` write is swallowed (`.catch(() => {})`), so the series opened is missing from `recent`, and a
  missing name sorts **first**: the next full store frees the series opened most recently before it. Probe P2 (stand-in):
  a, b written; c opened with room for its manifest but not the longer `recent`; c's write frees a; then d opened and
  full: **c is freed** while b, older, stays. The wrong series is freed, and a reader's last study is the one lost.
* a refused `manifest` write fails `seriesDir`, so `dir` is null and the whole series runs in memory with nothing freed —
  the defect this row was to remove. Probe P1 (stand-in): one series leaves the store exactly full; a new series opens:
  `onDisk` false, nothing freed.

How often in a browser is *theory*: P1 needs less room left than a manifest (tens of bytes), rare; P2 needs less than
`recent`'s size, which grows by one encoded URL a series (≈ 100 bytes; ≈ 10 KB after 100 series) against a frame of
tens to hundreds of KB, so a few per cent of opens on a full store, each then freeing the wrong series once. Not
measured; the probe shows the behaviour, not its rate.

**m1 — two stated behaviours untested** (the two surviving mutants above): a directory missing from `recent` freed first,
and a second series freed for one write.

**m2 — the simpler form looked for.** The brief offered "its manifest's time" as the other source of order. Touching the
manifest at open and sorting by `getFile().lastModified` would drop `recent`, its prune and its two-tab read-then-rewrite
loss (§11.20 Limits), about 12 lines; whether every engine's OPFS gives a file's `lastModified` as its last write is not
checked here, so this is for the fix row to source or rule out, not a finding against the build.

Nothing outside the brief changed: `cache.js`, its test, the stand-in's `recursive` (OPFS's rule), `cache-plan.md` §11.20,
the N7 note, `design.md`'s line and the client line doc. Not merged.

## Verdict

Does not hold: fix rows STORE-FREES-OLD-SERIES-FIX and STORE-FREES-OLD-SERIES-FIX-REVIEW appended to
`docs/queue-list-2026-12-30.md`.
