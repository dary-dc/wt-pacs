state: done
started: 2026-12-26 14:22 UTC
heartbeat: 2026-12-26 14:24 UTC
by: AJ3h44it
outputs: claude/server-refill-when-busy, b5d20c0e9, PR 993

## Resume

2026-12-26 14:24 UTC: fixes at 2195240cc, line doc at b5d20c0e9; gate stops at its prerequisites (no transport_wasm_bg.wasm); next: done
2026-12-26 14:24 UTC: fixes at 2195240cc, line doc at b5d20c0e9 (12 287 bytes merged on claude/list-bounded); next: gate --quick --no-browser, done
2026-12-26 14:23 UTC: B1 and m1–m5 pushed at 2195240cc; next: line doc, merged-tree size check, gate, done
2026-12-26 14:22 UTC: claimed. Next: the brief.

## Result

Done: B1 and m1–m5 closed on `claude/server-refill-when-busy` (draft PR 993 into `claude/list-bounded`), at `b5d20c0e9`; doc edits only, no rerun.
* B1: §5's *lan* bullet now says the cell is past the host's edge at N = 1 and claims nothing (sender-bound, 846 of 1 000 Mbit/s); its two table rows marked "past the edge"; "every |Δ| ≤ 0.006" below the edge (was 0.012, the lan cell's); §6 scoped to 2–40 ms and 20–200 Mbit/s, |Δ| ≤ 0.6 %; the 1 ms link joins §6's Open item (decided by a host that drives 1 Gbit/s a session, or segmentation offload on in both arms).
* m1 the cancelled third run (CI 51955122941) named in §5; m2 the rows' `cwnd` named as the client's own (quinn's initial window, read by nothing) in §5 and `lab/refill-load/README.md`, the rows and the program unchanged; m3 the ADR's ~840 MB/s and 0.7–1.1 % given their scope; m4 "the server's default controller" (quinn's own is Cubic); m5 "a tenth of a second to seconds" in §7 and the drawing.
* `docs/transport/design.md`'s line scoped to links of 2–40 ms, the 1 ms link past this host's edge; the transport line doc 12 287 bytes on the tree merged onto `claude/list-bounded`.
* Checked: `summary.py` reproduces both runs' `summary.txt` byte for byte; `budget.py`'s table unchanged; `summary_test.py` passes; comment budget ok. `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container (no `transport_wasm_bg.wasm`); CI's gate did not run.
For the owner: the answer stands — under the small bound the link does not stand idle on the links the test machine could actually fill (2 to 40 ms). The 1 ms local-network case was faster than that machine could send, so it is now stated as not tested rather than as passed.
