state: done
started: 2026-12-12 05:12 UTC
heartbeat: 2026-12-12 05:16 UTC
by: BzJn1bVn
outputs: this file; docs/queue/BBR-HOST-THREE-REVIEW/ on claude/work-ledger (rederive.py, rederived.txt, unclosed.py, unclosed.txt); claude/bbr-host-three (docs/lines/transport.md, one line); fix rows BBR-HOST-THREE-FIX and -FIX-REVIEW appended to docs/queue-2026-12-09.md. Reviewed: claude/bbr-host-three cb326c553 (bbr-cost.md §BBR-HOST-THREE, its rule 683eff51c, lab/bbr-host-three/read.py), claude/net-check 3d991e1c8 (tcp-flow.mjs, rounds.mjs FT and T), docs/queue/BBR-HOST-THREE.md and docs/queue/BBR-HOST-THREE/, lab-host/results 20261212-0235-b3-clean, -0303-b3-loss, -0329-b3-burst, -0357-b3-deep, -0424-b3-policer, net-check runs 48920128200, 48922864622, 48925433089, 48927977204, 48930542940. Nothing changed on the reviewed branches but the line doc, nothing run against the host, no PR (none named).

## Resume

2026-12-12 05:16 UTC: **done.** Nothing to resume. Next: BBR-HOST-THREE-FIX, then its review.
2026-12-12 05:14 UTC: rows equal the five workflow logs, host files equal lab-host/results; rederive.py run; unclosed sessions counted.
2026-12-12 05:12 UTC: claimed.

## Findings

**Two blockers (B1, B2), two minors (m1, m2), one nit (n1).** The rows, the host files, the firm checks, every time ratio and
interval, the noisy calls, and the fairness flow's goodput stand.

**How it was checked (blind).**
1. *Rows against the workflow logs*: `lab/net-client/read.sh` (from `claude/net-check`'s head) run again on the five net-check runs;
   each output equals `<profile>-rows.txt` (343, 280, 280, 247, 49 lines; `diff` empty).
2. *Host files*: every `<profile>-host/` byte-equal to `lab-host/results/results/<job>/` (`diff -r` empty, five jobs).
3. *Firm checks from the job files*: (1) `profile.csv` applied before slot 0 and cleared after slot 15 in all five; netem's dropped
   counters 173 317 (`clean-40`), 59 639 (`loss1-40`, `loss 1%`), 85 703 (`burst1-40`, `gemodel`), 99 316 (`deep-18`), 214 938
   (`policer-10`); (2) 16 slots each, order B R AR C / R C B AR / C AR R B / AR B C R (a Williams square: each arm once per position,
   each ordered pair once), every slot's flags its arm's, slots 90 000-90 003 ms (150 000-150 053 under the policer); (3) the flow alone
   38.1 Mbit/s on `clean-40` (n 18 placed, 30 in all, same median); (4) `deep-18`: B lost over 1 MB in 9 of 14 visits by my reader:
   **void, as the run says**. The web container's TCP printed `cubic`, `tcp_slow_start_after_idle` 1 in all five.
4. *My own reader* (`rederive.py`, from the rule alone: placement with the 1 000 ms margin, ratio of medians, a 5 000-draw percentile
   bootstrap with another seed, the 10 % guard, block medians over ×1.5 noisy): every n, median, ratio and verdict in the time table
   equals `read.py`'s and the evidence's; intervals within 0.01.
5. *The fairness flow re-derived*: `tcp-flow.mjs`'s `goodput()` is (b1 − b0)·8 / ((t1 − t0)·1000) between the first and last 250 ms
   stamps inside [t0 + 5 000, end], Mbit/s; every FT and T line has `from` = t0 + 5 000. The beside ÷ alone medians re-derived from
   the printed values: `clean-40` B 0.81, R 0.90, AR 0.87, C 0.89; `deep-18` B 0.67, R 0.86, AR 0.58, C 0.85; `policer-10` C 0.83 (n 1);
   all equal. The stamps themselves were not kept (n1), so as a cross-check by conservation (**derived**): on `clean-40` the flow's
   goodput plus the arm's server-sent bytes over the same window is 35-42 Mbit/s in 22 of 23 FT checks against the 40 Mbit/s profile
   (the first FT check of the run 20.0), and 15.4-18.2 on `deep-18`'s 18 Mbit/s: the goodput figures are consistent with the link.

**B1. The verdict says option 10's time is "within the guard" on random loss; by the rule it is worse in two cells and undecided in
six.** The rule: "**Decided** when the interval excludes 1 and the ratio is beyond ±10 %; else **not decided** … a cell where one arm's
block medians spread more than ×1.5 is called noisy and gives no verdict" (**source**, 683eff51c). C ÷ B on `loss1-40`: J1 0.87 noisy,
J3 0.56 noisy, F 0.93 noisy, **FT 1.32 [1.07-1.56] worse**; on `burst1-40`: **J1 1.36 [1.01-1.54] worse**, J3 0.82 noisy, F 1.16
[0.94-1.22] not decided, FT 1.26 noisy (**measured**, both readers). No cell is decided a tie, and 1.16 is outside the ±10 % guard. Yet
§BBR-HOST-THREE's Verdict says "Option 10 (C) keeps the release's time within the guard on both random-loss profiles' fills", Result
item 6 "keeps the release's time within the guard on random loss", the plain words "about as fast as the release's BBR", and
`docs/lines/transport.md` "option 10's fill within the …". A "not decided" or "noisy" cell is not a tie; the owner-facing verdict
reads as a tie the rule did not find. Fix: BBR-HOST-THREE-FIX.

**B2. The wire table counts only sessions with a closing row; a third of the fills have none, and one prediction outcome does not
survive them.** `arms.sh` recreates the server each slot; a session still open at the slot's end (it closes on the idle timeout, ~30 s
after its visit) is killed without a closing row and keeps only its widest-window row, often mid-fill (sent 2.4-7.5 MB of a 7.52 MB
fill). `summary.py` (`read.sessions()`) takes closing rows only, so of the sessions over 1 MB it leaves out 42 of 117 (`clean-40`),
25 of 94, 34 of 91, 32 of 86 and 14 of 39 (**measured**, `unclosed.txt`), while the table's header says "every session over 1 MB".
Counting them, with blown as a range (already over 1 MB at the kept row, to all of them):
* `burst1-40` AR blown 18-28 of 31, B 18-22 of 28: "AR: blown fewer than B … **failed** on `burst1-40` (15 of 18)" is **not read**;
  the Verdict's "blew 15 of 18 visits on `burst1-40`" and Result item 4's "AR blew 15 of 18" hold only for the closed 18.
