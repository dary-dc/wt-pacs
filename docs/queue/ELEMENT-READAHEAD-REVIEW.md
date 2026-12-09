state: done
started: 2026-12-09 00:16 UTC
heartbeat: 2026-12-09 00:25 UTC
by: Wibk4wib
outputs: this file; claude/us-element 125be5cf8 (docs/lines/codecs.md, one clause). Reviewed: claude/us-element c1f3a469f and docs/queue/ELEMENT-READAHEAD.md. No fix (no blocker), no PR, nothing merged.
## Resume
Done. Nothing next on this row.
## Result
**No blocker.** Checked blind against `element-step.md` §4 at `c1f3a469f`.
1. **Sources**: every quote of §4.1 to §4.3 (Chromium `158.0.8127.88`, 13 lines in 9 files; Firefox `FIREFOX_155_0_RELEASE`, 11 in 5 files; HTML's media section, 2 sentences, fetched 2026-12-09) fetched at its tag and found verbatim at the lines cited.
2. **The count re-run** (*measured*, this container: 4 cores, headless Chromium 158.0.8127.88, software decode, the 64-frame 552 x 420 synthetic clip remade by `clip.py`, G 1, 8, 16, one round each): `--played`: up to the target PASS on every move, read ahead 5 (5-5) at every G and kind, page counter 4, the same time again 192 of 192, the same numbers as the row's rows. `--cdp` dry against a Chromium on port 9222: the same, node exited by itself, only its own tab opened and closed.
3. **The mutant caught**: `--cdp --mutate` (G 8 served as G 1), one frame up to the target on 31 of 254 moves, as the row's.
4. **Firefox not re-run**: no Firefox build in this container (Playwright's `firefox-1543` absent). Its 10 checked from the row's raw rows instead: read ahead = counted - (k - key + 1) = 10 on 215 of 215 moves with room at each G (min = max = 10).
Minor, not blocking: m1 `decodes_summary.py` still predicts Chromium's read-ahead as 3 (`READ_AHEAD`, header "A = 3 as predicted", the predicted column off by +2) against §4.1's sourced 5; m2 its Firefox check prints FAIL on a `--played` run whose rows hold §4.2's prediction (the rows carry `played`; the check could add 10); m3 §4.2's "3 + 1 for a hardware one" is a floor: `GetAmpleVideoFrames` takes the larger of the pref, `MIN_VIDEO_QUEUE_SIZE` (3) and the reader's own minimum (`MediaDecoderStateMachine.cpp` L4695-L4704), so a hardware decoder may hold more.
Scope: one host, software decode, one synthetic clip, Chromium only re-run; nothing speaks for a phone or a hardware decoder.

**For the owner, in plain words.** I checked the previous row's explanation of why the browser's video player decodes extra pictures every time we step. Every line of browser source code it quotes says what it claims, and re-running its counter here gave exactly its numbers: Chromium decodes 5 pictures past the one asked on every step and throws them away at the next step. I could not re-run Firefox (it is not installed here), but its saved numbers agree with its source. The tool that will count this on your phone works the same way against a browser over the debugging link. Three small fixes are worth doing in the summary script and one sentence, none of which changes the conclusion. No decision asked.
