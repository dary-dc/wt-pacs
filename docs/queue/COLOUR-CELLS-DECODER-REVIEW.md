state: done
started: 2026-12-07 17:47 UTC
heartbeat: 2026-12-07 17:50 UTC
by: tX9eeita
outputs: findings here; one blocker fixed on claude/us-element dfa9e21a3 + b8a1693ea (lab/element/range_cost_summary.py; docs/lines/codecs.md); reviewed at ac7df7092
## Resume
Done 2026-12-07 17:50 UTC. Nothing to resume. PHONE-CARD-COMPLETE folds m3 (the card's C1-C3 logcat lines) with the row's item 6.
## Result

Blind review of COLOUR-CELLS-DECODER (`claude/us-element` a8e355c70, f15429bb8, ac7df7092 against 5765a0fa0), by the brief: the
attribution re-run on a recorded log, the planted line, the cells' outputs unchanged otherwise.

1. **Attribution re-run** (*measured*, this container, Python 3, no browser needed): `record_log.py` re-run on the three cells'
   committed `chromium.jsonl` reproduces the committed `logcat.txt` byte for byte; `load_decoders.py` on it matches `expected.json`
   on 5 of 5, 56 of 56 and 28 of 28 loads; the 4 + 55 + 27 planted `c2.android` lines count for no load.
2. **Mutants** (mine, each reverted): end exclusive (`<` for `<=`), killed by the test; any name counted hardware, killed by the
   test; software names cut to `OMX.google.` only, killed by the test; span widened 500 ms each side, killed by the test and the
   dry check (89 of 89 wrong); each load given the previous load's start, killed by both (86 wrong). Unit test 5 of 5 green;
   `hwclip_test`, `phone_step_test`, `phone_play_test` green; comment budget green. Gate `--quick --no-browser` stops at its
   prerequisites here (the WASM client not built), as the row reported.
3. **B1, blocker, fixed** (`dfa9e21a3`, `b8a1693ea`): `range_cost_summary.py ROWS` globs every `ROWS/*.jsonl`, so once
   `load_decoders.py ROWS` has written `ROWS/android-decoders.jsonl` (the order §6.1 and the row's item 6 give) it reads that file
   as a second browser and fails (`KeyError: 'off'`), after printing an empty table. Reproduced on the dry run's range-cost rows.
   Fix: the summary skips `*-decoders.jsonl`. After it, the summary with the decoders file present is byte-identical to the rows
   alone; the fix reverted, it fails again.
4. **Outputs unchanged otherwise** (*measured* on the dry rows): `range_cost_summary.py` prints the same with and without the new
   `wallStart`/`wallEnd` keys; the cost row's explicit `accel` is overwritten by the page's own (`range_cost.html` returns it), so
   it changes only an error row, which now names its hint; `colour_score.py` reads `<browser>.jsonl` by name and ignores the keys;
   no reader of `range.mjs`'s rows exists.
5. **m1, not a blocker** (*theory*, by reading): nothing checks that a span encloses the decode. The made log is built from the rows'
   own spans, so a `wallStart` taken after the evaluate would pass the test and the dry run. By reading, all three tools take it
   after `ready` and before the evaluate that sets the source or configures the decoder, and `wallEnd` after it resolves: correct.
6. **m2, not a blocker** (*theory*): `hwclip.DECODER` counts any line naming an AV1 component, release lines too. A previous load's
   codec released late, inside the next span, would add its name; a hardware load after a software one would then read *software*.
   The next span starts after `page.close`, a new page and its `ready`, so unlikely; the decoders column shows both names if so.
   Protocol A's rule, unchanged here.
7. **m3, to fold before the sitting**: the run card (`docs/phone-rows/run-card-2026-12.md` lines 177-183) still clears and dumps the
   log by hand; run after the new cells, its `logcat -d > .../logcat.txt` overwrites the streamed log, and C2-C3 never call
   `load_decoders.py`. The row's item 6 gives the replacement; PHONE-CARD-COMPLETE owns it.
8. **n1**: `deviceLog`'s `adb logcat` is stopped only on a clean end; a cell that throws leaves it running. The author's N1
   (`range_cost.mjs`'s warm-up has no catch) confirmed by reading.

**Fixtures and limits**: the dry run's three cells, `uscine_crc1`, headless Chromium 158 spans, one round; the log is made, not a
phone's. Nothing here says which decoder a phone takes.

**For the owner, in plain words.** The colour cells now say, for each page they open on the phone, which decoder did the work, by
reading the phone's log between the page's start and end times. I re-ran that reading on the same timings with a made log that hides
a wrong decoder name between every two pages: it got every page right and counted none of the hidden names, and five deliberate
breakages of the reader were each caught. One real problem: after the new reader ran, the summary script for the cost cell mistook
the reader's output file for a second browser and crashed, so that cell's table would not have printed on the phone. It now skips
that file; nothing else in its output changed. Before the phone sitting, the run card's old hand-kept log lines must be replaced by
the new commands, or they overwrite the log the cells now keep.
