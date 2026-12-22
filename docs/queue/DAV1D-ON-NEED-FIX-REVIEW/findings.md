# DAV1D-ON-NEED-FIX-REVIEW: findings

Blind review of DAV1D-ON-NEED-FIX (`claude/dav1d-on-need` `757e379c4`, draft PR 649, over `9bc229895`), 2026-12-22, by a
session that wrote none of it. Read against `docs/queue/DAV1D-ON-NEED-REVIEW/findings.md` and the fix row's plan.

## What was checked

* **B1 in code: closed.** `client/viewer/list.js` `DECODER_CODE.av1` is byte-identical to `55da266aa`'s (dav1d's module, glue
  and WASM back); `head.js` and `av1.js` unchanged from `9bc229895`. `list-preload.md` §1 is true again; README unchanged, as the
  brief allows.
* **m1: closed by the simpler form.** `viewer.js` names `g<depth>` for any optimal-quality depth. Checked equivalent by reading:
  `av1-webcodecs.js` `probe` returns false for a layout with no entry in `PROBES` (g8, g10, c10, g8f only), so a `g12` refuses
  and `av1.js` fetches dav1d; before, no `layouts` fetched it at once. Restoring the `<= 10` guard passes every test (expected
  for an equivalent form). *Theory*, not shown: the new route waits for `av1-webcodecs.js` to import before dav1d's fetch starts,
  where the old one started it at `init`; no served series is lossy over 10 bits, so nothing measured moves (n1).
* **m2: closed.** The page's scope names `--grey8 420` coded `g8f` and hinted `g8`, *theory*, no code.
* **Nothing else changed:** six files, the three above, `docs/client/design.md` (one clause), the evidence page (scope and a dated
  section), `docs/lines/client.md`. The test adds one assertion (the view preloads no dav1d file) beyond the brief; it holds
  `head.js`'s change from the first row and is in scope.
* **Tests** at `757e379c4` in this container: `av1.test.mjs`, `list.test.mjs`, `decoder.test.mjs`, `viewer-names.test.mjs`
  pass; comment budget ok; `check_links.py` the same 3 unresolved links as on `55da266aa`. Not run here: the full gate (its
  prerequisites need wasm-pack, not installed by rule); CI ran no check on `757e379c4` (the branch is not `claude/release-*`).
* **Mutants redone** on `list.test.mjs`: the list without `av1-dav1d.js` (killed); `head.js` preloading `av1-dav1d.js` (killed);
  `head.js` preloading dav1d's glue and WASM (killed); the list without dav1d's glue and WASM (**survives**: B1 below).

## B1 (blocker): the test no longer holds the list's dav1d glue and WASM, and the page says it does

Mutant: `client/viewer/list.js` `DECODER_CODE.av1` without `"wasm/built/dav1d/dav1d.js", "wasm/built/dav1d/dav1d.wasm"`
(the module kept). Every test passes. On `55da266aa` the same mutant **fails** `list.test.mjs` (redone here): its head-versus-list
assertion held the list to every decoder file `head.js` preloaded, and `head.js` then preloaded dav1d's glue and WASM. The first
row stopped that preload, and this fix's `!dav1d.includes(f)` exception leaves only the import graph check, which sees
`av1-dav1d.js` and not the two fetched files. So the 243 KB (gz) that the review's B1 was about can leave the list again with every
test green. The evidence page's last sentence, "the list fetches dav1d's three files (fails with them removed)", is true only when
all three go. Fix (simplest): one line in `list.test.mjs`, `assert.deepEqual(dav1d.filter((f) => !codeOf([view(8)]).includes(f)), [])`
(`exact` there is an HTJ2K series); the page's sentence then holds as written. Tried here, not pushed: it passes at `757e379c4`
and kills the glue-and-WASM mutant, the WASM-only one and the module-only one.

## n1

The m1 route's ordering (above) could be one clause in the page's new section ("at start" is "after `av1-webcodecs.js` loads" for
a depth with no probe). Not a blocker: no such series is served.
