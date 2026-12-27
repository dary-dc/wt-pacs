# FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX, reviewed (2026-12-27)

Blind: this session wrote none of the row, its parent or the parent's review. Read: `claude/first-flight-pause-short-queue` at
`751595282` (PR 1054), diff against `2af1a74c75`; the ledger at `268f1434c` (protocol, both pages); the brief and its plan.
Fixtures and limits: one cloud container; the relay checks run the relay alone on loopback; nothing was re-measured through the browser.
Every number below is recomputed by this review's own `recompute.py` (it does not use `summary.py`), output in `recompute.txt`.

## What holds

* **The relay's check fails on its mutant** (measured, `check.txt`). The refusal check passes on the fix (refused 1 and 1) and fails on the
  old relay (refused 0 and 0), and on two mutants: the `ap.error` removed, and the `ap.error` removed with the old zeroing put back. The
  burst check (`--queue-pkts 10` alone: 10 of a 500-packet burst delivered) passes on the fix, and fails on a mutant that swaps any given
  packet limit for 50 (50 delivered).
  The whole `link_impair_check.sh` gives the same three other FAILs on the fix and on the old relay (Gilbert-Elliott 6 570 v. 6 502, a trace
  queue's survivors 14 v. 14, two pairs 0.503 v. 0.503 s). They were there before this change, as the row says.
* **No other caller passes both** (read). Each of the 12 other callers in `lab/` whose file names a queue in ms or bytes and also `--queue-pkts` passes
  only one limit per relay. `tun_check.sh`'s `--queue-pkts 0` is alone. Callers that pass no limit still get 50, and a lone `--queue-ms` or
  `--queue-bytes` still means no packet limit. So no other harness's rows change meaning.
* **The rows are what the page says.** There are 60 rows per file, 0 void. Every row's `queue` reads `10 pkts` or `32 pkts`. The arms
  were read off every banner (15 per arm per file). The seeds and the (round, arm, cell) order match the first q10 and q32 files exactly,
  so these are the protocol's runs 2 and 3 as written.
* **Each queue's overflow differs by depth.** In fresh `cubic-restart` open and jump visits, the median overflow is 106 packets behind 10
  and 624 behind 32. The old files, behind 1.29 MB, show 1 842 to 1 920. Fewer drops behind the shorter queue fit a flow held to
  ~4.5 Mbit/s (*derived*). The relay's own burst check holds 10 (above).
* **Medians and pair counts recomputed: all match** the page's §Behind 10 and 32 packets table and the row's Result:
  * 32 packets: first picture −198 ms (0 of 5 worse), fill −105 (1), jump +9 (3 of 5, under 50 ms), ask after the pause −11.
  * 10 packets: first picture −1 223 (0); `iw38k` +350 (4), +860 (4), +1 151 (4), +1 190 (5), all losses by the rule.
  * Frames shown in 60 s: 30, 33, 34 (open) and 33, 29, 34 (jump). In the 30 `cubic-restart` open and jump visits it is 28 to 60 frames,
    28 of them under 40, and none fills.
  * Overflow over delivered: 0.46 %. `bbr` overflows 92 212 in 43 982 delivered (open, q10) and 90 438 in 44 013 (open, q32).
  * `iw240k`'s overflow against `iw12k`'s, as the protocol's bar reads it (5 % of the visit's delivered packets): +2 to +28 packets, far
    under the bar.
  * Mathis's bound: 1.22 × 11 616 bit ÷ (46 ms × √0.0045) = 4.6 Mbit/s (*derived*, as labelled).
* **The verdict follows the protocol's rule.** No `iw240k` read passes the loss bar against `iw12k` in any cell behind 32 or 10 packets.
  P1 and P2 held already (the parent review). So the first outcome holds: 240 000 is proposed. `iw38k` loses behind 10 packets.
* **The corrections in place were read.** The row's page has the struck correction and its retraction, the P3/P4 note, the verdict and
  the new section. Also corrected: the parent page's queue line, the protocol's §Tool, `run.mjs`, and `README.md`. The old q10 and q32
  files are kept and labelled as run behind 1.29 MB. `bbr`'s losses on overflow and bytes are named (parent m1). All of these are dated.

## Blockers

None.

## Minors (none blocks)

* **m1, the verdict's scope behind 10 packets.** Behind 10 packets every `cubic-restart` arm stalls, `iw12k` included, so the
  comparison there is made inside a failure that SHORT-QUEUE-FILL-CAUSE may change. Two points follow:
  * The protocol's clause "a frame never shown is a loss on one occurrence", read literally, is met by all three `cubic-restart` arms
    there. None of the protocol's three outcomes covers the baseline losing too.
  * The page reads that clause relative to `iw12k`, which is the sense of the decision, but it does not say so. It should say so, and
    mark the 10-packet half of "240 000 is proposed" **provisional** until the stall's cause is known. The 32-packet half and the pause
    and restart cells stand.
* **m2.** The page's §For the owner, second paragraph (lines 104–108), is still the pre-correction text: "about a fifth of a second
  sooner (from ~600 to ~400 ms)". Behind 10 packets it is 1 762 → 567 ms. The dated paragraph above it carries the right figures. It is
  a wording fix, for the gathering row.
* **m3.** No check covers the caller's half of the fault: that `run.mjs` passes one limit. The rows' `queue` field and the overflow
  counts, which differ by depth, show that it did in these runs. A future edit of `run.mjs` is caught only by the relay's refusal, which
  is enough.
* **m4 (nit, wording that came before this row).** In the page's §Overflowed packets, "1 850–1 860" is narrower than the rows'
  1 842–1 920. "`bbr` overflows 13 000–40 000" leaves out its 0 in pause visits and its 46 141 maximum.
* **m5.** `link_impair_check.sh` has three FAILs on `main`'s relay as well (above). They affect a lab check, not a reader, so no fix
  row is appended here. The gathering row may name them.

## Verdict

The fix closes the parent review's B1, the reruns are the protocol's as written, every figure recomputes, and the verdict follows
the rule. Not merged here: the brief says "not merged", and PR 1054's target is `claude/first-picture-under-cubic-restart`.
**Ready to merge: `claude/first-flight-pause-short-queue`, `751595282`** (PR 1054).
