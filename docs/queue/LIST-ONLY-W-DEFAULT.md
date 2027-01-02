state: done
started: 2027-01-02 06:29 UTC
heartbeat: 2027-01-02 06:51 UTC
by: wQszeYFx
outputs: claude/ordered-list-only, 5eef317407, PR 1110

## Resume

2027-01-02 06:42 UTC: Waiting on CI for 5eef317407 (PR 1110); then ledger.py done with the result.
2027-01-02 06:31 UTC: (1) unchanged by the verdict; m1 test 63a8eb01ac, line doc 5eef317407 on claude/ordered-list-only (PR 1110). Local gate stops at the WASM prerequisite (no wasm toolchain here; not installed by rule). Next: read CI on 5eef317407, then ledger.py done.
2027-01-02 06:30 UTC: Verdict read: 6 MiB lost to 2 MiB at c55 beyond the spread, so (1) unchanged (UNDER_WAY stays 4 MiB). (2) m1 test pushed at 63a8eb01ac on claude/ordered-list-only (87/87; mutant 86/87). Next: gate --brief, line doc, done.
2027-01-02 06:29 UTC: claimed. Next: the brief.

## Result

**Done 2027-01-02; W not changed, by the brief's own condition.** On `claude/ordered-list-only` (PR 1110, not merged): `63a8eb01ac` the test, `5eef317407` the line doc.
* Read first: ORDERED-LIST-ONLY-TRIAL's verdict as corrected by its FIX and FIX-2, and reviewed as holding (`docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX-2-REVIEW.md`), says (measured) that 6 MiB loses to 2 MiB beyond the spread at c55: FLICK +174 ms and JUMPS's 2nd step +172 ms. The brief says that in this case (1) changes nothing. So `UNDER_WAY` stays 4 MiB in `server/src/transport/tuning.rs`, and neither its test nor `docs/WIRE.md` was touched.
* (2) done: the test from `docs/queue/ORDERED-LIST-ONLY-RESEND-REVIEW/m1-test.patch`, *a step still wanted is still waited for*, applies cleanly. Controller tests pass 87/87. The mutant from the findings settles every wait on any want (`store.js:75` without `!this.#wanted.has(i)`). It fails this test (86/87). The code was restored afterwards.
* Line doc `docs/lines/transport.md`: #1110 is W 4 MiB, because 6 MiB lost at c55. It is 12 287 bytes, under the 12 288 bound.
* Gate: CI on `5eef317407` has gate (product) and deploy green. gate (native) and gate (lab) are red because `native-client` does not compile (E0599, 2 errors). They are red the same way on the branch's previous tip `27eebeff2a`, so this change did not cause it. It is not fixed here.
* The local `scripts/gate.sh --brief --quick` stops at its prerequisites: this container has no WASM toolchain, and by rule I installed none. The log is in `docs/queue/LIST-ONLY-W-DEFAULT/gate.log`.
* Fixtures and limits: the test is node-only with the controller rig and nothing timed. The trial's limits hold for the W verdict: simulated links through one user-space relay, synthetic fixtures, one 4-core container, `bbr-bound` only, no phone.
* For the owner: you decided on 6 MiB. The trial you asked to check it against then found that 6 MiB makes a cellular reader with a server in a neighbouring country wait about 0.17 s longer on two gestures. Frames they have already scrolled past go out ahead of the frame they want. By your brief I left W at 4 MiB. Your choices are: keep 6 MiB anyway, pick 2 MiB (which loses up to 0.33 s with a far server), or set W from the round trip. Separately, the branch's native build is broken and needs a fix row.
