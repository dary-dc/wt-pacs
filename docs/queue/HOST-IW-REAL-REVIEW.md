# HOST-IW-REAL-REVIEW

state: done
started: 2026-12-09 12:17 UTC
heartbeat: 2026-12-09 12:21 UTC
by: jKvDAg57
outputs: claude/work-ledger: this file; raw rows in docs/queue/HOST-IW-REAL-REVIEW/ (blind.py, written here without reading analyze.py or assign.py; u-, d2-, u2-job-rows.txt, the round lines of the runners' job logs fetched from the GitHub API, jobs 148185704939, 148232757224, 148254992578; rederived.txt at margins 0, 1000 and 3000 ms; cwnd-first-row.txt); docs/queue-2026-12-09.md: HOST-IW-REAL-FIX and HOST-IW-REAL-FIX-REVIEW appended (aa03400cc). Nothing run against the host, no branch of the row's touched, no PR.
## Resume
2026-12-09 12:17 UTC: claimed (HOST-IW-REAL done at bab825f57, 11:57).
2026-12-09 12:21 UTC: done. Next: HOST-IW-REAL-FIX, then HOST-IW-REAL-FIX-REVIEW (a session that wrote none of the three).

## Inputs read

* The brief (`docs/queue-2026-12-09.md`), the program's rank 1 with its M1, m1, m2 corrections (`docs/queue/TRANSPORT-HOST-PROGRAM.md`),
  HOST-IW-REAL's protocol and its amendment (written 09:18 and 09:22 UTC, before any measured row), its Result,
  `claude/host-iw-real` bab825f57 (the evidence, `design.md`'s line, `docs/lines/transport.md` T2, `jump.mjs`).
* **Rows from their sources, not the row's copies**: the runners' job logs from the GitHub API (runs 48270172919, 48283729500,
  48290097111); the host's answers from `lab-host/results` (jobs `20261209-0923-iw-real-u`, `-1041-iw-real-d2`,
  `-1118-iw-real-u2`). The row's `*-host/` copies are the same git trees (01463f82c, 143397913, 97fa02740).

## Findings

**Reproduced (measured, re-derived blind).** blind.py, written from the protocol alone (a check placed in a slot only whole and
1 000 ms clear of both ends; per-block medians; paired fractions of A; median over complete blocks; 10 000 block resamples,
seed 1), gives every number of the evidence's table to the 0.1 %: first picture B−A −9.5 % [−9.6, −8.9] (U, 4 blocks),
−8.4 % [−9.6, −6.5] (D2, 12), −9.9 % [−10.2, −9.3] (U2, 11); fill −11.4, −6.6, −11.0 %; checks placed 141, 321, 280 with the
same arm counts. **No check failed inside a slot** in any arm (the 5, 7 and 16 failures, and the runs' red conclusion,
"net-check: 16 of 452 checks failed", all fall across a switch). **The verdict holds at margins 0 and 3 000 ms** (B−A first
picture −7.9 to −9.9 %, every interval excluding 0, A/A at most 1.4 % on that reading). **The flag took effect** (derived,
one slot pair of run U): the first path row at 1 s shows cwnd 587 921 B in slot 7 (B) against 191 667 B in slot 5 (A), ×3.07.
**By the rule as written, B is adopted within its cells.**

* **B1 (blocker): the result moves a default that is the owner's call, past a measured cost its cells do not cover.**
  `docs/transport/design.md`'s Decided line now reads "38 400 B decided on a real path", *whose* "measured rule", and HOST-IW-REAL
  item 6 says the build is owed with "no owner word needed". But the line it replaces held the owner's decision: "*proposed,
  opt-in* since row 191 (the owner, 2026-10-13): the default is quinn's 12 000" (`docs/transport/link-conditions.md` item 3), and
  "the window stays the owner's call" (`docs/transport/transport-conclusions.md` §3). The one cost on record, a 250 KB ask at
  80 ms behind a 10-packet queue **+11.8 %** (measured, relay, same section), is the case this row's cells cannot reach (the
  evidence says so: "Not decided here: an ask behind a queue"). The coordinator's rule adopts without asking only "a measured
  winner with no trade-off"; this one has a measured trade-off elsewhere. And the evidence does not say that 38 400 B departs
  from the standard's recommendation: "Endpoints SHOULD use an initial congestion window of ten times the maximum datagram
  size (max_datagram_size), while limiting the window to the larger of 14,720 bytes or twice the maximum datagram size"
  (RFC 9002 §7.2, as `docs/lines/proposals.md` P4 quotes it). The program's "adopt-if-no-regression: no owner word needed" was
  written before this; the program predicted the queue case would be refused by "the rule's no-regression clause", which no
  cell here could trigger. Fix: HOST-IW-REAL-FIX.
