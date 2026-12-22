# SENT-BYTES-FIX-TEST-REVIEW: findings, 2026-12-22

Blind review (§Reviews) of SENT-BYTES-FIX-TEST's work: PR 658, `claude/sent-bytes-fix` from `1ccc0726a` (the tip
SENT-BYTES-FIX-REVIEW read) to `56e6a4ddd`. This session wrote none of it. Not merged (the brief).

## Checked (measured here unless marked)

* **Scope.** `git diff --stat 1ccc0726a 56e6a4ddd`: `delivered_window.rs` +18 (two tests inside `mod tests`, no code line),
  `docs/transport/design.md` (the bbr item, one clause), the page's §9 (two sentences), `docs/lines/transport.md` (PR 658's
  row). Nothing else changed; no default changed.
* **B1 closed.** `a_smaller_round_leaves_the_best`: a 100-packet round then a 50-packet round inside the ten; window 200
  packets (2 × the earlier BDP). Traced: the second round closes on its tenth acknowledgement (sent at the round's start).
* **m1 closed.** `one_packet_delivered_gives_the_floor`: a 1-packet round gives 2 packets, held up to `MIN_PACKETS` × MTU.
* **Mutants**, one at a time on the file, `cargo test -p series-server delivered_window` (machine: this cloud container):

| mutant | killed by |
| --- | --- |
| `reduce(f64::max)` → `reduce(f64::min)` | a_smaller_round_leaves_the_best |
| the last round (`rates.back()`) for the best | a_smaller_round_leaves_the_best |
| the 4-packet floor removed | one_packet_delivered_gives_the_floor |
| `CWND_GAIN` 2.0 → 2.5 | three tests |
| app-limited rounds counted | the_best_of_ten_rounds_not_app_limited |
| no `pop_front` (an eleventh round kept) | the_best_of_ten_rounds_not_app_limited |
| `window()` ignores the cap | all four that close a round |

  `metrics()`'s override still untested (m2: no action, as SENT-BYTES-FIX-REVIEW decided).
* **m3** (derived from the page's §9 table): `bbr`'s CPU ÷ `bbr-delivered`'s 1 795/870 = 2.06, 935/470 = 1.99 ("about 2 ×");
  ÷ `bbr-bound`'s 1 795/445 = 4.03, 935/270 = 3.46 ("3.5–4 ×"). Right. **m4**: "entirely" gone; "none of 20 visits per form"
  matches the review's recomputed overflow counts (`bbr-delivered` 0 on `c40` and `c150-q400`). **m5**: 0.59–0.61 against
  0.53–0.55 is 6 points of `bbr`'s bytes, 0.06/0.60 = 10 % of `bbr-delivered`'s. Right.
* **Simpler form.** Each new test is three lines on the existing helpers; none simpler found.
* **Tests.** `cargo test -p series-server` green (172 + 8 + 1 + 5); `comment_budget.sh` ok.
  `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no WASM package in this container; not built, per the
  procedure): `gate.log` here. No CI check ran on `56e6a4ddd` (none listed for the commit).

## Findings

None new. m6 stands: the merge that takes PR 658 needs a full gate on the merged tree.

## Verdict

B1, m1, m3–m5 closed; the mutants redone and killed; nothing else changed. **Ready to merge: `claude/sent-bytes-fix`,
`56e6a4ddd`** (into `claude/sent-bytes`, as PR 658 targets; gate green on the merged tree first, m6).
