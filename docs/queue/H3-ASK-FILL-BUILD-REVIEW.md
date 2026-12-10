state: done
started: 2026-12-10 19:05 UTC
heartbeat: 2026-12-10 19:05 UTC
by: EWJ3dCsh
outputs: findings here; docs/queue/H3-ASK-FILL-BUILD-REVIEW/mutants.txt; claude/h3-ask-fill 67806d92f (docs/lines/transport.md, one line); nothing merged, nothing run against the host
## Resume
2026-12-10 19:05 UTC: claimed (queue-2026-12-09.md: HOST-OUTAGE running; RANKED-DEEP-CAUSE-FIX-REVIEW's input claude/ranked-deep-cause moved at 19:00, under 20 minutes; this row next in table order). Next: read claude/h3-ask-fill against §8.2's protocol and TRANSFER-ARMS-PLAN-REVIEW's M1 and m8; re-run each test's mutant; check the product untouched.
2026-12-10 19:05 UTC: done. Nothing to resume. Next: H3-ASK-FILL-RUN (holds HOST-LOCK), with the minors below.

## Result

Read `claude/h3-ask-fill` 1085b138e (H3-ASK-FILL-BUILD, by wZSqn2Lp) against `docs/transport/delivery-prior-art.md` §8.2
*An ask during a fill, and the fill's own levers* and `docs/queue/TRANSFER-ARMS-PLAN-REVIEW.md`'s M1, m1, m2, m6, m8.
Fixtures: the code and its fake-link tests only; no series server, nginx, Docker daemon or host here, so nothing timed.

**No blocker.**

* **The cells match the protocol.** C3 (W, W′, Sa, Sb; the ask for frame 40 at 2 000 ms; Sa's rest asked when the ask's
  headers arrive, from the first byte not read; Sb beside on the page's connection), C4 (W, Sf, K1, K4, g4, frames 0-15)
  and C1s (the seek at `loadedmetadata` to 56/64 of the duration) are wired in `h3.mjs`, `h3-cells.mjs`, `h3/ask.js` and
  the page as written; every reading's base and floor in `h3_read.py`'s `READINGS` equals §8.2's table row by row.
* **M1 closed**: a clean W and Sf run in C4 every round, and K1, K4, g4 are read against Sf in the same round (a mutant
  reading them against W is killed). **m8 closed**: on a fake link that sends in the order asked, Sa's frame 40 lands before
  the aborted fill's frame 15, no aborted byte is kept, late ones are counted and void the check; removing the abort is
  killed. **m1** (×1.27-1.40, derived), **m2** (each baseline named) and **m6** (struck and corrected in place, dated) done.
* **The product untouched**: `git diff` against `claude/transfer-arms-plan` touches nothing under `server/`, `client/` or
  `deploy/`; `scripts/gate.sh` gains one line. Both test files pass here; `scripts/comment_budget.sh` ok. 8 mutants of my own:
  7 killed, 1 survives (m2 below). The build's `--quick` gate (green, 647 s) not re-run.

**Minors, for H3-ASK-FILL-RUN before its first row**

* **m1. C4's Sf ÷ W band excludes the value it cites.** §8.2 predicts ×0.97-1.10 "C2f again (measured ×0.96, ×0.96)"; the
  same band was "just below" in H3-HOST-RUN (`evidence/h3-fetch.md` line 115). Widen it to include ×0.96, dated, before any row.
* **m2. C4's arm list is untested.** Dropping Sf (or W) from `ARMS.C4` passes every test; `h3_read.py` then reports the K and
  g readings as "no verdict (void rounds)", not an error. Check the settings line's `cells.C4` names W and Sf before reading.
* **m3. No held verdict for C3 and C4.** `h3_read.py` prints each run's verdicts, and `held()` is applied only to the C1/C2
  answer; the rule (a verdict held only if both runs give it) and §8.2's decision (Sa or Sb worse on C3's ask in both runs)
  must be applied by hand from the two tables, or the line added. Its verdict words still say "S better/worse" where the
  reading is X against its base (K1 ÷ Sf).
* **m4. W's ask cell (`wAskFill`) and C1s are first exercised on the host.** Read statically against
  `client/transport/ts/frame-session.ts`: a re-asked fill replaces the old one's pending set, and an ended fill raises no
  error (WIRE.md: the server stops between frames), so the loop's exit is sound; but nothing has run it. Read round 0 (the
  warm-up) for C3 W/WW and C1s void reasons before the 16 counted rounds are spent. Sa's late-byte void can hardly fire in
  Chromium (an aborted body's queued chunks are discarded); that the abort reached nginx is best read from its access log's
  bytes sent for the aborted range, as the build's local check did on its own server.

**For the owner, in plain words**: the test that asks for a far-away image while a long download is running, done our way
and done the ordinary web way (cancel and ask again, or ask beside it), is built as its plan says, and a second session has now
checked it. The pieces that matter were broken on purpose and the tests caught them, and none of the product's own code was
touched. Nothing is wrong enough to stop it. There are four small things for the session that runs it: one prediction to
widen before the numbers come in, two checks to do by eye when reading the results, and to look at the first warm-up round
before spending the full run, because part of the test has never run anywhere yet. Nothing for you to decide.
