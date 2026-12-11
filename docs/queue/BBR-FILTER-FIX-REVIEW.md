state: done
started: 2026-12-11 17:30 UTC
heartbeat: 2026-12-11 17:34 UTC
by: n8AzDsCd
outputs: this file; docs/queue/BBR-FILTER-FIX-REVIEW/ (rederive.py, rederive-out.txt, mutants.txt, sources.txt); BBR-FILTER-FIX-FIX and its review appended to docs/queue-2026-12-09.md; nothing on claude/bbr-filter-fix changed
## Resume
2026-12-11 17:34 UTC: done, blocker B1 (the owner's initial-window arms neither run nor named), fix loop appended. Nothing to resume.

## What was reviewed

`claude/bbr-filter-fix` `2e159fb5d` (from `claude/bbr-cost` `a22d0bf4a`), `docs/queue/BBR-FILTER-FIX.md` at `3f2cfbc99`, the brief in
`docs/queue-2026-12-09.md` as amended 12-11 16:59 UTC (`c95b45623`). Written by a session that wrote none of it.

## Confirmed

* **The rule before the rows**: the rule is in `4dbc978f2` (16:44:09 UTC) and unchanged to `3f2cfbc99`; the first counted row is
  stamped 16:44:47 (`85a5d79ac`); the smoke's 3 visits are not in the rows.
* **The rows re-derived** (`BBR-FILTER-FIX-REVIEW/rederive.py`, its own bootstrap, seed 7, 4 000 draws; output beside it): 180 visits,
  81 void; check 1 equal (LOSS 27/27 and 3/13, DEEP18 0/0 and 8/40, JIT 33/34 and 3/6; the JIT exception is AB J3 round 1, 1.56 MB lost,
  estimate 4.80 MB/s, just under 2x); falls equal from both the `decreases` field and the estimate series (AB, AA: 0 in 120 visits; AF:
  LOSS 25, DEEP18 52, JIT 14); the 18 void visits equal (LOSS 7, JIT 11); blown per form, one-sided Fisher p (0.9085, 1.0000, 0.4405),
  median lost and sent bytes equal; the 20 readings the verdict prints equal to three decimals in ratio and interval.
* **The intervention took effect** (measured): AF's estimate fell 91 times, never under AB or AA, so the flag reached the filter.
* **The patch against quinn's source**: `scripts/patch_crate.sh quinn-proto` applies all three patches to the checksummed 0.11.19 crate,
  also inside the worktree's `target/`; the hunk replaces exactly `if !app_limited && self.max_filter.get() < bandwidth` in
  `bw_estimation.rs`, `MinMax` (10 rounds, Nichols' filter) untouched; rounds come from quinn's packet-number round count. Its 3 tests
  pass. **Source**, draft-cardwell-iccrg-bbr-congestion-control-00 §4.1.1.5, fetched 12-11 (`sources.txt`), quoted verbatim in
  `bbr-cost.md` §7: "if (rs.delivery_rate >= BBR.BtlBw || ! rs.is_app_limited)".

## Findings

**B1 (blocker): the owner's amendment of 12-11 17:00 is neither run nor named.** The row's brief gained "**an initial-window arm too** ...
add arms with `--initial-window-bytes` 12 000 and 38 400 under the release's `bbr`, first picture and overflow read beside the others"
at 16:59:37 UTC (`c95b45623`), before the row's pushes of 17:08, 17:17 and 17:29 (the procedure: "At each push, fetch this file again and
re-read the brief"). No arm, row, rule line or word about the initial window is in the status file, `bbr-cost.md` §7 or
`lab/bbr-filter/`; the row closed `done`. The question (a fresh connection now starts at quinn's 240 000 B, not the 12 000 B the
release ran before) is unanswered.

**M1: 7 of the rule's 27 time readings are dropped silently.** `verdict.py` `reading()` returns nothing when AF or AB has fewer than 2
kept visits, and prints nothing; the rule makes fewer than 4 *provisional*, it drops none. Missing: LOSS X fill and exact (AB 0 kept),
DEEP18 J1 fill and jump (AF 1), JIT K fill, jump and refill (AB 1). Re-derived: JIT K jump AF/AB 2.53 [1.22-3.07], a **cost**
(provisional, one AB visit); the rest ties. "18 of 20 readings tie, two costs" should read 27 readings, 7 unreadable or on one visit,
named.

**M2: the cause of the void is labelled measured; the trace cannot show it.** §7 and Result 1: "**Why, measured from the same traces**: the
estimate keeps setting new maxima ... each new maximum restarts the filter's 10-round window". The trace logs neither the round count nor
whether a sample was app-limited, so "10 rounds" is not visible in it. Using the visit's last srtt as the round (`rederive-out.txt`, the
gap/10srtt column), the longest gap between rises exceeds 10 rounds in 6 of the 18 void visits (1.01 to 1.35), where a fall was due if
samples were offered. The rises are measured; that they are the whole cause is **theory**, with the alternative (app-limited stretches
offer no sample, so nothing expires; rounds longer than the last srtt under a filling queue) named, or the trace given `round` and
`app_limited` and the 18 visits read again.

**M3: the patch's app-limited half is untested.** The mutant `true => bandwidth > 0` (every app-limited sample offered, which would let
idle stretches pull the estimate down) passes all three tests (`mutants.txt`, Q1). A test with an app-limited low sample after a high
one, under `every_sample`, kills it.

