state: done
started: 2026-12-26 20:34 UTC
heartbeat: 2026-12-26 21:22 UTC
by: We7fGLQA
outputs: claude/list-jump-begin, 49b87d215, PR 1031

## Resume

2026-12-26 21:13 UTC: af3c87766: repair run, r150 done, r40 in progress. Next as before.
2026-12-26 21:06 UTC: b709ce81c: repair run in progress (rows/jump-begin-repair.jsonl; /tmp/wt-queue/run2.sh: r150 8 rounds then r40 6). Next: §3 results (begin_line.py + jump_line.py --ratio LR/LR-before), line doc transport.md (at 12 281 B on the base: trim), gate, draft PR into claude/list-bounded.
2026-12-26 21:01 UTC: 8456fe2c0: repair + test (mutated: fails with the continue restored) + §3 protocol pushed. Running r150 then r40: BASE=$PWD DIR=/tmp/sm FIXTURE=small-600x50000 RUNS=8|6 ARMS=LR-before,LR CELLS=SMALL LINKS=r150|r40 QUEUED=1 BEFORE_BIN=/tmp/series-server-before (release build at 09773e50f) OUT=lab/want-message/rows/jump-begin-repair.jsonl taskset -c 0-2 node lab/want-message/run.mjs. Next: §3 results, line doc, PR into claude/list-bounded.
2026-12-26 20:58 UTC: bb2759c7a: §2 results pushed (predictions held). Next: repair in server.rs steps (uncommitted in work tree; else redo: the select's sleep arm continues, the ask arm falls through), test a_want_arriving_while_the_bound_holds_is_begun_at_once, mutate, §3 protocol, run LR-before (BEFORE_BIN=binary of 09773e50f) vs LR at r150 8 rounds, r40 6, rows jump-begin-repair.jsonl.
2026-12-26 20:47 UTC: 98719f238: run of §2 in progress (rows land in lab/want-message/rows/jump-begin.jsonl; if stopped, rerun the Resume's run with the remaining rounds into the same file). Next: §2 results, then the repair: the bound's wait ends when a message arrives (server.rs steps, the select's ask arm falls through to plan.next), test a_want_arriving_while_the_bound_holds... asserts its head begun at once.
2026-12-26 20:43 UTC: 09773e50f: stamps + §2 protocol pushed. Running: BASE=$PWD DIR=/tmp/sm FIXTURE=small-600x50000 RUNS=8 ARMS=A4,LR CELLS=SMALL LINKS=r150 QUEUED=1 OUT=lab/want-message/rows/jump-begin.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/want-message/run.mjs (fixture: FRAMES=600 FRAME_BYTES=50000 SIDE=400 series.mjs /tmp/sm + pack-series). Next: begin_line.py table, §2 results, repair.
2026-12-26 20:38 UTC: fbffc5a69: §1 line pushed (docs/design/evidence/list-jump-begin.md). Next: stamps (page message written, server message read, walk's wait kind: open asked / bound wait start-end), protocol §2 pushed, then r150 SMALL A4,LR 8 rounds QUEUED=1 taskset -c 0-2 (README command).
2026-12-26 20:34 UTC: claimed. Next: the brief.

## Result

Done. Branch `claude/list-jump-begin` at `49b87d215`, draft PR 1031 into `claude/list-bounded`; page `docs/design/evidence/list-jump-begin.md` (§1 line `fbffc5a69` and §2 protocol `09773e50f` were pushed before the first counted run; §3 protocol `8456fe2c0` before the repair's run).
Found (measured, one 4-core container, headless Chromium, userspace relay 20 Mbit/s 170-packet queue, `bbr-bound`, 600 x 50 000 B, SMALL, r150 8 rounds): the page writes the message 2-6 ms after the gesture and the server reads it one way later (0 packets lost up). Then the walk holds it: A4 in a fill frame's stream open, waiting for the page's stream credit (8 of 8); LR in the bound's wait until the old want's bytes drain (7 of 8).
Repair (lab server, `server.rs` `steps`): a message ends the bound's wait. It removes a `continue` and adds no flag. Its test fails with the `continue` restored. r150 jump 806 -> 269 ms, ratio 0.334 (0.297-0.636); r40 0.945 (0.743-1.485); the head is begun 0-1 ms after the read in every visit. The r150 gain is larger than predicted: an association with the relay's queue, whose cause is theory. The fill counted from the page's start tripped the pre-registered 10 % at r40 because of the opening's re-dials (another row's); counted from the first picture it is 11.5 s in both arms.
No fix row for A4's wait: it comes from a fill with no bound using up the page's streams, and the list's bound removes it (LR waited for stream credit once, for 51 ms).
`list-small-jump.md`'s "not explained" is corrected in place. Gate: it stops at its prerequisites here (no WASM build, nothing installed). Ran instead: server lib tests 234 passed, comment budget ok, line docs within size on the merged tree. CI does not run on PRs into this base.
Not run: B, BURST, JUMP on `dbts_b1`, `cubic-restart`, a phone.
For the owner, in plain words: your jump request reached the server on time and then sat there. Today's server was waiting for your browser to let it open one more stream. The proposed design's test server was waiting for older images to leave. The second wait is fixed: on the slow test link the jump now takes about a quarter of a second instead of eight tenths. The first wait goes away with the proposed design.
