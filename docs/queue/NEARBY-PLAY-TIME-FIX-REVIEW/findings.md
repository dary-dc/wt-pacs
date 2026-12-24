# NEARBY-PLAY-TIME-FIX-REVIEW: findings on PR 809 (`claude/nearby-play-time` `219ebffd0`)

Blind: this session wrote none of the row's work. Read against NEARBY-PLAY-TIME-FIX's brief and
`docs/queue/NEARBY-PLAY-TIME-REVIEW/findings.md`: the diff `9763f5f2f..219ebffd0` (5 commits, 11 files), the page
`docs/client/evidence/play-outruns-decode.md`, both rows files, `lab/viewer/play-lag/`. Not merged.

## Closed

* **B1 closed.** The page says P3 is refuted as written, names line 4 of `rows.jsonl` (release, G 8, 100 ms, 1 core),
  frames 36 and 38 with 37–39 of their group ahead, and the exception as made after the data at `3af24714e`.
  *Rechecked from the rows:* 32–39 all `decoder` 0, `decodeStart` ascending; 36 dispatched with the clock at 37, 38 at 39.
  Outcome C declined with the chain check the brief asked for.
* **B2 closed.** The four sentences (Result, verdict, plain words, `design.md`'s line) no longer give the G 8 queue or
  PR 799 as the G 1 cause. Addendum: protocol at `d15e0e358` (05:41), pilot `735fb8fdd` (05:44, marked not counted),
  counted rows `05ad3c82a` (06:01); `git diff d15e0e358 HEAD` on the page touches only the verdict, plain words and
  the addendum's results, not its protocol. 24 rows, 12 a tree, none void.
  *Recomputed:* `summary.py g1-rerun.jsonl` gives the addendum's table exactly (release: clock late 1+1, late steps 6
  in row 11 at 81–244 ms; branch: clock late 20+5+4, worst 234, 2 skips in row 12); late runs 3 and 3; one-sided
  Fisher p = 0.68; no late step owed; row 12's two skips follow ticks 224 and 234 ms past due. Outcome D stands.
* **M1 closed.** *Re-derived by this review:* 1 316 wants outside one core at 100 ms, all 1 316 with their decode part
  ascending and at or ahead of the clock's frame; the owner's state at 6–14 ticks of 40 in the 16 one-core 100 ms runs.
* **M2 closed.** The plain words give the owner's cause as consistent, not shown, and name `refill_per_s` on the
  owner's machine as the measurement.
* m1 (4 skipped ticks in 2 runs) and m2 (*late* against the fired tick, so a late clock shows only as skips) corrected.
* Nothing else changed: the lab changes (`tap.js` records `tick`/`due`, `run.mjs` the steps' tap and keys,
  `summary.py` two counts, `order.py`/`campaign.sh` one cell) serve the addendum; nothing in `client/` or `server/`.
  `summary_test.py` passes (3); 7 of 8 mutants of the new counts fail it. Comment budget ok.

## Blockers

None.

## Minors (no fix row; for the end-of-file minors row)

* m1. `landed.setdefault` → last landing survives the tests (no test frame lands twice). Equivalent on all 24 rows
  (no frame landed twice in a step phase), so no number moves.
* m2. Page line 111: "37 and 39 … both painted at their ticks". They were painted about 300 ms after their ticks, as
  was every tick in that decode-bound cell. Also, 36 and 38 were themselves painted by their own ticks, because the
  show waited for them (tick 36 fired at +3671 ms and ended at +3900, 1 ms after 36 landed). So no painted frame went
  past them, which is the plainer reason C does not apply. Wording only.
* m3. `design.md`'s "at g 1 both were alike, by a late clock with every frame ready" describes the branch's rerun
  lateness (29 ticks past due in 3 runs) but not the release's. The release's one late run (row 11) is 6 key steps in a row that
  each waited longer (81→244 ms), with their frames landed 1.7–1.9 s before their keys and fewer decodes landing in those steps (5
  against 6–7 in every other run). Its clock was 2 ticks at most 60 ms past due. The page's "clock and thread" and
  "processor" cover it; the design line's "late clock" alone does not. The per-run measure is what was pre-registered.
  Per tick the trees differ (29 against 2), and this does not move the verdict.
* m4. The gate (`--quick`) stops at its prerequisites here (no `transport_wasm_bg.wasm`), as for the first review;
  `gate.log` beside this file. The line doc is 12 274 bytes. The branch is on `claude/nearby-strip-design`'s tip.
* m5. M1's want order and owner's-state counts come from no committed script (the page says *derived*, by
  session); this review's re-derivation agrees.

Verdict: B1, B2, M1, M2 closed against the findings, the addendum pushed before its runs, nothing else changed. Not
merged (the row's brief). PR 809 waits on PR 799 (its base, `claude/nearby-strip-design`).
