state: done
started: 2026-12-11 03:55 UTC
heartbeat: 2026-12-11 04:13 UTC
by: 1LgL6Lza
outputs: claude/decode-fail-ranked-review 7d18737b5 (from claude/decode-fail-ranked 6335e5a41): lab/decode-fail-ranked/rows-review-{on,off}.jsonl, the line note in docs/lines/release.md; findings below; DECODE-FAIL-RANKED-FIX and -FIX-REVIEW appended to docs/queue-2026-12-09.md. No PR (the brief names none).
## Resume
2026-12-11 04:13 UTC: done. Next: DECODE-FAIL-RANKED-FIX (B1). RANKED-ADOPT waits: its needs say "no blocker open".
2026-12-11 04:01 UTC: rig built (meson was missing: pip install meson). Intervention started: ON_TREE=/tmp/claude-0/rdc0 OFF_TREE=/tmp/claude-0/rv AF_BIN=/tmp/claude-0/tgt-a/target/release/series-server DIR=/tmp/claude-0/demo-series RUNS=15 bash /tmp/claude-0/rerun/run.sh (run.sh with OUT to /tmp/claude-0/rerun/rows-{on,off}.jsonl); a resume continues with FIRST= the next round.
2026-12-11 03:56 UTC: B1 found by a probe (below); rows re-counted (5 of 30 on, 0 of 30 off, one-sided Fisher p 0.0261, as stated). Building the rig in the background: `bash /tmp/claude-0/build.sh > /tmp/claude-0/build.log` (worktrees /tmp/claude-0/rv = 6335e5a41, rdc0 = f4590fb47, tgt-a = 83d56fb8c + log.patch; fixtures to /tmp/claude-0/demo-series). A resume reruns it (idempotent), then the intervention with run.sh, ON_TREE=/tmp/claude-0/rdc0 OFF_TREE=/tmp/claude-0/rv AF_BIN=/tmp/claude-0/tgt-a/target/release/series-server DIR=/tmp/claude-0/demo-series, OUT to the review's own files.
2026-12-11 03:55 UTC: the server's premise read (83d56fb8c link.rs, server.rs steps: frames written whole in order, streams finished, never reset); the test passes on the fix and fails pre-fix and on the three named mutants; a fourth (waitedOn always true) passes the whole suite. Next: a probe of a session lost or recycled while the kept frame is on the wire (worktree /tmp/claude-0/rv of 6335e5a41), then the relay intervention.
2026-12-11 03:55 UTC: claimed. Next: reproduce the cause from DECODE-FAIL-RANKED's description alone (claude/decode-fail-ranked 6335e5a41), run its test on the fix and on its mutants, re-run the relay intervention (lab/decode-fail-ranked/run.sh).

## Findings

**Reproduced from the description alone** (a session that wrote none of it):

* **The cause (C1), *read***: `pump()`'s orphan check is the message's one source; `forgetEnded()` at `6335e5a41`'s parent
  deletes every ended `wire` record, so a later frame in hand of the same group fails. The fix's premise, *read* in
  `83d56fb8c` (arm A): `server.rs` `steps()` awaits each `serve` in turn, `link.rs` `Media::send` writes a frame whole,
  then `finish()`es its stream; no `reset` anywhere in the send path. So a kept frame does arrive while the session lives.
* **The test**: `aFrameOvertakenWhenTheRunEndsStillDecodes` passes on `6335e5a41` and fails on the tree before the fix and
  on the three named mutants (check removed; only `decoding` counted; `j = index + 2`), 2 checks each.
* **The intervention re-run, *measured***: `lab/decode-fail-ranked/run.sh` unchanged but its output path, 15 rounds,
  04:01-04:12 UTC: before the fix **3 of 30** visits failed, each "frame 2 of its group did not decode", all J3; after it
  **0 of 30**; none voided, no other error. One-sided Fisher p 0.12 on its own; pooled with the row's 5 of 30 against 0
  of 30, 8 of 60 against 0 of 60, p 0.003. Kept medians, read only: J1 jump 991 against 1029 ms, J3 1526 against 1539 ms.
  The row's rows re-counted: 5 of 30 and 0 of 30, p 0.0261, as stated.
