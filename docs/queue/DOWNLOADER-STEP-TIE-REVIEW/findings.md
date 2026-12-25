# DOWNLOADER-STEP-TIE-REVIEW: findings (2026-12-25)

Blind (this session wrote none of the work), on `claude/one-downloader` `79e9cdbc3`, against the brief, the row's plan and
`docs/client/evidence/exact-frames-as-further-indexes.md` §The step alone.

## Checked

* **Pre-registered before the first counted visit**: GitHub's activity for the branch lists the push of `f70aa6d61` (the
  protocol) at 2026-12-25T05:07:51Z; the first counted row is `2026-12-25T05:13:16.551Z`, the last `05:15:23.215Z`; rows
  pushed at `45d7fd71d` (05:17:19Z). The protocol's changes to `rule.py` (cell S pooled into `stepMs`, a reading with no
  rows skipped) and `run.mjs` (cell S) are in that commit, not after it.
* **The rows are what the page says**: 48 rows, 12 rounds (0 to 11) × LTE, LOSS × REL, OD, all cell S, `dbts_b1-q8-g8`;
  none void, none in error; each row has five steps and its `stepMs` is their median; arms alternate by
  `lab/order.mjs`'s `order(["REL","OD"], k)` (REL first on even rounds, OD on odd), as the rows run.
* **The rule rerun from the rows** (`python3 -I lab/one-downloader-check/rule.py rows/step-1225.jsonl`): LTE −3
  [−13, +7] margin 17, LOSS −14 [−44, +7] margin 19 (18.5), both tie or better; the committed `step-1225-rule.txt` is the
  same. An independent recompute of the paired medians (not the bootstrap) agrees: LTE −3.1, LOSS −14.5; REL's medians
  127.8 and 185.5. The by-step medians agree with `step-1225-by-step.txt` and the page (LOSS step 2 +96.5, pairs −323 to
  +561; no other step past ±13).
* **"Not decided: rounds owed" on LOSS**: the protocol pre-registered "at 12 rounds the verdict stands whatever the
  interval's width" (`f70aa6d61`), so the verdict follows the protocol, and the page says why the script's line differs.
* **Nothing timed changed after the run**: `0b60460c0..79e9cdbc3` changes only `docs/` and `lab/`; the product the run
  measured is the tip's. `claude/release-v0` is still at `2b7610d05` (REL) and the tip merges into it without conflict
  (`git merge-tree`). The row's gate passed at `79e9cdbc3` (its log in `docs/queue/DOWNLOADER-STEP-TIE/gate.log`, steps
  skipped by name); CI ran no workflow on `79e9cdbc3`.
* **The claim stays inside its fixtures**: one container, headless Chromium, software decode, the relay's LTE and LOSS,
  `dbts_b1` at `nearby`, steps 1 to 5 from the first picture; times between interleaved arms only.
* **No arm below its best** (read, theory): in both arms the exact side starts in the same task as the slider shows
  (`viewer.js:116` at both commits). Were REL's pair to fail, REL would do less work, so the bias would run against OD.

## Blockers

None.

## Minors (no fix row: wording and records only)

* **m1**: the page says one uncounted smoke visit pair ran on LTE before the count; no row of it is committed
  (`smoke-1225.jsonl` is the final check's, 03:23 UTC, cells X and XJ).
* **m2**: `rule.py` still prints "LOSS: not decided: rounds owed" for a protocol whose verdict stands at 12 rounds; a
  reader rerunning it sees a line that contradicts the verdict unless they read the page. A stop-rule argument, or a
  line in the page's rerun command, would remove it.
* **m3**: the arms' build commits (`2b7610d05`, `0b60460c0`) are in the page and the Resume, not in the rows or the log.
