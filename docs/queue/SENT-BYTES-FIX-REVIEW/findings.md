# SENT-BYTES-FIX-REVIEW: findings, 2026-12-22

Blind review (§Reviews) of PR 658, `claude/sent-bytes-fix` at `1ccc0726a` (into `claude/sent-bytes`), against
SENT-BYTES-FIX's brief and its Result. This session wrote none of the work. Not merged.

## What was checked, and how (measured here unless marked)

* **Scope.** `git diff 825b93463 1ccc0726a` (after the merge of `claude/jump-wait`): `server/src/transport/delivered_window.rs`
  (new), one enum arm each in `tuning.rs`, `mod.rs`, `main.rs`'s help; one arm in `lab/htj2k-transports/run.mjs` and its
  README line; the workflow `.github/workflows/sent-bytes-fix.yml` (push to its own branch, `contents: read`, actions
  pinned by commit); `lab/sent-bytes/fix-*`; the page, `docs/transport/design.md`'s bbr item, `docs/lines/transport.md`.
  Nothing outside the brief. No default changed: `TransportTuning::default()` still `bbr`.
* **Page before the counted run.** Page `86b7c4009` (17:33:35), amendment `ea82b86d3` (17:54:17, the pilot's timeouts
  only: its diff adds one paragraph and changes nothing else), counted run 51128907800 created 17:54:29 at `7a3822edc`;
  every one of the 1 000 rows names `page: ea82b86d3`, `pilot: false`. The pilot run (51123895812) started 17:31:31,
  two minutes before the page's commit; it is not counted and the page says so.
* **Arms are what they say.** Each row's server banner: WT, WT′ and WS `congestion=bbr`, WT-bound `bbr-bound`,
  WT-delivered `bbr-delivered`. Ten distinct seeded orders over the twenty rounds.
* **Recomputed from the rows.** `summary.py` on each form's two runs, concatenated: identical to `summary.md` (empty
  diff); every `aa/*.json` byte-identical; `analyse.py` on all ten files: identical to `medians.md`. §9's F and G medians
  for WT and WT-delivered on all five forms, the overflow counts (visits with offered ÷ crossed over 1.10: `c150-q400` WT
  12, WT′ 8, WT-bound 5, WT-delivered 0, WS 0; `c40` 5, 3, 0, 0, 0; maxima 2.60, 1.17, 1.00 and 1.95, 1.05, 1.01) and P5's
  1.19 × P recomputed: all as written. 1 000 rows, none with a failure, every frame `exact`, busiest core over a visit at
  most 0.47 (no claim past saturation).
* **Sources.** quinn-proto 0.11.19 as built here: `let bandwidth = send_rate.min(ack_rate);` (`bw_estimation.rs:64`),
  `self.max_filter.update_max(round, bandwidth);` (`:66`); the pacer and the send check read `congestion.window()`
  (`paths.rs`, `connection/mod.rs:618`), so a smaller `window()` brakes both; `on_ack` gets the connection's
  `self.app_limited`. `transport-conclusions.md`'s quote on the pacer prototype is verbatim. The page's reason that a pacer
  at BBR's rate brakes nothing is **derived** from sent-bytes §9's measured 59.5 Mbit/s and labelled so.
* **Code read.** The round closes on the first acknowledgement of a packet sent after it began; rate = bytes acknowledged
  ÷ the round's span; app-limited rounds dropped; the maximum of ten; window = min(BBR's, 2 × rate × min RTT, floor 4
  packets). Correct as far as read. No simpler form found that keeps the measured behaviour: quinn's `BbrConfig` has no
  knob for its filter, and the wrapper is `loss_bound.rs`'s pattern.
* **Tests.** The three pass; server tests 184 pass, 202 with `lab-get,telemetry,lab-levers`; `comment_budget.sh` ok.
  `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no WASM package; not built, per the procedure);
  no CI check ran on `1ccc0726a`.
* **Mutants**, one at a time on the file, `cargo test -p series-server delivered_window`:

| mutant | result |
| --- | --- |
| `CWND_GAIN` 2.0 → 2.5 | killed (2 fail) |
| app-limited rounds counted | killed |
| the eleventh round kept (no `pop_front`) | killed |
| `window()` ignores the cap | killed (2 fail) |
| the best of the rounds → the least (`f64::max` → `f64::min`) | **survives** |
| the best of the rounds → the last round | **survives** |
| the 4-packet floor removed | survives |
| `metrics()` reports BBR's own window | survives |

## Findings

**B1 (blocker, small): the test named for "the best of ten rounds" does not test the best.** `the_best_of_ten_rounds_not_app_limited`
says "The best of the last ten rounds sets it", but its counted rounds only ever stay level or fall after the best has aged
out, so a window from the least or from the last round passes all three tests. The maximum is what keeps one short or lossy
round from halving the window (and the fill at `r1-150`); a change to the default rests on it. Fix: a round delivering less
than an earlier one inside the ten leaves the window at the earlier one's 2 × BDP; mutated against both survivors above.
Fix row SENT-BYTES-FIX-TEST and its review, appended.

**m1.** The 4-packet floor is untested (mutant survives). Either a test (a round delivering 1 packet gives 4 × MTU) or
say why not; in SENT-BYTES-FIX-TEST.
**m2.** `metrics()`'s override is untested; harmless today (telemetry reads `stats().path.cwnd`, which is `window()`).
No action.
**m3.** `design.md`'s bbr item: "about 2 × the server's CPU at 150 ms" names no comparison; it is against
`bbr-delivered` (1 795 / 870, 935 / 470); against `bbr-bound` it is 3.5–4.0. Name it.
**m4.** The page's plain words "removed … entirely" rest on 20 visits per form; say "in none of 20 visits per form".
**m5.** "`bbr-bound`'s case is then a further 6 % of bytes": 6 points of today's bytes, about 10 % of `bbr-delivered`'s; say which.
**m6.** No gate run on the branch by the row, by CI or here (WASM prerequisite). The merge that takes it needs one.

m3–m5 are wording in `design.md` and the page; they go in SENT-BYTES-FIX-TEST's commit set, nothing else changes.

## Verdict

The measurement stands as written: the page was pushed before the counted run, the rows are what the page says, every
number checked recomputes, and the claim stays inside the runners' fixtures (`ubuntu-24.04`, headless Chrome, one HTJ2K
series, 20 Mbit/s, 40/150 ms, tail drop 100/400 ms or a kernel `tbf`, 1 % random loss on one form; not a phone). The code
is right as read; one of its three tests does not hold the property its name claims. Not ready to merge until B1 closes.
