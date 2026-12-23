state: done
started: 2026-12-23 06:27 UTC
heartbeat: 2026-12-23 06:36 UTC
by: GqhpSc1h
outputs: claude/disk-fills-first, e121c3e24, PR 678

## Checks

Each changed figure, recomputed (scratch arithmetic, D):
* B1: NIC 10 Gbit/s ÷ 20 / 103 / 300 Mbit/s = 500 / 97.1 / 33.3 sessions (transmit); receive *NIC* ÷ (*m*·*L*) ≥ that for *m* ≤ 1.
* B2: NVMe 1.14 ms ÷ 16 = 71.25 µs; 16 384 B ÷ 840 MB/s = 19.5 µs; *t*<sub>lat</sub> 51.7 µs; *f\** = 840e6 × 51.7e-6 = 43.5 kB.
  Volume: 262 144 B ÷ 1.3 ms = 201.6 MB/s (burst, lower bound on *B*); ÷ 4.9 ms = 53.5 MB/s (after, = the 51–53 sequential).
  16 000 B ÷ 1.3 ms = 12.3 MB/s = 98.5 Mbit/s, now a lower bound.
* §2 table, NVMe, 8 × (*t* + *x*) and 2*t* + 8*x*, *x* = *f* ÷ *B*: 16 kB 0.566 / 0.256 ms, −54.8 %, *t*+*x* 0.071 → *t*+4*x* 0.128;
  164 kB 1.976 / 1.665, −15.7 %, 0.247 → 0.833 (×3.37); 2 MB 19.46 / 19.15, −1.6 %, 2.43 → 9.58 (×3.94).
* B3: gain 0.75 *t* ÷ (*t* + *x*) = 10 % at *x* = 6.5 *t*: *f* = 6.5 × 43.5 kB = 283 kB.
* §3: 2 MB ÷ 51 MB/s = 39.2 ms; 103e6/8 × 0.1 s = 1.29 MB + 103e6/8 × 0.0392 = 0.50 → 1.79 MB; 300: 3.75 + 1.47 = 5.22 MB;
  10 MB ÷ 1.79 = 5.6×, ÷ 5.22 = 1.9×.
* B4 smoke: overhang 7 970 816 − 25 × 164 000 = 3 870 816 B (0.923 × 4 MiB); 4 sessions 31 883 264 ÷ (16 400 000 +
  4 × 3 870 816) = 1.0000, 31 879 168 ÷ the same = 0.9999. Mutants: no overhang term → 1.94–1.96; no fill bytes → 2.06.
Nothing else on the branch changed: `git diff 1062edaf6..` is the page, the ADR paragraph, the line doc (trimmed to
12 287 bytes on the tree merged onto `claude/disk-readers`), `run.sh`'s two fill-stage lines and `summary.py`'s fill part.
Gate: `scripts/gate.sh --brief` stops at its prerequisites, the wasm package (`gate.log`): this container has neither
`wasm-pack` nor the wasm target, and no tool is installed by a row; no CI runs on a PR into `claude/disk-readers`.
`bash -n` and `comment_budget.sh` pass on both lab files; the line-doc size step passes on the merged tree.

## Resume

2026-12-23 06:33 UTC: Smoke rerun done (read twice 1.00 in 6 cells), rows in docs/queue/DISK-FILLS-FIRST-FIX/smoke/, page §Results 40d7dca66. Next: gate --brief --log, line-doc size check merged onto claude/disk-readers, recomputations in status, PR 678 body, done.
2026-12-23 06:32 UTC: Page, ADR, line doc fixed (ec2478aa3, cbf8a0746). Smoke rerun running in bg into /home/user/smoke-out; next: commit its rows to docs/queue/DISK-FILLS-FIRST-FIX/smoke/, page §Results, mutation of the measure, gate, status recomputations, PR 678 body, done.
2026-12-23 06:29 UTC: B4 pushed 40b446d3d (run.sh/summary.py read-twice). Smoke rerun running into /home/user/smoke-out; next page fixes B1-B3,M1,m1-m4, ADR para, line doc.
2026-12-23 06:28 UTC: Claimed 06:30; on claude/disk-fills-first at 1062edaf6. Next: page fixes B1-B3, M1, m1-m4, then B4 in run.sh/summary.py and smoke rerun (ROUNDS=3 SESSIONS=1 FILL_SESSIONS='1 4' FILL_ROUNDS=1 FILL_MIB=4 lab/disk-readers/run.sh --fills --past-ram /home/user/smoke/s.sbnd).
2026-12-23 06:27 UTC: claimed. Next: the brief.

## Result

Done 12-23 on `claude/disk-fills-first` e121c3e24, PR 678 body updated (draft into `claude/disk-readers`, not merged). Theory only, nothing timed.
B1: a shared volume's card binds at NIC ÷ L on transmit (500 / 97 / 33 sessions, was 250 / 49 / 17); card or filer first is unknown.
B2: the volume's 1.3 / 4.9 ms are whole 256 KiB reads: its crossing is not derivable from the rows held; after its burst the read is all transfer, so four at once gains nothing (D, if the cap holds at depth 4). NVMe latency 52 µs less its transfer, f* 43 kB; §2's NVMe rows and §3's 39 ms / 1.8 / 5.2 MB follow.
B3: the crossing from the page's formula at a named 10 % bar: ~280 kB on the NVMe; 164 kB gains 16 %.
M1: §ASKAHEAD's send-window trade-off (RSS 9.1 → 4.6 MB, fill +0.7–0.9 %) cited; the fixed 2 MB arm's reason given. m1–m4 as worded.
B4: `summary.py` "read twice" = device bytes ÷ (fill bytes + N × the unserved last window, measured at the fewest sessions); warm asker's bytes out; refaults raw only; `warm_max_p99_ns` renamed. Smoke rerun (4-vCPU cloud container, 16 GiB, virtio disk, 20 GiB series, untimed, one round, no pressure): 1.00 in all six cells; two mutants read 1.94–2.06. Rows: docs/queue/DISK-FILLS-FIRST-FIX/smoke/.
ADR summary and codecs line follow; line doc trimmed to 12 287 B on the merged tree. Recomputations in §Checks above.
Gate: stops at its prerequisites (no wasm-pack or wasm target in this container); bash -n, comment budget and line-doc size pass.
Plain words: the page's main answer stands — when frames are not in memory, the disk is full first. The corrected numbers: the network card's limit is twice what was written; on the cloud volume after its burst, extra parallel reads buy nothing; at today's frame size they buy about 16 %. And the run's counter for "read twice" now reads 1.0 when nothing is, so the hosts' runs can show the waste if it happens.
