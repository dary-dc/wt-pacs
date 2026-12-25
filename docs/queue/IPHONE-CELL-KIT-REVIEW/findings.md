# IPHONE-CELL-KIT-REVIEW: findings (2026-12-25, blind)

Reviewed: PR 896, `claude/iphone-cell-kit` at `388078c0f` into `claude/app-shell-phone-cell`; the brief, the owner's
12-25 16:35 word above it, the row's plan (`docs/queue/IPHONE-CELL-KIT.md`), `docs/app/decision.md` §4 at `44fec3bc3`,
`iphone-by-the-minute.md` §5. Not merged (the row's line).

## Checked and holding

* **Protocol first.** `docs/app/evidence/iphone-cell.md` at `f223a8aff` is older than every run (the first,
  51799708440 at `949604436`, the next commit). The two amendments are dated, sit beside the text they change, and move no bound (rows 2 and 4's
  readings, the kit's process choice and away time).
* **Rows recomputed.** `cell.py` at the tip, run on every committed run folder, gives what §Dry run's table says:
  51814722911 whole none (Safari opened twice), alter 4, stall 2, kill 1; 51823209339 whole 7 (0.96 ×), stall 7 (the
  miss the page names); 51833092367 whole 7 (1.02 ×), alter 4, stall 2 in both arms, kill 1.
* **Tests rerun.** `cell_test.py`: 19 pass. Scratch merge onto `claude/app-shell-phone-cell` is clean; every line doc
  under 12 288 bytes; comment budget ok on the six changed scripts.
* **Free.** No paid step is named as needed: Xcode, a Personal Team, Homebrew and rustup are free; `sign.sh` finds the
  profile at run time; no identity, address or secret is committed. Nothing outside the brief: `Shell.swift` (+ the
  `cell` visit, its termination row and reload) and `serve.sh` (`ORIGINS`) only.
* **Workflow** as §Rules of this file's *CI machines*: own branch only, `contents: read`, no secret, actions pinned.

## Blockers

**B1. Every phone step needs a phone and a Mac at hand: a defect by the owner's 12-25 16:35 word.** §By hand 1–9 is
for a borrowed iPhone and a Mac and nothing else (the page's §The way: "for nothing else"). Judged by what it gives on
GitHub's simulators, the kit decides rows 1–4 as behaviour (shown by the made faults) and rows 5–8 not at all, since a
simulator's decode time and memory are the runner's (*theory*, the page's own §Fixtures). Yet `cell.py` prints
`verdict: row 7, as the emulator: K stands on iOS for this phone on every refutation decision.md §4 names` on a
simulator's rows (51823209339 and 51833092367 whole; shown), under a one-line banner. No free cloud phone path exists:
the survey names three trials (AWS Device Farm's one-time 1,000 device minutes, an iPhone on iOS 26 or 27 not found on
its pages; BrowserStack 30 + 100 min; Sauce Labs 60 min), none reads the web process's memory (N4), and the kit has no
device build a service re-signs, no driver a service runs, and returns its rows only to a Mac on the same Wi-Fi.

**B2. The table leads elsewhere than `decision.md` §4.** §4: "Refuted if an iPhone kills or freezes the page kept at a
study's peak, decodes too slowly on one thread for a reading pace, or the phone's memory ratio is far above the
emulator's; then iOS goes to no page, or waits for WebKit." Three made-up results, run through `cell.py` with
`cell_test.Sitting`:

| made-up result | `cell.py` verdict | the table leads to | §4 leads to | where §4 says? |
| --- | --- | --- | --- | --- |
| A, a kill: the app's steps visit said hello and never sent its row | row 1 | U next, N after it | N, or wait for WebKit | **no**: U is not §4's |
| B, the app's web peak 1.7 × Safari's, all else clean | row 6 | "refutes 'as the emulator'; U measured next" | refuted: N, or wait for WebKit | **no**: §4 counts it a refutation of K |
| C, median decode 650 ms a frame, ratio 1.0 | row 5 | an isolated page (WebKit) or U's decoder | N, or wait for WebKit | **partly**: WebKit yes, U in N's place |

The reader reaches the right row each time; it is the table's last column that departs from §4, unsourced. Either the
column says §4's way, or it marks U as the kit's proposal against §4 (*theory*) for the owner to decide.

**B3. The reader's kill and void rules are untested, and one drops a kill.** Mutants redone on `cell.py` (19, each
against `cell_test.py`): 6 killed, 13 survive. Those that matter: kill (c), a visit with a hello and no row
(`row is None` removed): the only way a Safari kill with no reopen is seen; the three void rules (a key not taken, an
away under 30 s, void visits counted); the return's frame owed (removed); a paint over 20 s (bound ×10); the page's web
process as the largest-peak new one (amendment 1, replaced by the newest); the ratio on `dbts_a1` only. And, shown:
**a kill before the page's hello is voided** (the app's fill: the shell's `terminated` row, no hello: `the page never
said hello`, verdict none), because `judged` checks the hello before the kill: against "a kill counts, never void".

## Minors (gathered at the end, no fix row for them alone)

* m1. §Dry run's table gives 51833092367's alter as **row 4**; CI's faults step at that run printed `fault alter: row 4
  NOT reached` and the job failed (51823209339's too, the stall). The page says "fixed after" in a parenthesis; it
  should say the job failed and the reader changed at `02cbe109b`, then the rows were re-read.
* m2. Boundary mutants survive: the 2 s and 10 s silences and the 1.05 × and 1.50 × ratios taken as `>` for `>=` (or
  back); no test sits on a bound.
* m3. CI never read the tip: run 51841968675 at `02cbe109b` (the reader's fix and `ps -ww`) was cancelled at 20:29 by
  IPHONE-CELL-KIT-FIX's first push (`500455b8e`, run 51843741653). Reading the faults step at the fix's tip falls to
  IPHONE-CELL-KIT-FIX-REVIEW.
