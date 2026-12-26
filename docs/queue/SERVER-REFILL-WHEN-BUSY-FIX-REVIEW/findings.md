# SERVER-REFILL-WHEN-BUSY-FIX-REVIEW: findings

Blind (the fix by `AJ3h44it`; this review by `FsVK2idz`), §Reviews, on `claude/server-refill-when-busy` at `b5d20c0e9`
(draft PR 993 into `claude/list-bounded`), against `docs/queue/SERVER-REFILL-WHEN-BUSY-REVIEW/findings.md`, 2026-12-26.

## Closed as the findings state them

* **B1.** §5's *lan* bullet now says the cell is past the host's edge at one session and nothing is claimed (sender-bound,
  846 of 1 000 Mbit/s on 1.19 cores; the edge test cannot catch it, N = 1 being host-bound); both *lan* rows marked
  *(past the edge)*; "every |Δ| ≤ 0.006" below the edge, recomputed from the table (the largest, *nearby* N = 2, +0.006;
  *common* ≤ 0.002); the 12–17 % bullet narrowed to *nearby*'s 17 % (table: 0.17). §6 scoped to 2–40 ms and 20–200 Mbit/s,
  |Δ| ≤ 0.6 %; the 1 ms link joins the Open item (§2's 0.53 on a hit, matching `budget.py`), decided by a host that drives
  1 Gbit/s a session or offload on in both arms. `docs/transport/design.md`'s line names 2–40 ms and the 1 ms link past the
  edge; the transport line doc's one line likewise (no `design.html` for transport).
* **m1** the cancelled third run (CI 51955122941 at `c3f224bec`, 16 s, no artifact) named in §5.
* **m2** the rows' `cwnd` named as the client's own (quinn's initial window, read by nothing) in §5 and
  `lab/refill-load/README.md`; the rows and the program unchanged.
* **m3** ~840 MB/s given as the ADR's workstation saturated at ~64 reads in flight, "0.7–1.1 %" as measured on a cold
  250 kB fill: both checked against `docs/adr/disk-access.md` §2 (its rows at l. 100 and 102).
* **m4** "the server's default controller" (`--congestion`, `server/src/main.rs`, whose test asserts `Congestion::Bbr`
  with no flag); quinn's own Cubic named.
* **m5** "a tenth of a second to seconds" in §7 and the drawing; the drawing rendered in Chromium: the new two lines end
  at x = 719 of 760, nothing overlaps.

## Rows and rule unchanged, nothing else changed

* `git diff 3faff9b64 b5d20c0e9`: five files, all doc edits the brief names (the evidence page and its drawing, the
  README, `docs/transport/design.md`, `docs/lines/transport.md`); nothing under `lab/refill-load/rows/`, `server/` or the
  programs. §4's amendment record (l. 107) keeps its 1 000 Mbit/s, as a protocol record should.
* `summary.py` on both runs' rows reproduces each `summary.txt` byte for byte; `summary_test.py` passes; `budget.py`'s
  seven rows appear verbatim in §2.
* `scripts/comment_budget.sh` ok. `claude/list-bounded` (`c140423ad`) is an ancestor of the branch, so the merged tree is
  the branch's: every line doc within 12 288 bytes (transport 12 287).
* `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container (no `transport_wasm_bg.wasm`):
  `gate.log` here. CI's gate did not run (a PR into `claude/list-bounded`).

## Minor (no fix row; for the end-of-file gathering row)

* **m1** §7's "within about 1 % of the download's time" still holds but now reads loosely beside §6's 0.6 %.

ready to merge: claude/server-refill-when-busy, b5d20c0e9
