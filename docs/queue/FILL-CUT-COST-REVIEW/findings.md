# FILL-CUT-COST-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/fill-cut-cost` at `df3eadc59`, draft PR 612 into
`claude/release-v0`, against the brief (`docs/queue-measure-2026-12-22.md` §FILL-CUT-COST), the file's Rules and §Reviews.
2026-12-22.

## The five questions of §Reviews

1. **Page pushed before the first counted run: yes** (*measured*, GitHub's activity API for the branch). `90cc3f746`
   (decision, rule, protocol, predictions) pushed 00:39:17 UTC; the first try of the stopped run asked at 00:39:34. The
   voiding note and the collection fix (`aaf86b43e`) pushed 00:43:50; the counted run's first try asked 00:44:04. The fix
   touched only the page's collection window and `summary.py`'s void order, not the protocol, the arms or the rule.
2. **Rows are what the page says: yes.** `python3 lab/fill-cut/plan.py --rounds 15 --seed 20261222` reproduces every
   one of the 180 rows' round, cell, size, frame and cut. 15 rounds, each runs the 12 arms once, 15 distinct orders.
   Every kept try re-dialled exactly once. Voids: 7 whole before the cut, 3 relay timing, 0 no-frame; 170 kept.
3. **Numbers recompute: yes.** An independent script (not `summary.py`) rebuilds `receivedBeforeCut`, the re-dial,
   the whole and rest reads and `savedMs` from each row's raw events: 0 mismatches over 170 tries; every cell of the
   page's table is identical (the bold aside). The stopped run's 53 tries, read only after the fact, give the same
   picture (262 kB at 10M-40 and 50M-80 at 97 and 95 ms, the other over-100 arms over 100): the voiding moved no verdict.
4. **The claim stays inside the fixtures: yes.** Scope names the one container, the userspace relay with tail drop
   only, random-byte frames, one ask at a time, the counterfactual nature of `savedMs`, no phone time. The verdict uses
   four arms clearly over 100 ms and calls the two at 106 and 100.5 ms "at the line".
5. **Arms below their best: none that moves the verdict.** One variant only; the resume is a counterfactual whose
   assumption (losses fall at the same byte position of a fresh session) the page states.

## Minor (none blocks)

* **m1.** The page's cut trigger counts every read event after `measuring = true`, so the warm frame's last reads that
  reach the channel late (timestamped ~2 ms before `askedAt`) bring the cut forward: 5 of 180 tries (4, 63, 99, 153,
  175). `derive()` filters by `askedAt`, so `receivedBeforeCut` and `savedMs` are right; only the realised cut fraction
  differs from the seeded `u` there (try 175: seeded 0.216, realised 0.572). Fix if the tool is reused: count only reads
  at or after `askedAt` in `page.js`.
* **m2.** `savedMs` is quantised by loss-recovery bursts: 33 tries have a single re-dial read over 20 kB (up to 230 kB
  at 10 Mbit/s), so a try's saving can collapse to ~0 (try 39: 0.3 ms) or jump. This is the stated byte-position
  assumption at work, not an error; it widens the per-arm ranges and is why the two "at the line" arms could fall
  either side (the stopped run had them at 95–97 ms).
* **m3.** The row's ledger Result says "6 whole before the cut"; the rows and the page's table say 7 (2 + 2 + 3).
* **m4.** The local gate stops at its prerequisites in a container without `wasm-pack` (here too); CI's gate on
  `df3eadc59` is the gate of record (below).

## Code

Lab and docs only: `lab/fill-cut/` (new), the evidence page, one *Open* entry in `docs/transport/design.md`, one entry
in `docs/lines/transport.md`. No product file changed. `scripts/comment_budget.sh` ok. The tool is small and plain;
no test is claimed, so none to mutate.

## Gate

CI's `gate` on `df3eadc59`: completed, success (actions run 50940569731). `deploy` success. PR 612 mergeable.

## Verdict

No blocker. **ready to merge: claude/fill-cut-cost, df3eadc59** (not merged here: the row's output says so).
