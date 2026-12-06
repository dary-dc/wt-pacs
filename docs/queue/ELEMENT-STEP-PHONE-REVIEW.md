state: done
started: 2026-12-06 19:46 UTC
heartbeat: 2026-12-06 19:51 UTC
by: 53b8aKta
outputs: findings here; claude/us-element c164e668d (codecs line: reviewed, no blocker); nothing merged, no PR
## Resume
Done. Claimed 19:46:25 UTC, about 40 s before the inputs' 20-minute mark (their last push 19:27:10); nothing moved since.
## Result
**No blocker.** Read e7314d3f4, 7a878c31d, e59458fa8 on `claude/us-element`. The protocol (cell S, us-element.md §6) was pushed at
19:18:57, before the tool (19:26:36) and any run, and holds no result. `phone_step.py` reads it as written and as element-step.md §1
does (frame-exact per G and rule; failed reads over 1 % void; cost per G and kind, median and p90 with n; G against G 1 beyond the
larger opens-to-opens max - min); `hwclip.py`'s `visit` gives each open a fresh browser (Chrome force-stopped, tabs closed), and the
page's `Date.now()` and `logcat -v epoch` read the same clock. *Measured, reproduced here* (headless Chromium, software, one 4-core
container, 1 round, fixture: clip.py's synthetic 552 x 420 clip, G 1, 8, 16): `phone.sh step-dry` green in 2 min 9 s, the plant read
37 as 38 on all 18 moves asked 37 and nothing else wrong; the clean round 0 wrong, 0 unread of 1 146. `phone_step_test.py` holds.
A mutant of my own, `clip.py` ignoring `--plant`, fails the planted round ("the plant read wrong at every G and rule"): killed. Comment
budget, links, personal paths, `hwclip_test.py` green.
Notes (none blocks the run): **N1** the planted round is read over hardware opens only, so if one of its three opens decodes in
software the plant's G is dropped and the cell stops with "the plant read wrong at every G and rule" FAIL although the reading
worked (shown on made-up opens: hardware, software, hardware). It fails safe; reading the planted round over every open would fix
it. **N2** my dry rerun had 28-36 of 126-128 callbacks slow at G 16 against the note's 20-23: the dry share moves between runs
(about 1 in 6 to 1 in 4), no verdict rests on it. **N3** the log-span reading is claim-tested on made-up lines only; the phone
is its first real test. **N4** `phone.sh` reuses clips already in OUT, so a stale OUT keeps old clips.

For the owner: the one-command phone test for "does Chrome's own player, on the phone's hardware decoder, show exactly the frame
asked when stepping through an AV1 clip, and how fast" is sound and was written down before it was built. I reran its cloud
rehearsal and it passed the same way; I also broke the deliberately wrong frame and the test caught that. One rough edge: if the
phone happens to use its software decoder for just one of the three opens of the rehearsal-with-a-wrong-frame, the test stops
and says the check is broken when it is not; rerunning is the workaround until that is changed. Nothing here needs a decision.
