state: done
started: 2026-12-22 03:24 UTC
heartbeat: 2026-12-22 04:53 UTC
by: KdbJf1nd
outputs: claude/native-switch-emulated, 176e71c2c, PR 613

## Resume

2026-12-22 04:52 UTC: 176e71c2c: fix, rerun, page, line doc pushed. Next: gate --quick --no-browser into the ledger, PR 613 body note, ledger done
2026-12-22 04:25 UTC: still waiting on run 50964160084's pace cells (~04:45); next as before
2026-12-22 04:06 UTC: ca8e8ab5e pushed; still waiting on run 50964160084's pace cells (expected ~04:45); then pack into runner-cells-appears-2/, page, line doc, done
2026-12-22 03:47 UTC: ca8e8ab5e: appears fill cells rerun committed (D1 40/40 closed after its kept frame, 0 server migrations). Waiting on run 50964160084's two pace cells; then same packing into runner-cells-appears-2/, page, line doc, done
2026-12-22 03:46 UTC: 2d61157c5 pushed; waiting on run 50964160084 (appears cells). Next: artifacts into rows/2026-12-22-emulated/runner-cells-appears-2/, recount, page, line doc, done
2026-12-22 03:35 UTC: e11b5762b: page's m1, m4, m5 corrections; reader 4aec1d846. Waiting on run 50964160084 (appears cells, ~70 min from 03:33). Next: download artifacts, commit rows+captures to rows/2026-12-22-emulated/runner-cells-appears-2/, recount, page's arms table + verdict + prose, line doc, ledger done
2026-12-22 03:34 UTC: 3cf8ed38b: D1 make-before-break in run.rs, test fails on 45d4b9475's D1 and 3 mutants; rerun of the 4 appears cells is run 50964160084. Next: reader's D1 band for a frame kept on the old connection, then fetch artifacts (gh api .../actions/runs/50964160084/artifacts), commit rows + captures, correct the page in place
2026-12-22 03:26 UTC: claimed 03:30; next: option (a) make-before-break D1 in lab/switch-client/src/run.rs (second endpoint when the old address stays), test + mutation, then rerun the 4 appears cells by the workflow
2026-12-22 03:24 UTC: claimed. Next: the brief.

## Result

B1, M1, m1–m5 closed on `claude/native-switch-emulated` 176e71c2c (PR 613 updated, draft).
B1 by option (a): `lab/switch-client/` D1, while the old address stays, dials from a second endpoint; the old connection keeps what it owes (pace: asks not whole; fill: frames begun) and closes after them (3cf8ed38b). Test fails on 45d4b9475's D1 and on 3 mutants. Wi-Fi lost (address gone) takes the earlier branch unchanged, so those cells stand.
Rerun, measured: the four Wi-Fi-appears cells, 320 runs, same seeds and orders, run 50964160084, rows and headers-only captures committed (runner-cells-appears-2/). D1 `closed conn=0` after its kept frames' last_byte in 80/80; no server migration of the old connection (was 1 per run); 0/240 bound arms moved passively; no core above 11 %.
Limit found: the keep list is read after the held dial, so on the fill 38/40 re-received one frame (median 87 KB); fill on Wi-Fi appears only, which the phone run does not run.
M1: C0 dead on a Wi-Fi-lost fill for a client with no keep-alive; §4's C0 column struck for the fill; the phone run runs no C0 fill round. m1–m5 corrected in place (m3's "39 below, 1 above" confirmed; m4's idle timeout confirmed 78/78; m4's 1.4–2 ms not reproduced: 5.8 and 6.6 ms after frame 8's first byte, inside the dead runs' 3.3–509 ms).
Fixtures: Linux namespaces + netem on GitHub ubuntu-24.04 (4 vCPUs), quinn 0.11.19, dbts_a1-q8-g8-cut sizes, random bytes; no time is a phone's.
Gate: stops at the WASM prerequisite in this container (log in this row's folder); switch-client 17 tests pass; no CI check on the tip.
For its own row: the phone harness (`claude/native-switch-harness`, run.rs:267) carries the same close-before-dial D1 and needs this fix.
