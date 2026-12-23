# SWITCH-WAIT-FIRST-ASK-REVIEW: findings

Blind review, 2026-12-23, of PR 714, `claude/switch-wait-first-ask` at `cfcae20f6` (five commits on `claude/release-v0`).
The reviewer wrote none of the work. Nothing ran but the reader and its test on committed rows and run 50949525501's artifacts.

## Rerun (measured on this container; derived numbers)

* `emulated_rows_test.py`: 6 ok. Mutants redone, each fails it: the last-ask rule (3 FAIL), the wait from the ask
  unfloored (1), `land_ms` from the ask (2), the wait from the switch always (1).
* Recomputed with the branch's reader, byte for byte equal to the committed files: `runs.tsv` and `summary.tsv` of
  `runner-interventions-1`, `runner-interventions-2`, `runner-cells-appears-2` (from its committed tarballs and
  captures) and `runner-cells` (from run 50949525501's 14 artifacts, captures included; downloaded 2026-12-23, they
  expire 2027-03-22). `release-v0`'s reader on the same artifacts reproduces `release-v0`'s `runner-cells/runs.tsv`
  exactly.
* Old against new reader: 27 runs change, all D1 at the pace (11 and 9 at `S_emul` 500 ms, 2 at `lost-0-loss1`, 5 on
  the first run's Wi-Fi appears), only `a_ms`, `wait_ms` and the band; the counts inside are equal in every directory
  (747/882, 201/320, 18/18, 18/18).
* The page's numbers: D1's medians 263 and 217 ms (was 108, 108), E-os's 190.5 and 315, the band 248–368 (was
  94–214), and every landing count and range of *The waits from the first ask* recomputed equal (with the caveat m1).
* Scratch merge onto `claude/release-v0` (`9a3ad2a8e`), clean: comment budget ok, line docs within 12 288 bytes
  (native.md 9 166), `check_links.py` 3 unresolved as on `release-v0`. `gate.sh --quick --no-browser` stops at its
  prerequisites (no WASM client build in this container; nothing installed by rule), log beside this file. No CI ran
  on `cfcae20f6`.
* Nothing outside the brief changed; the reader's change is the smallest form (the same `reversed` idiom as `first`).

## Blockers

None.

## Minors (wording; for the row that gathers minors)

* **m1.** *The waits from the first ask*: "the asks made in the first 600 ms after the switch" — the counts include asks
  made just before it (`a_ms` −54 to −6: C0, D1, E-err one each at 0 %, E-os two at 1 %). Without them: C0 12, D1 11,
  E-err 10 at 0 %; E-os 14 at 1 %; ranges unchanged. Say "asked up to 600 ms after the switch".
* **m2.** The page pairs the arms on asks up to 600 ms, then tells sitting 3 to pair "the frames asked before the
  action" (D1's and E-os's actions at about 502 ms). On that cut D1 11 and E-os 8 still both land at 691–693 ms (0 %):
  the tie holds; one cut in both places.
* **m3.** "as *NM* §5.3's statistic says": §5.3 reads "ask to last byte of the first frame asked before and landed
  after the move". The floor at the switch is the brief's rule, not §5.3's; the page should say where they differ (a
  pre-switch ask) and that the landing time is what pairs the arms.
* **m4.** `scripts/gate.sh`: the new step runs `python3` where its neighbours run `"$PYTHON"`.

ready to merge: claude/switch-wait-first-ask, cfcae20f6
