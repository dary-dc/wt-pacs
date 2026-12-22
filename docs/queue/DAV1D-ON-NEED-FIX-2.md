state: done
started: 2026-12-22 19:55 UTC
heartbeat: 2026-12-22 19:56 UTC
by: twGmTQ2L
outputs: claude/dav1d-on-need, 6deb56d4f, PR 649

## Resume

2026-12-22 19:55 UTC: B1 test and n1 clause pushed at 45aba227f (four mutants killed); next: gate --brief, line doc, PR 649 comment-free update, done
2026-12-22 19:55 UTC: claimed. Next: the brief.

## Result

Done. B1 closed on `claude/dav1d-on-need` 45aba227f (line doc 6deb56d4f), draft PR 649 updated, not merged.
`client/viewer/list.test.mjs` gets the brief's line with a one-line doc comment: the list's AV1 code must hold dav1d's module, glue and WASM. No product code changed.
Measured (mutants, this container): the list without the glue and WASM, the WASM alone, the module alone, the glue alone: each now fails the test (the first survived before this fix). The test passes unmutated.
n1 taken: the evidence page's 12-22 fix section says a depth with no probe fetches dav1d once `av1-webcodecs.js` has loaded, where the old guard fetched it at `init` (theory; no served series is lossy over 10 bits), and its test sentence names the mutants.
Checked: list, av1, decoder and viewer-names tests pass; comment budget ok; link check the same 3 old unresolved links. Not run: the full gate, which stops at its prerequisites (the WASM transport client needs wasm-pack, not installed by rule); log in `docs/queue/DAV1D-ON-NEED-FIX-2/gate.log`.
For the owner: a test now catches the case where the series list quietly stops warming dav1d's large decoder files; before, removing two of the three left every test green. DAV1D-ON-NEED-FIX-2-REVIEW is next.
