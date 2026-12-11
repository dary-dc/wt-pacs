state: done
started: 2026-12-11 16:36 UTC
heartbeat: 2026-12-11 16:40 UTC
by: MvUVpsZe
outputs: this file (findings below); nothing changed on any other branch, nothing built, run or timed
## Resume
2026-12-11 16:40 UTC: done. Nothing left. No blocker, so no fix row; M1 and m1 are routed to DK-ONE-KIND (§Note for the coordinator).
2026-12-11 16:40 UTC: counts re-made on 7c5d22c4a (candidates 1-5, 6b, 6c), the partial-group edge reproduced with the release's functions, sources checked. Writing findings next.
2026-12-11 16:36 UTC: claimed. Blind review of DK-SIMPLIFY (claude/dk-simplify 94f37090c, docs/design/dk-simplify.md) against claude/release-v0. Next: re-make each count, argue each "no capability lost" against the code, look for a missed candidate.
## Result

Reviewed: `claude/dk-simplify` `94f37090c`, `docs/design/dk-simplify.md`, against its fixture tree `claude/release-v0` `7c5d22c4a`
(also the release's tip at review time). A session that wrote none of DK-SIMPLIFY. Labels: (D) derived from the code or `git`,
(T) theory; nothing measured. Every line number the page cites was re-read and points where it says.

**Verdict: no blocker.** Candidates 1 to 4 hold as counted and argued; the partial-last-group edge is real (reproduced);
one major (M1: §4's two request-kind options contradict each other), three minors and a nit, below.

**Counts re-made (D).** 1: `controller.js:48`, 1 line out ✓. 2: `decodedCount` + `:130`'s `budget < n`, 1/1 ✓.
3: `downloader.js:346`'s clause ✓ (at `keepMs` 0 `serveKeep`'s slice is empty for goodput 0, > 0, and `keepMs` undefined:
`slice(0, NaN)` is `[]`). 4: 4 lines and 3 clauses at the cited places ✓ (~7). 5: product ~4 ✓; the migration is larger than said (m3).
6b: `addToFill` 7, `nextRun`+`runEnd`+`fillHandlers`+`issueFill` 48, `waitedOn`+`forgetEnded` 15, `serveWant`'s run and `ended`
lines ~11, `connect`'s opening ~3, declarations ~3: ~87, so "~95" ✓ within its ±15 %; the "+~15" is short (M1).
`downloader.test.mjs`: 137 `check(` ✓, 33 of them name a fill or run (page 35) ✓. 6c: see n1.

**The edge (candidate 2), reproduced on the release's own `wantOrder`/`decodedCount` (D):** n 50 g 8 b 50 → 48, 49 unwanted;
n 25 g 8 b 27 → 24; n 63 g 8 b 63 → 56-62; n 17 g 8 b 17 → 16; none at b 56, g 1, n 64 b 64, or **n 9 g 8 b 9** (m2).

**"No capability lost", argued against the code.** 1 ✓: the branch dates from VIEW-DK's exactness to `?window=v0` (`81d82f74c`),
which the owner's 12-11 amendment dropped; with it gone the dial carries the decode part as a run (`serveWant`'s `whole`),
`store.link` sees owed ≠ sent and sends the full want, the keep part follows once the run ends, as under window today.
2 ✓: past `d ≥ n` the store's budget (`max(budget, 2g)`) holds every frame. 3 ✓. 4 ✓ with its owner-visible status line.
5 ✓. 6a/6b: not as written (M1).

### Findings

