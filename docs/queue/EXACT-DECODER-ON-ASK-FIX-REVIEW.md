state: done
started: 2026-12-22 18:44 UTC
heartbeat: 2026-12-22 18:47 UTC
by: oTcdzGVY
outputs: claude/idle-decoders ff0a8361f (reviewed 68cd06bcf), PR 646 not merged; findings docs/queue/EXACT-DECODER-ON-ASK-FIX-REVIEW/findings.md

## Resume

2026-12-22 18:44 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/idle-decoders` `b89f93e58..68cd06bcf` (draft PR 646): **no blocker; m1 and m2 closed; nothing outside the brief changed.** Findings: `docs/queue/EXACT-DECODER-ON-ASK-FIX-REVIEW/findings.md`.
* m1: `Object.hasOwn` replaces `in` at the only two checks on `LAB_KEYS`/`PRODUCT_KEYS` (`lab/viewer/levers.js`, `configOf` in `client/transport/consumer.js`); `toString` (and `__proto__` in levers) refused by tests.
* m2: `viewer-names.test.mjs` asserts `...levers.exactOpts` is the last entry of `connectExact`'s options (source text; a browser boot's evidence stays the rows at `172ffda4b`).
* Mutants (measured, `mutants.txt`): 7 of 7 killed, the two fixes reverted among them (levers, configOf both, each list alone; the spread removed, moved before `decoders`, or `...levers`).
* Suites: 39 of the gate's node suites pass at `68cd06bcf`; 4 need the gate's TypeScript build and fail alike at `b89f93e58` (`suites.log`). Comment budget ok. `gate.sh --quick` stops at the unbuilt WASM client (`gate.log`).
* Minor: n1 (`consumer.test.mjs:33` keeps `in`, correct there), n2 (the m2 regex fails loudly on a refactor). No action.
* Fixtures and limits: node v22.24.0 unit suites in one container; no browser, no rerun of any session.
* Line doc `docs/lines/client.md` updated on the branch at `ff0a8361f` (doc only).
ready to merge: claude/idle-decoders, ff0a8361f (code as reviewed at 68cd06bcf; not merged by this row).
For the owner, in plain words: the two small tidy-ups are done properly. A lab address can no longer slip a built-in JavaScript name past the allowed settings, and a check now fails if the viewer stops passing the lab's lossless-decoder settings through. Each fix was broken on purpose seven ways and a test caught every one. The phone check of starting the lossless decoder on first ask is still owed.