* **Fixtures and limits**: `dbts_b1` (HTJ2K exact) and `dbts_b1-q8-g8` (23,208,296 bytes, the row's size) ingested here
  by `scripts/demo-series.sh`'s `ingest()`; one form (LONG: 150 ms one way, 50 Mbit/s, 300 ms queue, 0.1 % loss), one arm
  (AB: `83d56fb8c` + `lab/ranked-deep-cause/log.patch`, `bbr`); the rig's userspace relay on one 4-vCPU cloud container,
  headless Chromium via Playwright, software decode. No phone, no real link, not the lab host.

**B1 (blocker): a frame kept for its successor is never re-asked once the session is resumed, so its group is lost
silently and holds a decoder.** The kept record is `wire` with priority `fill`, but no longer in `wanted` (cleared when
the run ended) and not an owed ask. `resume()` and `recycle()` re-ask only `owedAsks()` (priority `ask`); `watch()` and
`resume()` return early when `wanted` and the owed asks are empty; `serveWant()` skips any index with a record; and
`holdsAGroup` keeps the decoder whose `next` is the kept frame. The ADR's sentence "a session lost on the way fails the
wire records as lost, as for any owed frame" holds only when the re-dials run out. *Probe* (in node, the test's stand-in
transport, `survival` on as in the product): want 0-15 (one run), frames 0, 1, 3 land, a jump to 48-55, the ask for 48
lands, the session closes before frame 2, the session resumes.

| | before the fix (`f4590fb47`) | the fix (`6335e5a41`) |
| --- | --- | --- |
| frame 3 after the resume | failed, "frame 2 of its group did not decode" | neither shown nor failed |
| the reader scrolls back over 0-15 | a run `[2,15]` is asked | asks 4-7 only; 2 and 3 never asked |
| decoded of 0-15, every ask and run served, 3 decoders | 0, 1, 8-15 | 0, 1, 8-15 |
| the same, 1 decoder | 0, 1, 8-15 | 0, 1 only: the decoder held by group 0 decodes nothing more |

So the fix trades a named failure for a silent, permanent hole whenever the session is lost while the kept frame is on
the wire (a lossy phone link is the target). The probe's code is in this session's scratch only; the fix row writes it
as a test. Before the fix 2 and 4-7 are not decoded either in the probe (the failure is at least named); a fix should
leave all of 0-15 decoded. *Sketch, untested*: treat a kept frame as owed across a resume (re-ask it, or put it back in
`wanted` so the next run covers it), or on a resume drop the kept records and let the orphan check name the failure.

**m1 (minor)**: a fourth mutant, `waitedOn` answering always true (no ended `wire` record ever forgotten), passes the whole
suite: the forgetting branch has no test of its own.

**m2 (minor)**: the run's rig script and its build (`/home/user/dfr/build.sh` in the row's Resume) are not committed; the
review rebuilt it from `scripts/demo-series.sh` and the worktrees named (meson was missing here: `pip install meson`).

## Result

1. Cause C1 and the fix's mechanism reproduced from the description: read in the client and the server, the test failing
   on the pre-fix tree and on three mutants, the relay intervention re-run (3 of 30 before, 0 of 30 after; pooled 8 of 60
   against 0 of 60, p 0.003). Fixtures and limits above.
2. **B1, blocker**: after a resume the kept frame is never asked again, so its group is never shown and never failed, and
   with one decoder nothing more decodes. DECODE-FAIL-RANKED-FIX and its review are appended; RANKED-ADOPT waits on them.
3. m1 (an untested branch), m2 (the rig's build not committed).

**For the owner, in plain words**: the earlier row found the right cause and its fix stops the "did not decode" failures:
on the test link I saw 3 failures in 30 visits without it and none in 30 with it, the same direction it saw. But the fix
makes the client wait for a frame it knows is coming, and if the connection drops and is re-made while that frame is
still travelling, nobody asks for it again: those frames are then never shown and no error says so, which is worse than
the visible failure it replaced. That case needs one more change before ranked streams go into the release.
