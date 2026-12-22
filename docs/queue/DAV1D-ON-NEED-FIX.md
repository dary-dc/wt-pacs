state: done
started: 2026-12-22 19:24 UTC
heartbeat: 2026-12-22 19:26 UTC
by: LG6Lwmqi
outputs: claude/dav1d-on-need 757e379c4, PR 649

## Resume

2026-12-22 19:25 UTC: B1, m1, m2 fixed at 316bb001a on claude/dav1d-on-need (list warms dav1d; head-preload assertion added, mutants killed). Next: gate --brief to docs/queue/DAV1D-ON-NEED-FIX/gate.log, line doc, PR 649 body, done.
2026-12-22 19:24 UTC: claimed. Next: the brief.

## Result

B1, m1, m2 closed on `claude/dav1d-on-need` at `316bb001a` (line doc `757e379c4`), draft PR 649 updated.
B1: `client/viewer/list.js` warms dav1d's three files again, as on `55da266aa`; `av1.js` and `head.js` stay as run.
One step past the brief: restoring the list broke `list.test.mjs`'s head/list parity (the list fetched files head.js
no longer preloads), so that assertion now exempts dav1d's three files, and a new one holds that the view preloads no
dav1d file for any series. Mutants: the list without dav1d fails; an extra decoder file in the list fails; head.js
preloading dav1d's glue and WASM, or its module, fails.
m1: the `<= 10` guard dropped (an unprobed depth refuses and fetches dav1d at start). m2: the evidence page's scope
names the `g8f`/`g8` hint mismatch and the list path; a dated section states the fix. No rerun: the view's cold path
is unchanged.
Gate: stops at its prerequisites (no wasm-pack, not installed by rule); by hand the comment budget and the `av1`,
`list`, `decoder`, `viewer-names` tests pass; `check_links.py` the parent's 3 unresolved links. Log in
`docs/queue/DAV1D-ON-NEED-FIX/gate.log`.
For the owner: the series list still downloads the backup AV1 decoder while it is read, so a reader whose browser
can't decode AV1 natively gets it from cache after a click; a view opened directly skips it when the browser can.
