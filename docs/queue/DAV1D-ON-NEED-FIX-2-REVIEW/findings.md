# DAV1D-ON-NEED-FIX-2-REVIEW: findings

Blind review of DAV1D-ON-NEED-FIX-2 (`claude/dav1d-on-need` `6deb56d4f`, code at `45aba227f`, draft PR 649, over
`757e379c4`), 2026-12-22, by a session that wrote none of it. Read against `docs/queue/DAV1D-ON-NEED-FIX-REVIEW/findings.md` B1
and n1 and the fix row's plan.

## What was checked

* **B1: closed as the findings file states it.** `client/viewer/list.test.mjs` line 111 is the brief's line verbatim,
  `assert.deepEqual(dav1d.filter((f) => !codeOf([view(8)]).includes(f)), [])`, after the `dav1d` constant, with a one-line doc
  comment. No product code changed.
* **Mutants redone** (measured, this container) on `client/viewer/list.js` `DECODER_CODE.av1`: without dav1d's glue and WASM,
  without the WASM alone, without the module alone, without the glue alone: each **fails** `list.test.mjs`, at line 111 (the WASM
  mutant's diff read: `actual: ['/client/decode/wasm/built/dav1d/dav1d.wasm']`). The glue-and-WASM mutant against `757e379c4`'s
  test still passes, so the new line is what kills it. Unmutated, the test passes.
* **n1 taken:** the evidence page's 12-22 fix section says a depth with no probe fetches dav1d once `av1-webcodecs.js` has
  loaded, where the dropped guard fetched it at `init`, labelled *theory*; its test sentence names the mutants that fail.
* **Nothing else changed:** three files, the test (+3 lines), `docs/client/evidence/dav1d-fetched-on-need.md` (one paragraph),
  `docs/lines/client.md` (one line).
* **Tests:** `av1`, `list`, `decoder`, `viewer-names` tests pass; comment budget ok; `check_links.py` the same 3 old
  unresolved links. Not run: the full gate, which stops at its prerequisites (the WASM transport client needs wasm-pack, not
  installed by rule); log in `gate.log` beside this file.

## Nits (none blocks)

* n1: the page's rewritten paragraph's last line runs to about 200 columns where its neighbours wrap near 120.
* n2: `list.test.mjs` line 113's pre-existing doc comment still says the worker fetches dav1d "at start or on WebCodecs'
  refusal"; for a no-probe depth "at start" now means after `av1-webcodecs.js` loads (the page says so). Not in this fix's brief.

Ready to merge: `claude/dav1d-on-need`, `6deb56d4f`.
