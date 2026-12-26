# SERVER-REFILL-WHEN-BUSY-REVIEW: findings

Blind (the work by `hVgLVLjK`; this review by `jecX9kE6`), §Reviews for a measurement, on `claude/server-refill-when-busy`
at `3faff9b64` (draft PR 993 into `claude/list-bounded`), 2026-12-26.

## What was checked, and held

* **The page before the first counted run.** The protocol is at `8f75d4c4c`; run 1 (CI 51942412142) is at `19bbff237`, created
  11:39:45Z; the amendment and run 2 (CI 51953111858) are both at `d37f0185e` (commit 13:16:35Z, run 13:16:40Z): the amendment
  is in the commit the run counted. Held.
* **The rows are what CI produced.** Both runs' artifacts downloaded: `rows.jsonl`, `host.txt`, `progress.txt` byte-identical to
  `lab/refill-load/rows/run-1/` and `run-2/`. Held.
* **The numbers recompute.** `summary.py` on both runs' rows reproduces each `summary.txt` byte for byte; §5's table matches
  run 2's summary in every cell; the carried rates (1.9, 1.5, 1.2 Gbit/s) are N × the session's goodput. `budget.py` reproduces
  §2's table. Held.
* **Sources.** `quinn-proto` 0.11.19 (the lock's pin), `congestion/bbr/mod.rs`: `self.cwnd_gain = K_DERIVED_HIGH_CWNDGAIN;`
  (l. 113), `let bdp = self.min_rtt.as_micros() as u64 * bw;` (l. 266), `const K_DERIVED_HIGH_CWNDGAIN: f32 = 2.0;` (l. 640),
  verbatim. `docs/adr/disk-access.md` §2: 60.9 µs, 125–135 threads at 64 readers / 512 cap, 0.7–1.1 %, ~840 MB/s present. Held,
  with m3.
* **The rule's test.** `python3 -m unittest summary_test.py` passes; four mutants (the bite's threshold, the edge's test, the
  "past the edge" guard, the *needed now* branch) each fail it. Held.
* **The rig.** One HTB class per client port, server-to-client only (`dport` = the client's port), acks unshaped; both arms with
  `--force-pool-reads` (the store's lever, no eviction), a fresh server a visit, cells and arms ordered by `order.py` per round.
  No file under `server/` changed. Each arm at its best for this question: yes (same flags, same host, interleaved).
* **Gate.** `scripts/comment_budget.sh` ok on the branch. `scripts/gate.sh --quick --no-browser` stops at its prerequisites in
  this container (no `transport_wasm_bg.wasm`), as the row said; CI's gate did not run.

## Blocker

**B1 — the verdict claims the *lan* cell, which the host could not drive.** §5 says it: "*lan* is host-bound at one session: one
connection carried 846 Mbit/s of 1 000 on 1.19 cores ... its idle share holds the host's limit in both arms; Δ still ties", and the
amendment puts the host's edge "near 1.8 Gbit/s" (lan at N = 2 carries 2 × 901). §6 then scopes the verdict "On shaped links of
1–40 ms and 20–1 000 Mbit/s". With the sender, not the link, the bottleneck, a refill stall cannot show as idle link time beyond
what the CPU already leaves, so this cell does not test the bound; the pre-registered edge rule cannot catch it because it compares
with N = 1, which is itself host-bound. `CLAUDE.md` §Measurement: "Say where the host saturates and claim nothing past it." The
cell is the one §2 names as likeliest to bite, so the scope matters to the reader of the verdict.
*Fix:* §5's *lan* bullet says the cell is past the host's edge at N = 1 and claims nothing; its rows in the table are marked so;
§6's scope reads 2–40 ms and 20–200 Mbit/s; the 1 ms link joins the Open item beside the device miss (a host that drives
1 Gbit/s a session, or segmentation offload on in both arms, decides it). `docs/transport/design.md`'s line keeps its words if they
still hold. No rerun, the rule and its outputs unchanged.

## Minors (to be taken with B1)

* **m1** A third run, CI 51955122941 at `c3f224bec`, was started by the rows' push (the workflow's `paths` match
  `lab/refill-load/**`) and cancelled after 16 s, no artifact. Misses are reported: one line in §5.
* **m2** The rows' `cwnd` is the client's own connection's cwnd (12 000 in every row: quinn's initial window, the client sends
  almost nothing), not the server's; nothing reads it. Drop the field, or name it as the client's.
* **m3** §1's device-miss row: ~840 MB/s is the ADR's figure for the workstation saturated at ~64 reads in flight, not one read's
  rate, and "0.7–1.1 %" is measured on a cold 250 kB fill. Say both, so the derived 2.6 ms is read with its scope.
* **m4** "quinn's BBR (the default controller)": quinn's own default is Cubic (`quinn-proto` 0.11.19 `config/transport.rs`:
  `congestion_controller_factory: Arc::new(congestion::CubicConfig::default()),`); BBR is the server's default
  (`--congestion`, `server/src/main.rs`). "the server's default controller".
* **m5** "Today ... time to refill: seconds" (the drawing, and §7 "which lasts seconds"): §2's own table gives 78–700 ms on every
  link but the two slowest. "a tenth of a second to seconds".

Verdict: **not ready to merge**; fix row SERVER-REFILL-WHEN-BUSY-FIX and its review appended. The answer itself ("not needed below
the host's edge") stands on the *nearby* and *common* cells.
