state: done
started: 2026-12-11 18:54 UTC
heartbeat: 2026-12-11 18:58 UTC
by: qbB14EKC
outputs: this file; docs/queue/BBR-FILTER-FIX-FIX-REVIEW/ (rederive.py, rederive-out.txt, mutants.txt); nothing on claude/bbr-filter-fix changed; no fix row appended (no blocker)
## Resume
2026-12-11 18:57 UTC: done, no blocker. Nothing to resume.
2026-12-11 18:54 UTC: claimed.

## What was reviewed

`claude/bbr-filter-fix` `2e159fb5d..0bb86f594` (8 commits), `docs/queue/BBR-FILTER-FIX-FIX.md` at `31305ebb3` and at the rule's
commit `50406d4fb`, against `docs/queue/BBR-FILTER-FIX-REVIEW.md` and its directory. Written by a session that wrote none of
BBR-FILTER-FIX, its review or its fix.

## Confirmed

* **B1 closed: the rule before the rows.** The arms' theory, predictions, arms, firm differences, rule and never-claimed are in
  `50406d4fb` (committed 18:02:04 UTC) and byte-identical in the final status file (diffed). The first counted row is stamped
  `2026-12-11T18:05:41.839Z`; `verdict.py`'s `--arms` reading is at `b1f2ded2d` (18:01:06) and unchanged to the tip.
  240 visits, one per arm, form, cell and round (4 × 3 × 4 × 5), in a rotated order of the four arms per form and cell.
* **The rows re-derived with a script of my own** (`rederive.py`, its own bootstrap, seed 20261211, 5 000 draws; output beside
  it): 0 errors, 31 void; the firm differences equal (first windows AB, AA 241 065-241 066 B, I12 12 135-13 066, I38
  39 465-39 466, none outside [W0, 2 W0], no first batch with a loss); banners `initial_window=12000`, `=38400` and none; blown
  per form equal (LOSS 10, 8, 6, 11; DEEP18 0, 0, 0, 1; JIT 15, 17, 15, 16 of 20) with every one-sided Fisher p equal to four
  places; median lost, sent, overflow and first loss equal; **all 78 time readings equal** to the verdict file in ratio (±0.0015)
  and word. Tallies: first picture costs I12 9 of 12, I38 11 of 12; other readings cost I12 6 of 27, I38 3 of 27; none helps.
  Pooled first-picture medians AB 1 408 / 1 550 / 2 617 ms, I12 +110 / +86 / +461, I38 +194 / +172 / +271 (the fix's +87 and
  +462 are the same medians rounded the other way). The verdict follows by the rule.
* **The source**: quinn-proto 0.11.19 `congestion/bbr/mod.rs` line 658 `const K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200;`,
  line 543 `initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE`; `connection/pacing.rs` line 92
  `let new_tokens = window as f64 * 1.25 * elapsed_rtts;` (read from the checksummed crate).
* **M1 closed** against `BBR-FILTER-FIX-REVIEW/rederive-out.txt`: `verdict-1211.txt` now prints 27 readings, 2 unreadable (LOSS X
  fill, exact), 5 on one visit, JIT K jump 2.53 [1.22-3.07] named; the new test fails on V1 (the old silent drop).
* **M2 closed**: §7 and the transport line label the cause theory, the srtt-proxy 6 of 18 and both alternatives named.
* **M3 closed**: `a_low_app_limited_sample_is_not_offered` passes on the tip and fails on the review's mutant Q1 (run here in the
  patched crate). **m1**: JIT's void visits rose 7-15 times (median 11), LOSS's 7-12 (median 11), re-counted here from
  `rows-1211.jsonl`. **m2**, **n1** (Q2 untested, said so), **n2**: in §7 as the review asked. T1 (`windowFirst` from the last
  row) fails the new trace test.
* **Nothing else changed**: `rows-1211.jsonl` and `rises-1211.txt` untouched; the rest of the diff is the arms' rig (`run.mjs`,
  `trace.mjs`), their rows and readings, §7's corrections, §8 and the transport line.

## Findings

No blocker, no major.

**n1**: §8 and the Resume say the first counted row came at 18:07; the rows' first stamp is 18:05:41 UTC. Both are after the
rule (18:02:04), so nothing turns on it.

**n2**: the transport line's "both cost the first picture ... and the exact frame" is wider than §8: I38's exact frame ties on
LOSS (1.017 [0.974-1.122]); it costs on DEEP18 and JIT only. §8 says it exactly.

**n3** (an observation for the next rule, not this one): the A/A arm's lost bytes swing by ×20 on LOSS (AB 3.45 MB, AA 0.16 MB),
as §8 says; a byte reading on this relay needs more than 20 visits a form to decide anything.

## Result

1. **No blocker**: B1 is closed: the owner's initial-window arms ran under a rule committed 3.5 minutes before the first row,
   unchanged since; my own script re-derives all 78 readings, the wire counts and the firm differences exactly.
2. **The verdict stands**: under the release's `bbr`, starting at 12 000 or 38 400 B instead of 240 000 B helps in no reading
   and blows up no fewer visits; it costs the first picture (I12 9, I38 11 of 12 readings) and the exact frame.
3. **M1-M3, m1, m2, n1, n2 closed**; each new test fails on its mutant (Q1, V1, T1, run here).
4. Three nits (the first row's time, the transport line's I38 exact frame, the A/A byte swing).
5. **Fixtures and limits** (the reviewed run's): `dbts_b1-q8-g8` with `dbts_b1`, one DBT volume; the userspace relay's LOSS,
   DEEP18, JIT on one 4-vCPU container, headless Chromium, software decode; 5 rounds, 3-5 kept visits a reading, 31 of 240
   voided by the relay's timing guard; no host, phone or radio. This review re-ran no visit: rows read, crate tests and
   mutants run.
6. Owner decision: none; the BBR-FILTER-FIX chain ends here with no fix row.

*For the owner, in plain words*: I checked the run that answers your question about BBR's bigger first burst. The rules for
judging it were written down before the first measurement and never changed afterwards. My own script, written separately,
gets every number the run reports. The answer holds: on these test links the 240 kB start costs nothing. Starting smaller
made the first picture 0.1 to 0.5 s slower and the lossless frame slower too, and it did not reduce the lost bytes. The three
fixes the earlier review asked for are in, and each new test fails when I break the code it guards. Only small wording slips
are left. One of them: the summary line says the exact frame is slower under both smaller starts, but under the 38 kB start
that is true on two of the three links, not all three.
