# CONTROLLER-CANDIDATE-IN-LAB-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/controller-candidate` at `75e913092` against `cf33ad156`
(the reviewed tip), draft PR 963 into `claude/release-v0`, by the fix row's brief, `CONTROLLER-CANDIDATE-IN-LAB-REVIEW/findings.md`
B1 and B2, and §Reviews. 2026-12-26. Not merged (the row's table line).

## What changed

Three commits, three files: `server/src/transport/bounded_classify.rs` (one line of code, two doc lines, one test's cases),
`docs/transport/evidence/candidate-on-a-relay.md` (§1, §2, §3, §5), `docs/lines/transport.md` (one table cell). Nothing
else; `lab/cc-classify` and `docs/transport/design.md` untouched, as the brief says.

## B1 · closed

* **Source (fetched 2026-12-26, rfc-editor.org, verbatim):** §4.2: "RttThresh = max(MIN_RTT_THRESH, min(lastRoundMinRTT /
  MIN_RTT_DIVISOR, MAX_RTT_THRESH))"; §4.3: "MIN_RTT_THRESH = 4 msec", "MAX_RTT_THRESH = 16 msec", "MIN_RTT_DIVISOR = 8".
  `(min_rtt / 8).clamp(4 ms, 16 ms)` is that expression (derived: `max(a, min(x, b))` = `clamp(x, a, b)` for a ≤ b).
* **Test:** bars 24, 90, 216 ms at minima 20, 80, 200 (floor, eighth, ceiling), each 0.1 ms under and at the bar.
* **Tests rerun (measured, this container):** `cargo test` in `server/` with `lab-levers` 229 passed (216 + 7 + 1 + 5),
  without 206 (194 + 6 + 1 + 5), 4 ignored each, as the fix row says. `scripts/comment_budget.sh` ok.
* **Mutants redone, my own set** (`mutants.sh`, `mutants.txt` here): the ceiling removed (cf33ad156's form), ceiling 17
  and 15 ms, floor 5 and 3 ms, no floor, divisor 7 and 9: all eight caught, each by `the_threshold_is_rfc_9406s`
  (the divisors by more tests too). The file restored after each.

## B2 · closed

* **Commit times (git):** the plan `8f2ac3247` 03:54:33; the round model `8c27709a7` 04:05:50; the protocol
  `d4e9462fe` 04:07:07; first rows `95cffdf39` 04:11:32. The plan's text is the "registered" column's: the candidate
  near the link rate at 1 % and Mathis's at 3 %, `cubic-restart` at Mathis's in both; no prediction at 0 or 0.1 %.
  The run's start at 04:05 is the builder's own account; no row carries a time, so it cannot be checked from the repository.
* **Rows recomputed** (`lab/candidate-relay/rows/2026-12-26.tsv`, 40 runs): every median, range and sojourn in §5's
  table as given; the corrected sentence's p50 1.13 against the candidate's clean 17.21 and p99 22.87 against
  `cubic-restart`'s 27.70 at 0.1 % as given; the rows hold only p50 and p99, as the page says.
* The 1 % registered prediction is marked refuted (3.08 of 19.40) in the table, the verdict and the original row's
  Result (corrected in place, marked); the model's agreement is labelled after the fact; the queue sentence is
  corrected in place, `disk-access.md` §2's way. No stale form remains (grep for "not applied", "brings back",
  "every cell matched", "225").

## Minors (for the gathering row; none blocks)

* **n1 · Two times for the protocol.** §4 says "wrote this protocol at 04:10 UTC"; §5's new text says §4 was pushed at
  04:07, and `d4e9462fe` is 04:07:07. One of the two is wrong (the commit supports 04:07).
* **n2 · "holds" without a registered tolerance.** The plan gave no band, so the registered column's "holds" at 3 %
  (−12 %, −9 %) and for Cubic at 1 % (−4 %) is judged against §4's ±25 %, written after the start. The numbers are on
  the page; the word should say which band.
* **n3 · Section numbers.** §1 cites the three constants as §4.2's; they are in §4.3.
* **n4 · The original row's Result still says "q* at 20 and 200 ms"** (ledger, `CONTROLLER-CANDIDATE-IN-LAB.md`), now
  20, 80 and 200; the fix row's Result has it right.

## Simpler form

None: a `clamp` in place of a `max` is the simplest form of the ceiling, and it removes nothing else.

## CI

On `75e913092` (read 05:01 UTC): gate (native), gate (lab), deploy, parts green; **gate (product) red** on one test,
`transport::server::tests::quic_and_the_websocket_present_one_certificate`, panicked at `server.rs:617` binding its
WebSocket port: "Address already in use (os error 98)" (job 160457307857). Not this change: the file is untouched, the
product build does not compile `bounded_classify.rs`, and the same test passed here in the default build (194 passed).
It is the race SERVER-TEST-PORT-PAIR fixes (PR 946, `claude/server-test-port-pair`, reviewed, not yet in
`claude/release-v0`), so no fix row is appended. The job was not rerun (this row's instructions allow none); the merge
wants gate (product) green on a rerun or after PR 946. The full `scripts/gate.sh` was not run here (a review that does not merge).

## Verdict

No blocker. Ready to merge: `claude/controller-candidate`, `75e913092`.
