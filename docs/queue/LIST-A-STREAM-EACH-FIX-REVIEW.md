state: done
started: 2027-01-01 00:51 UTC
heartbeat: 2027-01-01 00:55 UTC
by: UzvwgY7L
outputs: ledger docs/queue/LIST-A-STREAM-EACH-FIX-REVIEW/findings.md; reviewed claude/list-a-stream-each 931ae8f70d (PR 1112), not merged

## Resume

2027-01-01 00:54 UTC: 00:58 checked: prereg 23:42 before first visit 23:43:54; own tail.py reproduces 1/48 v 0/48 p0.50, held 5/48 v 3/48, pooled 11/75 v 3/75 p0.023, 3/75 v 0/75 p0.12; pin ok, tests ok, old-code mutant fails uni:1,uni:3; next: gate on merged tree /tmp/wt-merge, findings, done
2027-01-01 00:52 UTC: claimed 00:52; reading claude/list-a-stream-each 931ae8f70d (PR 1112) against the FIX brief; next: prereg order, own tail script, pin/gate steps, mutant
2027-01-01 00:51 UTC: claimed. Next: the brief.

## Result

Holds, no blocker, nothing merged: `docs/queue/LIST-A-STREAM-EACH-FIX-REVIEW/findings.md` (ledger).
The pre-registration (`0e2ad6c1fb`, ledger `e363114155`, 23:42 UTC) was pushed before the first visit (23:43:54); the 96
rows are what it says (FLICK c725, 1 % and 3 % up, L and S, rounds 300–323, one seed per round for both arms).
The tail recomputed by my own `tail.py`: a frame late L 1/48, S 0/48 (p 0.50); held 5/48 against 3/48; pooled with the
first run's own-seed rounds 11/75 against 3/75 (p 0.023) and 3/75 against 0/75 (p 0.12): the page's figures, refuted as
pre-registered. 1 of 48 is also unlikely under the predicted 10 % (P 0.04).
Pin: rebuilt `session.js` matches `manifest.sha256`; tests and tsc pass; the old take-before-open as a mutant fails
`aSlowOpenIsNeverOvertaken` (`uni:1,uni:3`). TWO (88–116 ms) and r40 0 % L (n 4) recomputed from the rows.
Gate on the merged tree stops at the WASM prerequisite (not built here); its pin, tests, tsc, comment-budget and
line-doc steps run by hand, green. CI did not run. No line doc changed (no output branch of this row's own).
Minors: m1 a round's 1 % and 3 % visits share a seed (stated in scope; cannot flip a refutation); m2 the transport line
doc at 12 286 of 12 288 bytes; m3 WIRE.md does not say the carrier was not proposed.
For the owner: nothing to decide; the one ordered stream stays.