* **m1**: "A/A at most ±1.1 %" (HOST-IW-REAL Result item 1; `docs/lines/transport.md` T2) holds for the first picture only;
  D2's fill A/A is **+1.7 % [+1.0, +2.6]**, excluding 0 (measured; the evidence's bullet says so, the summaries do not).
* **m2**: `jump.mjs`'s fix (a page error ends the visit) has no test; it was tried once on a local page, not committed, not
  mutated (CLAUDE.md, *Mutate every new test*). It also ends a visit on **any** uncaught page error, not only a refused
  handshake. No effect on these rows (0 failures in a slot), but a benign error in a later row's slot would now read as a failed check.
* **n1**: `firstShownMs` is on the page's clock from navigation, `fillMs` from the fill's issue in the view worker
  (`client/view/controller.js`, `now() - this.issuedAt`); the table sets them side by side without saying so.
* **n2**: `dbts_b1-q8-g8` stands on one run (D2, centralus) after run D was withheld; the program asked 2 runs × 12 blocks.
  "Three runner runs in two regions" is true of the whole, not of each series.

## Result

1. **The measurement is sound and reproduced** (measured; fixtures: the lab host at release-v0 621caeaa5, `host` mode, its
   path capped near 53 Mbit/s each way outside both machines; GitHub-hosted 4-vCPU runners on SwiftShader in us-west-2, 197 ms,
   and centralus, 143 ms; `usb_cine` twice, `dbts_b1-q8-g8` once, its first picture the view's, not exact; one viewer at a
   time, fresh sessions, no queue in front of the ask). The rule written before the rows is met in all three runs.
2. **One blocker, B1**: the default does not move on this row. 38 400 B wins at rest on a real path; whether it becomes the
   default is a trade-off (the queued ask's +11.8 % on the relay, the RFC's SHOULD) for the owner's word, or for the queued
   case run on the host. Minors m1, m2 and notes n1, n2. Fix loop: HOST-IW-REAL-FIX, then its review (`docs/queue-2026-12-09.md`).
3. `docs/lines/transport.md` on the row's branch is left to the fix (a review pushes nothing to the author's branch).

**For the owner, in plain words**: I re-checked the initial-window test from the raw logs, with my own script, without
looking at the first session's. Every number came out the same: starting each connection with a bigger first burst
(38 400 bytes instead of 12 000) showed the first picture about 0.2-0.3 s sooner and finished loading 7-11 % sooner, on
the lab host's real internet path, and the server logs confirm the bigger burst was really in effect. The test is good.
What I flag is the conclusion's reach: in October you decided to keep 12 000 as the default and the bigger one opt-in,
because an earlier lab test found it about 12 % slower when a request has to squeeze through a small network buffer, and
the internet standard recommends the smaller start. Today's test had no such buffer in the way, so it cannot show that
cost is gone. So I recommend: record the win, keep 12 000 as the default for now, and either run the bigger start in the
queued-request test already planned on the host (HOST-ASK-QUEUE), or decide it yourself knowing the trade. A small fix row
corrects the documents to say that.
