state: done
started: 2026-12-09 15:46 UTC
heartbeat: 2026-12-09 15:47 UTC
by: QsZo5BjF
outputs: claude/work-ledger: this file. Read only: claude/host-cc-policer a33c1595e against 6d527b85c; claude/work-ledger d3527c1e5 (docs/queue/HOST-CC-POLICER.md) against 42cd9d049. Nothing run against the host, no branch of the row's touched, no PR.
## Resume
2026-12-09 15:46 UTC: claimed (docs/queue-2026-11-30.md and docs/queue-2026-12-05.md have no due row; the client file's VIEWER-FLOW is running and its dependants wait; the first due row of docs/queue-2026-12-09.md). Next: read docs/queue/HOST-CC-POLICER-REVIEW.md, the fix a33c1595e on claude/host-cc-policer, and check B1, m1, m2, n1 against the review's raw rows; nothing run against the host.
2026-12-09 15:47 UTC: done, no blocker, one nit. Next: nothing for this row; the HOST-CC-POLICER loop is closed.

## Inputs read

* The brief (`docs/queue-2026-12-09.md`), `docs/queue/HOST-CC-POLICER-REVIEW.md` (B1, m1, m2, n1) and its rows
  `paths-blind.txt` and `rate-blind.txt`, the fix's status file.
* The fix's whole diff: `git diff 6d527b85c a33c1595e` (three files: `docs/transport/evidence/controller-real-path.md`,
  `docs/lines/transport.md` T1, `docs/transport/design.md`'s Open line) and `git diff 42cd9d049 d3527c1e5` on the ledger
  (`docs/queue/HOST-CC-POLICER.md` and the fix's status file only).

## Findings

* **B1 closed.** No line in the three docs or in HOST-CC-POLICER's Result and plain words still says the fills stayed below
  the cap (`git grep -iE "never met|below (the|its) cap|never reached|no loss reached|loss-free below|cap never|never got near|15-17"`
  on the branch: every hit is a quoted old text inside a dated correction, or the new sentence that withdraws it). Each
  corrected number matches the review's rows: 56.0 Mbit/s A and AA, 49.7 B (`rate-blind.txt`, medians, lower bounds); 1.29
  against 0.49-0.50 MB at the first row (`paths-blind.txt`); the verdict and its intervals unchanged. The explanation now says
  the policer reading is unresolved by 1 s rows, and the later row's need is finer rows or a fill at the cap for seconds.
* **m1 closed.** Per-arm medians 1.016 A, 1.008 AA, 1.003 B and maxima 1.24, 1.11, 1.17 are `paths-blind.txt`'s (1.242,
  1.111, 1.165; medians 1.016, 1.008, 1.003); "one A fill above 20 %" holds (only A's 1.242 exceeds 1.2).
* **m2 closed.** 73 sessions = 20 A + 26 AA + 27 B (`rate-blind.txt`); 71 whole fills and two cut AA sessions (4.01 and
  4.29 MB; `paths-blind.txt`'s AA range starts at 4 005 431 B); the packet count stated as including their partial sends.
* **n1 closed.** The protocol stamp reads 11:09 UTC, as `docs/queue/HOST-CC-POLICER.md` line 10 and its §Protocol amended.
* **Nothing else changed**: the evidence's table, frame-0 bullet, protocol and rows pointer are untouched; the ledger diff
  touches only HOST-CC-POLICER's Result bullets 2, 3, 5, 6 and the plain words, each with a dated correction and the old text.
  Old texts are kept (the evidence's §Correction quotes each withdrawn phrase).
* **n2 (nit, not a blocker)**: the evidence's path-rows bullet says the rates are "at or above the about 53 Mbit/s cap", but
  B's median is 49.7, below it as a lower bound; the Result and the Verdict say "about the cap", which is the accurate
  form. The wording came from the review's own B1 text. A one-word edit whenever the file is next touched; no row appended.

## Result

* HOST-CC-POLICER-FIX closes B1, m1, m2 and n1 as the review stated them; every corrected number is the review's re-derived
  row; the verdict (BBR -6.9 % and -7.5 %, *measured*) is unchanged and nothing else moved. No blocker; one wording nit (n2).
* Fixtures and limits, as the row ran them: the lab host (cap about 53 Mbit/s each way); three GitHub-hosted runners
  (westcentralus, us-west-2, westus2; 4 vCPU, software decode); one series `dbts_b1-q8-g8`; one session at a time; no link
  profile; server path rows at 1 s, run P only, 3 blocks. This review re-derived nothing new: it checked the fix's text against
  the review's rows.

**For the owner, in plain words**: an earlier check found that the explanation attached to the BBR result was wrong: it said
the transfer never got near the link's speed limit, when in fact the server sends almost the whole volume in about one second
at roughly that limit. A fix rewrote that explanation in the evidence page, the transport line and the row's own summary,
keeping the old wording visible as a correction. I checked every corrected number against the reviewer's re-computed rows and
they match; the result itself (BBR loads the DBT volume about 7 % faster on the lab host) did not change. One tiny wording
point remains (one sentence says "at or above" the limit where "about" is right for BBR's side); it changes nothing. Nothing
to decide.