**m1: JIT's void visits are explained with LOSS's numbers.** §7 quotes LOSS's rises above 2x (median 5, 422 ms apart); on JIT, AF's
median rises above 2x is 0 (`rises-1211.txt`), yet 11 JIT visits are void. Counting every rise, JIT's void visits rose 7 to 15 times;
JIT's own numbers belong beside LOSS's.

**m2: the firm difference was conditional, not firm.** Theory makes a fall certain only after ten rounds with samples offered and no new
maximum; the rule asked for a fall in every fill over 1.5 s without that condition. The void stands by the rule as written; the next rule
states the condition.

**n1**: "That is BBRv1's rule": the patch's app-limited half is `max < bandwidth`, the draft's `>=`; an equal app-limited sample does not
refresh the maximum's round. Say so, or use `<=` (Q2 in `mutants.txt`, untested either way).

**n2**: one visit (AB LOSS X round 4, void, 5 kB lost) has two connections in its trace slice; harmless here, worth a line in the limits.

## Result

1. **One blocker, B1**: the initial-window arms (12 000 and 38 400 B under `bbr`, against the release's 240 000 B) the owner added at
   17:00 were not run or mentioned; BBR-FILTER-FIX-FIX and its review are appended.
2. **The run itself re-derives exactly** (script of its own): rule before rows, check 1, the 18 void visits, blow-ups, Fisher p, bytes,
   the 20 printed readings; the flag reached the filter (91 falls under AF, 0 under the release).
3. **M1**: 7 of 27 time readings dropped silently, one of them a provisional cost (JIT K jump x2.53, one AB visit). **M2**: the void's
   cause is labelled measured but rests on rounds the trace does not log; 6 of 18 visits had a gap over ten rounds by the srtt proxy.
   **M3**: the patch's app-limited half survives its mutant.
4. **Fixtures and limits** (the reviewed run's): `dbts_b1-q8-g8` with `dbts_b1`, one DBT volume; the userspace relay (LOSS, DEEP18, JIT) on a
   4-vCPU container, headless Chromium, software decode, 5 rounds, 81 of 180 visits voided by the relay's timing guard; this review
   re-ran no visit, only the crate's tests and two mutants.

*For the owner, in plain words*: the run that tried letting BBR forget its old speed readings was done carefully, and I got the same
numbers from my own script: the switch did reach BBR, and it did not reduce the waste on the lossy links. Three things need fixing. The
main one: you added, at 17:00, a second question to the same row, whether the bigger first burst BBR now sends (240 kB instead of 12 kB)
costs anything, and that part was never run; a new row does it. Second, the summary counted 20 timing comparisons where its own rule
defines 27; the missing 7 had too few clean visits, and one of them hints at a slower jump. Third, the explanation of why the switch
failed (new high readings keep arriving) fits most visits but cannot be proven from what was logged, so it should be called a theory
until the log records round trips.
