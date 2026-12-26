# CONTROLLER-CANDIDATE-IN-LAB-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/controller-candidate` at `cf33ad156`, draft PR 963 into
`claude/release-v0`, against the row's brief, its plan (status file, `8f2ac3247`, 03:54 UTC) and §Reviews. 2026-12-26.
Not merged (the row's table line).

## What was checked, and how

* **Tests rerun (measured, this container):** `cargo test` in `server/` with `--features lab-levers` (216 passed, 4
  ignored) and without (194 passed, 4 ignored); `scripts/comment_budget.sh` passes. CI on `cf33ad156`: gate (native),
  gate (lab), parts and deploy green; gate (product) still running when read (04:39 UTC). The full `scripts/gate.sh` was
  not run here (a review that does not merge).
* **Mutants redone:** the evidence's twelve, by `mutants.py` against the module's and `tuning`'s tests
  (`mutants.txt`): all twelve caught, by the tests the evidence's table names. Nine more: five caught (no 4 ms floor,
  q* = min/4, losses counted after the decision, in-flight not taken at the round's start, `sent > start`); four
  survive (m1).
* **Sources, quoted text checked against the documents (fetched 2026-12-26):** RFC 9406 §4.2's `RttThresh` and its three
  constants; RFC 9438's "β_cubic SHOULD be set to 0.7"; draft-ietf-ccwg-bbr-04 (20 October 2025) §2.7's `BBR.LossThresh`
  and §5.5.10.2's `IsInflightTooHigh`; quinn `72f03d4`'s `Controller` (quinn-proto 0.12.0: `is_ecn`,
  `on_spurious_congestion_event`, `bandwidth_estimate`). All verbatim.
* **Rows recomputed** from `lab/candidate-relay/rows/2026-12-26.tsv` (40 runs, 5 rounds × 4 cells × 2 arms, arms'
  order varies by round): every median, range, sojourn and per-round ratio in §5's table is as the page gives it.
* **Lines carried recounted:** 147 lines before the tests, 24 blank, 9 comment, 114 code; +20, +15, +2 elsewhere. As stated.
* **Scope:** no default changes; everything new is under `lab-levers`, and a default-build test refuses the flag.

## Blockers

**B1 · The queue test is not RFC 9406's, while its comment and its test say it is.** `queue_threshold` is
`max(min_rtt / 8, 4 ms)`; RFC 9406 §4.2 is `max(MIN_RTT_THRESH, min(lastRoundMinRTT / MIN_RTT_DIVISOR,
MAX_RTT_THRESH))`, with `MAX_RTT_THRESH = 16 msec`. The doc comment ("RFC 9406's queue threshold") and the test
`the_threshold_is_rfc_9406s` assert 225 ms at a 200 ms minimum, where the RFC gives 216. The evidence says that the
ceiling "is not applied, as in `lab/cc-classify`", which is a precedent, not a reason. *Effect (theory):* above a
128 ms minimum RTT (long cellular and satellite paths) the candidate reads up to `min/8 − 16 ms` more queue as "no queue"
(9 ms more at 200 ms) and skips cuts on losses that met a queue. That is the pushy side, held back only by the 2 %
bound. The relay run is untouched (50 ms: 6.25 ms either way). *Fix, the simplest form:* the RFC's ceiling (a
`clamp(4 ms, 16 ms)` in place of a `max`), the 200 ms case at 216 ms, mutated (the ceiling removed must fail). If the
decision is to keep no ceiling, then the function and the test stop naming the RFC, and the evidence gives the reason.

**B2 · The verdicts at 1 % and at 0.1 % are read against predictions written as the run began, and one claim misreads
the rows.** The only prediction pushed before the first counted run is the plan's (`8f2ac3247`, 03:54): "the candidate
near the link rate at 1 %". The run refutes it: 3.08 of 19.40 Mbit/s. The page's model (`8c27709a7`, 04:05:50) and
its protocol (`d4e9462fe`, 04:07) came after the run started at 04:05. The page says this honestly, then marks the 1 %
cell "holds". Separately, the 0.1 % prediction "queue standing as clean" is refuted by the rows (p50 1.1 ms against the
clean cell's 17.2), and §5's "the candidate also brings back the standing queue a clean Cubic keeps … as designed" is
not what they show: both arms sit at p50 ≤ 1.1 ms, and the candidate's p99 (22.9) is below Cubic's (27.7). *Fix:* the
verdict column states that the registered 1 % prediction is refuted, and that the model agrees after the fact
(derived, not a pre-registered check). The 0.1 % queue sentence is corrected in place, `docs/adr/disk-access.md` §2's
way. The Result's "every cell matched the derived round model" is reworded to match. No rerun; `design.md`'s
measured line is right as it stands.

## Minors (for the gathering row)

* **m1 · The trait's wiring is untested.** The tests drive the seams `note_ack` and `note_end_acks`, so these
  mutants survive: `on_ack` not noting, `on_end_acks` not noting, `on_ack` not forwarded to Cubic, and `clone_box`
  resetting `round_lost`. The relay's ×2.0 at 0.1 % shows the first three wired end to end (derived: each would put the
  candidate at or below `cubic-restart`). `clone_box`, used when quinn opens a migrated path, is covered by nothing.
  `on_end_acks` and `clone_box` can be driven from a test (only `on_ack` needs quinn's `RttEstimator`).
* **m2 · Two copies of the classifier.** `met_no_queue` and `queue_threshold` repeat `lab/cc-classify`'s. The brief's
  "`lab-levers` only" justifies this today. When the candidate is promoted, one copy goes, and B1's ceiling should
  then reach whichever stays.
* **m3 · The transport line doc drops a pointer.** "fixed on `claude/bbr-bound-first-round`, not rerun" became
  "fixed, not rerun", which loses where the fix lives (the line doc's size, presumably).

## Simpler form

None found that is simpler and keeps the brief's `lab-levers`-only boundary. Folding the bound into `lab/cc-classify`
(the plan's option b) would put a product feature on a lab crate. BBRv3's per-packet record is more state for the same
bound. The round-level P (the round's first packet) is a coarser `RS.tx_in_flight`, stated as such in the evidence.

## Verdict

Not ready to merge: B1 and B2 append CONTROLLER-CANDIDATE-IN-LAB-FIX and its review. The code is otherwise as the
brief asks. The measurement's numbers are what its rows say, and the finding that the 2 % bound removes the gain at
1 % on this link stands.
