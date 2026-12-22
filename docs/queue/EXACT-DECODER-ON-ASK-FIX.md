state: done
started: 2026-12-22 18:36 UTC
heartbeat: 2026-12-22 18:39 UTC
by: sToYN2fb
outputs: claude/idle-decoders, 832e5840c (line 68cd06bcf), PR 646

## Resume

2026-12-22 18:37 UTC: m1, m2 fixed at 832e5840c on claude/idle-decoders (mutants killed: levers, consumer x3, viewer-names x2); next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/EXACT-DECODER-ON-ASK-FIX/gate.log, line doc, PR 646 body, done
2026-12-22 18:36 UTC: claimed. Next: the brief.

## Result

Done: m1 and m2 of EXACT-DECODER-ON-ASK-REVIEW closed on `claude/idle-decoders` at `832e5840c` (line doc `68cd06bcf`), PR 646 body updated.
* m1 (code): `Object.hasOwn(LAB_KEYS, k)` and `Object.hasOwn(PRODUCT_KEYS, k)` in place of `in`, in `lab/viewer/levers.js` and `configOf` in `client/transport/consumer.js`; `levers.test.mjs` refuses `toString` and `__proto__`, `consumer.test.mjs` refuses `toString`.
* m2 (test): `client/viewer/viewer-names.test.mjs` checks, from viewer.js's source, that `connectExact` spreads `levers.exactOpts` last into its options.
* Mutants (measured, `mutants.txt` beside this file): each fix reverted, or the spread removed or moved before `decoders`: the matching test fails, all six.
* Suites: the gate's 30 client and lab viewer node suites pass and the comment budget is ok (`suites.log`); `scripts/gate.sh --quick` stops at its prerequisite (`client/transport/wasm/pkg` not built here, as the review's n3), so CI's gate is the check. No rerun of any session; nothing else changed.
* Fixtures and limits: unit suites under node in one container; the m2 check reads source text, so it shows the spread is written, not that a browser boot carries it (the rows at `172ffda4b` are that evidence).
For the owner, in plain words: a lab address could slip a built-in JavaScript name such as `toString` past the list of allowed settings; now only the settings actually listed pass, and a new check fails if the viewer ever stops passing the lab's exact-decoder settings through. EXACT-DECODER-ON-ASK-FIX-REVIEW is next; nothing merged.