* **M1 (major): §4's 6a and 6b cannot both stand.** 6a is "ruled out by theory" because keep asks in flight put up to 4 kept
  frames ahead of a jump's (`planner.rs:96` FIFO; and `link.rs:210`, "earlier asks above later ones", so ranking does not
  help either: confirmed). But 6b, "plausible", deletes `issueFill`/`fillHandlers`, which `serveKeep` (`downloader.js:362`) and
  the keep cap's goodput (`:565`, "timed on runs only", the page's own words) need: 6b makes the keep part asks, that is 6a,
  and says neither how a jump then overtakes kept frames nor where goodput comes from; its "+~15" leaves both out. Conversely,
  6a's 1.86 MB / 0.28 s is an upper bound labelled (D): a run's frames already in flight on the path also precede a jump's
  frame (ranked streams reorder only bytes not yet sent), so the cost is the excess of the ask depth over what a run has in
  flight; at 6b's link-following depth that excess is about one frame (T). Corrected, 6a is not ruled out by theory: it folds
  into 6b's question and G1's measurement, whose rule already has J1, J3 and a read-ahead visit. Not a blocker: nothing is
  built and 6b is gated on that measurement.
* **m1: a stale dependency.** §2 (6b's order: "after RANKED-ADOPT and DECODE-FAIL-RANKED-FIX") and §4's rule ("after
  RANKED-ADOPT") wait on what the fixture tree already holds: `6bb646a06` (RANKED-ADOPT) and `a82f03101` ("the downloader keeps a
  frame its successor waits on (DECODE-FAIL-RANKED-FIX)") are ancestors of `7c5d22c4a` (D, `git merge-base --is-ancestor`).
* **m2: the edge's range is stated too wide.** §3's `budget ∈ [n, g·⌈n/g⌉)` includes series the two-group floor already covers
  (n 9, g 8, b 9: nothing missing). Exact: `b ≥ n` and `max(2, ⌊b/g⌋) < ⌈n/g⌉` (D). And the edge is not the keep presets' only:
  under window the want stops at 48 of 50 at frame 0 while memory holds 50, so candidate 2 also changes window's want there;
  "the trace unchanged on every fixture" still holds (no fixture reaches it) and should name that.
* **m3: candidate 5's migration is undercounted.** Outside `docs/` and the rows: ~24 lines in 14 scripts and checks (page: ~15 in 9),
  plus `lab/proposals/p2_summary.py`, `r2_summary.py`, and 39 files under `docs/` naming `fill=0` or `window=v0` (D, `git grep`).
* **m4: a branch only one preset reaches, missed from §3.** `decodedCount`'s `d === 1` (`controller.js:39`) is on demand's alone;
  it is the preset's definition under groups (without it, `d` 1 and `g` 8 decode two groups), so it stays, but the inventory
  of on-demand branches is not complete without it. No other missed candidate found (searched `preset.`, `decode === 1`,
  `keepMs`, `startOnNeed` across `client/` and `lab/`).
* **n1: 6c's "20 directories"** depends on the pattern: `stream_frames` alone 16 outside `docs/` (26 with it); with `fillFrames`
  and `StreamFrames` 25 (35) (D). Say which.

### Note for the coordinator

DK-ONE-KIND (the owner's inverse of 6b, a section of the same page) is the natural place to correct M1 and m1 in place
(dated, old text kept), since its question is exactly what the downloader keeps and loses with one kind; m2 to m4 and n1 are
one-line corrections there too. No fix row appended.

Fixtures and limits: one tree (`7c5d22c4a`); counts by `grep`/`sed` of non-blank lines, ±10 %; the edge derived by calling the
release's functions in Node, not by running the page; no relay, browser or timing; the 6a/6b reasoning is theory.

**For the owner.** The page is right about the small cleanups: four of its five client changes hold as counted, cost about a
dozen lines, and one fixes a real (rare) case where a series that fits in memory leaves its last few frames unasked; I
reproduced it. Where it goes wrong is the bigger idea underneath. It says sending every frame as a single request is
promising, but sending only the read-ahead part that way is ruled out, because a jump would wait behind those requests. The
first is just the second applied everywhere, so both carry the same risk, and the page has overstated that risk. A
continuous "run" also has frames on their way when you jump, so the real extra wait is only how far the requests get
ahead of what a run would have in flight. That can be kept to about one frame. So both ideas come down to the one
measurement the page already asks for. The page also waits on two changes that the release already contains. Your
DK-ONE-KIND row goes the other way (one run-shaped request for everything) and is the right place to correct this.