* What stands: `loss1-40` B 24-26 of 29 against C 0-7 of 28 (C's 7 open sessions at 0.00-0.05 MB lost at their kept row);
  `burst1-40` B 18-22 of 28 against C 0-7 of 23 (0.00-0.05 MB); `clean-40` AR 10-20 of 31 against B 24-25 of 31 ("AR least" holds).
  "C 0 of 37" is 0 of 37 closed, with 14 more open.
Fix: BBR-HOST-THREE-FIX.

**m1. The fairness reading's window holds more than the contention.** It runs from the visit's start to its end, so it includes the
browser's start and the first picture before the fill; median window minus median fill on `clean-40`: B 2.6 s, R 3.3 s, AR 3.7 s,
C 3.1 s (windows 10.1-16.9 s). Each ratio is pulled toward 1, B's most (its window is shortest). A rough contention-only figure
(**derived**, medians, the flow assumed alone outside the fill): B ≈ 0.75, R ≈ 0.88, AR ≈ 0.82, C ≈ 0.86. The order and the result's
words stand; the page should name the window.

**m2. The prediction "C within 0.9-1.5 × B's calm visits" was read against all of B's visits.** Few of B's are calm there (by the
closed sessions, 3 of 20 on `loss1-40`, 6 of 18 on `burst1-40`); the 0.93 and 1.16 are against all, and 0.93 is a noisy cell. Say so.

**n1.** `tcp-flow.mjs` writes its 250 ms stamps to a temporary file that rounds.mjs deletes with the runner; only the printed goodput
reaches the rows, so the fairness reading can be re-derived from those values but not from the stamps. Keep them next time (one line
per check, or the file uploaded). Also: Result item 4 and the predictions call sessions "visits" ("B 29 of 38, C 0 of 37"); they are
sessions over 1 MB with a closing row, placed or not.

## Result

1. **Blind re-derivation**: rows equal the workflow logs, host files equal `lab-host/results`, firm checks hold (`deep-18` void),
   every time ratio, interval and verdict equal, the fairness goodput and ratios equal and consistent with the link by conservation.
2. **B1**: the verdict's "within the guard" / "about as fast" for option 10 under random loss is not what the rule found (2 cells
   worse, 6 no verdict). **B2**: the wire table omits 147 of 427 sessions over 1 MB (no closing row); AR vs B on `burst1-40` is
   then not read. m1 (the fairness window), m2 (calm visits), n1 (stamps not kept; "visits" are sessions).
3. **Fix loop**: BBR-HOST-THREE-FIX (wording and the wire table, nothing run) and BBR-HOST-THREE-FIX-REVIEW appended.
4. **Fixtures and limits**: as the run's: `dbts_b1-q8-g8` only; the lab host (~53 Mbit/s, 2 CPUs; each profile the bound); one
   GitHub-hosted runner per profile (AWS us-east-1, Azure eastus, AWS us-west-2, Azure eastus, Azure eastus2), 4 vCPU, headless
   Chromium, software decode; n 1-8 per arm and cell; no A/A; one competing flow; no phone. The review re-read the run's files only.
5. **Owner**: nothing to decide.

**For the owner, in plain words.** I re-read last night's transport test from its raw files with my own code and got the same
numbers. Two things in the write-up go further than the numbers do. First, it says the modified Cubic loaded the volume "about as
fast" as the release under random loss; by the rule we fixed beforehand it was slower in two of eight timings and the other six
were too noisy to call either way, which is not the same as a tie. Second, the waste table left out about a third of the transfers,
those still open when the server was restarted between test slots; counting them, the conclusion that BBR wastes far more than the
modified Cubic on lossy links still holds, but whether yesterday's BBR patch wastes more than the release on bursty loss can no
longer be told. A short fix row corrects the wording; nothing needs re-running.
