state: done
started: 2026-12-07 17:11 UTC
heartbeat: 2026-12-07 17:16 UTC
by: pUGGGCPA
outputs: findings here; the re-run's log, rows, summaries and mutant results in docs/queue/ELEMENT-PLAY-PROBE-REVIEW/; claude/us-element 7ec5f4197 (docs/lines/codecs.md, one line); nothing else changed, nothing merged
## Resume
Done 2026-12-07 17:16 UTC. Nothing to resume. Reviewed at claude/us-element e399057fc (the tools; 224103a3f after it changes §5.1 and §6's text only, none of the probe's files).
## Result
**No blocker.** Blind: read `play.html`, `phone_play.py`, `phone.sh`, `play_forms.mjs` and the `hwclip` changes against `docs/design/us-element.md` §6
(as registered 2026-12-06 and as amended 2026-12-07); re-ran `phone.sh dry` and every reader mutant from a fresh worktree.

1. **Dry run re-run, green** (*measured*; `dry.log` here; 132 s): P's drop mutant read 6 dropped of 68 (the probe's run: 4 of 64), the four clean
   opens 0 dropped, `totalVideoFrames` 64-68, three loops 1 981-1 997 ms against the 2 219 ms bound; F's E 16.7-16.9 ms, W 16.5-16.7, E - W
   0.2 (A/A 0.2), the delay mutant moved it 99.9 ms; M's idle mutant read lower, E's PSS peak +21.5 MiB against W's +345 (after collection 15.6
   against 329). The probe's numbers reproduce.
2. **Each arm measures what §6 registers.** F: both starts fall after the bytes are in memory and one rendering step, before the `MediaSource` (E)
   or the decoder (W) exists; both ends are the first `requestAnimationFrame` once the frame can be shown (E's runs 0.2-0.3 ms after its frame
   callback, the same step, *measured* here). P: 10 opens a form, the counters read at the third wrap, the bound timed from `play()`. M: E W W E,
   a fresh browser an open, the same CPU and PSS reader for both; W's lateness is §5's rule (output against its slot, over two periods).
   `play_forms.mjs` encodes with no lag and no alt-ref at G 8, so frame 7 is referenced by none (8 is a key frame), as claimed.
3. **Mutants**: the probe's 12 reader mutants re-run, all killed (`mutants.txt`). Six of my own: three killed (the log's hardware verdict ignored,
   a stall counted clean, the period clause dropped); **three survive**, each making a mutant guard's claim in `expect()` always true (P's drop,
   F's delay, M's idle). Read correct as written, and the dry run prints their values, but `phone_play_test.py` does not hold them.

**Nits** (none blocks the card):
* n1. Add the three guard claims to `phone_play_test.py` (made-up rows where the drop, the delay and the idle each fail to show).
* n2. P's drop mutant rests on Chromium counting a missing fragment in `droppedVideoFrames` (it does in software, *measured*); the standard
  defines the counter as frames dropped before decode or past their display deadline, so the phone's hardware path may read 0, and the
  total check would not catch it (68 >= 63). Then the cell refuses to count, which is safe; the card should say what the sitting does then.
* n3. F resolves one display period (16.7 ms here; 8.3 ms if the phone runs at 120 Hz): every headless open read inside one step. The rows
  keep finer, not like-for-like readouts (E's `presentationTime` 9.1-9.9 ms, W's draw 8.6-14.4 ms); worth one column in the summary.
* n4. M's frames shown are E's total less dropped and W's drawn, late ones included (as §6 registers); the late count sits beside, so a
  late W divides its CPU by more frames than E would. Read the two columns together.

Fixtures and limits: `uscine_crc1` (one sound liver clip, 21 frames, 552 x 421) in ffmpeg libaom forms at crf 8 G 8 (not the product's coder);
headless Chromium 158, software decode, `no-preference` standing in for `prefer-hardware`, SwiftShader, one 4-core container; P 2 rounds, F 2,
M 1 of 10 s. Nothing here says how the phone behaves.

**For the owner, in plain words.** The three new phone cells (does the video element drop frames, which path shows the first picture sooner,
and what each costs the phone in CPU and memory) were checked by a session that did not build them. Their tools do what the protocol says,
both sides are timed from the same moment to the same kind of moment, and each cell refuses to count unless a planted fault shows; re-running
everything in the cloud gave the builder's numbers again. Nothing blocks the run card. Two things to know before the sitting: the
"dropped frame" plant may not register on the phone's hardware decoder, in which case that cell stops itself rather than reporting a
false pass; and the first-picture cell can only tell the two paths apart by more than one screen refresh (about 8-17 ms).
