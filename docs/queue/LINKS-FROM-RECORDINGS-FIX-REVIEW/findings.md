# LINKS-FROM-RECORDINGS-FIX-REVIEW: findings

Blind review (§Reviews, `docs/queue-measure-2026-12-22.md`), 2026-12-26, of `claude/links-from-recordings` at `0c12a0c78`
(PR 962, draft, into `claude/release-v0`), the fix `09bd9a1b3..0c12a0c78` against its brief and
`docs/queue/LINKS-FROM-RECORDINGS-REVIEW/findings.md`. This session wrote neither the page, its review nor the fix.
Fixtures: this cloud container (4 cores, Python 3.13), the recordings fetched by the branch's `fetch.sh` (every SHA-256
matched), the 16 `Download/Driving/*.csv` of the pinned 5G archive (the `__MACOSX` copies left out). Nothing timed here
is quoted as a phone's or the lab host's; the relay runs are behaviour (pass or fail, packet counts), not times.

## Checked and right

* **B1 closed.** `falls_by_change.py` over the 16 logs (M, this review): no change 3 811 of 26 943 (14.1 %), 5G → LTE 45 of
  125 (36.0 %), LTE → 5G 43 of 122 (35.2 %), the cell alone 87 of 380 (22.9 %); rises 14.9 %, 17.6 %, 28.7 %, 20.8 %: the
  page's table exactly. An independent count (`falls_independent.py` here: float 2 s means instead of integer ones, same
  `seconds()`) gives 14.1 %, 46/126, 43/124, 87/380 — the same to the rounding of integer division. The headline
  ("about 2.5 times as likely": 36.0 / 14.1 = 2.6, 35.2 / 14.1 = 2.5, D), the verdict's row, the ± about 4 points (D:
  √(0.36 × 0.64 / 125) = 0.043) and the plain prose follow from them; the old reading is corrected in place and dated.
* **B2 closed.** `pass` is the page's rule (every bin within one packet, not `VOID`, sender at 95 %), one condition, no
  flag. Mutants redone on W3 (`lte-driving-2012.trace` 15 s + 30 s; M, `rows-mutants-redone.jsonl`): as committed passes
  (worst bin 0, 298 of 298); every arrival binned 50 ms late fails (18 982 of 18 964, worst bin 208, 32 of 298); the relay
  given `ms[::2]` fails (9 482, worst bin 224, 23 of 298); the late mutant under the registered total rule **passes** —
  so the test tells the two rules apart. The fix's own mutant rows agree. Rescored from the 24 counted rows' fields (D):
  only C100 changes, 2 of 3 registered → 1 of 3 per bin; every other window as registered. The ceiling "50–100" stands.
* **m1, m2 handled.** The runs' time is 04:00:47–04:16:11, dated; `lte-driving-2012` in `fetch.sh`, `check_rounds.py`,
  the README and the page, the old name kept once in the page beside its correction. m3 untouched, as the review said.
* **Nothing else changed.** The diff is the page, the line doc's one line, the README's line and rename, the rename in
  `fetch.sh` and `check_rounds.py`, `pass`'s one line, the new script and the mutants' rows. The counted rows are
  unchanged. `design.md`, `link-conditions.md` and `rig-limits.md` carry no claim the fix moves.
* **Gate.** Merged `--no-ff` onto `claude/release-v0` `2c2fc1849` (no conflict): `check_links.py` 3 unresolved (the
  base's three), comment budget ok, every line doc ≤ 12 288 bytes. The local gate stops at its WASM prerequisite
  (`gate.log`, not built in this container). CI on `0c12a0c78`: gate (product), gate (lab), parts, deploy, gate-passed
  all success.

## Minors (no fix row)

* n1. `docs/lines/transport.md` is at exactly 12 288 bytes: the next line added to it overflows the gate's step.
* n2. `falls_by_change.py` repeats `rate_log_steps.py --events`' loop rather than sharing it; small, and both state the
  same rule.

Ready to merge: claude/links-from-recordings, 0c12a0c78.
