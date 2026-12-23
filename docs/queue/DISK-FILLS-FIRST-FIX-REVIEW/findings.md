# DISK-FILLS-FIRST-FIX-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews), 2026-12-23, of draft PR 678's fix: `claude/disk-fills-first`
`1062edaf6..e121c3e24` (five commits) against `docs/queue/DISK-FILLS-FIRST-REVIEW/findings.md`. The reviewer wrote none
of the work and none of the findings.

## What was checked, and how

* **Nothing else changed.** `git diff --stat 1062edaf6 e121c3e24`: the page, the ADR's *What binds first* paragraph, the
  codecs line doc, `run.sh` (two lines) and `summary.py` (the fill part). The line doc's trim drops prose only; PR 526,
  whose sentence went, is still in its table (line 52), and is open (`gh api`, 12-23 07:10).
* **Every changed figure recomputed** (scratch arithmetic, theory, D), the fix's §Checks independently:
  * B1: 10 Gbit/s ÷ 20 / 103 / 300 Mbit/s = 500 / 97.1 / 33.3; receive *NIC* ÷ (*m*·*L*) ≥ that for *m* ≤ 1. Closed.
  * B2: 1.14 ms ÷ 16 = 71.25 µs; 16 384 B ÷ 840 MB/s = 19.5 µs; *t*<sub>lat</sub> 51.75 µs; *f\** 43.5 kB.
    262 144 B ÷ 1.3 ms = 201.6 MB/s, ÷ 4.9 ms = 53.5 MB/s; 16 000 B ÷ 1.3 ms = 98.5 Mbit/s, now a lower bound. Closed.
  * §2's NVMe rows, 8(*t*+*x*) and 2*t*+8*x*: 0.566 / 0.256 ms −54.8 %; 1.976 / 1.665 −15.7 %; 19.46 / 19.15 −1.6 %;
    asked frame 0.071→0.128, 0.247→0.833 (×3.37), 2.43→9.58 (×3.94). As the table rounds.
  * B3: 0.75 *t* ÷ (*t*+*x*) = 0.10 at *x* = 6.5 *t*, *f* = 283 kB; 164 kB gains 15.7 %. Closed; the bar is named (A).
  * §3: 2 MB ÷ 51 MB/s = 39.2 ms; 1.29 + 0.50 = 1.79 MB, 3.75 + 1.47 = 5.22 MB; 10 ÷ 1.79 = 5.6×, ÷ 5.22 = 1.9×.
    The Little's-law line's 63 / 184 kB labelled an upper bound, consistent with B2. Closed.
  * Struck text outside `~~`: no stale figure left (grep for 60 / 66 / 250 kB, ×2.2, 44 ms, 1.9 / 5.4 MB, "twice").
* **B4, the code.** `fill_bytes` is the fills' planned bytes alone (the warm asker's out); `read twice` = device bytes ÷
  (`fill_bytes` + *N* × the overhang at the open pass's fewest sessions); refaults and activations out of the summary,
  raw in the rows; `warm_max_p99_ns` and "worst run's warm p99 ms" (m4). No other reader of the old columns (`git grep`).
  `bash -n`, `comment_budget.sh` pass on both files.
* **B4's smoke, rerun** (2026-12-23 07:05 UTC, this session's cloud container: 4 vCPU Xeon 2.3 GHz, 16 GiB, ext4 on a
  whole virtio disk `/dev/vda`, `lru_gen` absent, 15.7 GiB available, kernel 6.18; a 20 GiB series the script made), the
  fix's own command at `e121c3e24`: exit 0, build 107 s, cells 7 s. **The rows' byte counters match the fix's exactly**
  (`dev_bytes` 7 970 816 ×3, 31 879 168 / 31 883 264 ×2; refaults 1 946 / 7 783 / 7 784), read twice 1.00 in all six
  cells. Untimed, one round, no pressure: the times in them are not read. Rows: [`smoke/`](smoke/).
* **The measure moves when it should (mutants, on the fix's rows).** Half the fills' bytes added to the four-session
  cells' device bytes: read twice **1.26**, the hand value 1.257. The overhang term removed: 1.94 everywhere. Both killed.
* **The summary reproduces:** `summary.py fills` on the fix's `fills.tsv` prints its `summary.txt` byte for byte.
* **M1's source read** (`docs/transport/link-conditions.md` §ASKAHEAD, lines 243–299 on the branch): below.
* **Gate:** `scripts/gate.sh --brief --quick` stops at its prerequisites, as the fix's did: no
  `client/transport/wasm/pkg/transport_wasm_bg.wasm` in this container and no tool is installed by a row (`gate.log`). The
  line-doc size step passes on the merged tree (`claude/disk-readers` is an ancestor: the merge is the branch's tip).

## Blocker

**B1. M1's citation understates the measured fill cost about tenfold at the page's own rate (§3 *Measured beside it*;
the status file's Result, M1).** The page: "with the fill worse beyond its spread in 8 of 16 cells, by +0.7 to +0.9 %".
The source, verbatim: "*Fill within its spread everywhere:* **failed.** It is +0.7–1.4 % at 18 Mbit/s behind 360 and 800
ms FIFOs, and +5–11 % at 103 Mbit/s behind 20 ms and CoDel", and its rule: "an ask 0.3–2.1 s sooner and 1.5–4.5 MB less
server memory a session, against a fill 30–210 ms longer". The eight bold cells read +0.7, +0.9, +1.4, +1.4, +5.3, +7.1,
+11.2, +8.8 %. "+0.7 to +0.9" is the two 18 Mbit/s/46 ms cells only (the earlier findings' M1 wording, carried over).
103 Mbit/s is the rate the page's §1 and §3 are built on, and the Result gives the figure to the owner as the cost of a
smaller window. *Fix:* quote the source's line and its rule as above, give 103 Mbit/s's RSS beside 18's (9.4 → 6.0, 9.4
→ 6.7, 9.5 → 7.2, 9.7 → 7.9 where the window binds), name the run's limits (one host, 174 of 320 runs `VOID`, 309 Mbit/s
past that host), and correct the Result's M1 line in the same words.

## Minor

* **m1.** *Read twice* is 1.0 by construction at the open pass's fewest sessions, so it cannot see a double read there,
  and in the limited pass the kernel may shorten the advice (§4 item 4), which lowers the overhang and can hold the measure
  under 1 while pages are read twice. One clause in §What the runs add: a reading under 1 means the advice shrank, and the
  fewest-sessions cell is the baseline, not a result.

## Verdict

B1–B4 and m1–m4 closed as the findings asked; M1 cited but misquoted (B1 above). Every other changed figure
recomputes, the smoke rerun reproduces the fix's counters exactly, and nothing outside the brief changed. Not ready to
merge: one blocker, a quoted figure, fixed in a paragraph. DISK-FILLS-FIRST-FIX-2 and its review appended.
