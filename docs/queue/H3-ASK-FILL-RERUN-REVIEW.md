state: done
started: 2026-12-11 04:26 UTC
heartbeat: 2026-12-11 04:29 UTC
by: qWibeFmu
outputs: this file; docs/queue/H3-ASK-FILL-RERUN-REVIEW/ (rederive.py, rederived.txt) on claude/work-ledger; the transport line's entry on claude/h3-ask-fill 6a6453a3b; no fix row (no blocker)
## Resume
2026-12-11 04:26 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; H2-ARM-RUN waits on the profiles' install, the coordinator's; this row due: H3-ASK-FILL-RERUN done 04:26).
2026-12-11 04:29 UTC: done. Rows re-read from both workflow logs, verdict re-derived with code of my own, the fix's test mutated, nginx's access log tallied; no blocker, two minors, two notes. Nothing to resume.
## Findings

Read blind against `claude/h3-ask-fill` `ee66ede48` (`docs/transport/delivery-prior-art.md` §8.1's rule, §8.2's C3 protocol and
void rules, `docs/transport/evidence/h3-fetch.md` §C3 again, `lab/net-client/h3-cells.mjs`, `h3.mjs`, `h3-ask.test.mjs`) and
`lab-host/results` `results/20261211-0346-h3ar-run/` (S's job: `out.txt`, `files/access.log`).

**Reproduced (measured, re-read):**

* **Rows.** Both runs' logs fetched afresh (`gh api repos/dary-dc/wt-pacs/actions/runs/{48706755365,48708252790}/logs`): 68
  `h3 {"round"...}` lines each, byte-equal to `lab/net-client/rows/h3-ask-2026-12-11-rerun1.txt` and `-rerun2.txt`. No row
  carries a `void`; `rcvbufErrors` 0 in all 136. Every round holds W, W′, Sa and Sb once, in the order's four rotations.
* **Verdict.** Re-derived by `rederive.py` (not `h3_read.py`): round 0 dropped, R = X ÷ W of its round, median of R − 1,
  10 000 bootstrap resamples of rounds (seed 1), the floor the larger of 2 % and the A/A W′ ÷ W interval's larger end per
  reading. Every median, interval, floor and verdict equals `h3-ask-2026-12-11-reread.txt` and the evidence's table; every
  median in ms in the evidence reproduced (`rederived.txt`). Held across runs, by hand: frame 0 S better for Sa and Sb; nothing
  else. **The ask not decided**, neither branch of §8.2's *What it decides* fires: as written.
* **The fix** (`1e7d988c0`): `h3-ask.test.mjs` passes; four mutants of `askVoid`'s guard each fail it (`r.rest &&`,
  `typeof r.rest === "object" &&` (throws on `null`), `r.rest !== undefined &&`, `(r.rest instanceof Object || typeof r.rest
  === "number") &&`). W's other voids (`endedBeforeAsk`, the hashes, errors) still run before the row is written (`h3.mjs`
  `wAskCheck`).
* **C3's void rules, checked on the rows.** No fill ended before T (shortest fill 6 295 ms). Every Sa rest answer is 206 with
  `Content-Range` from its `from` to byte 34 277 350. W's re-ask counts as the evidence's table states (run 1: from 3 ×6, 5 ×26;
  run 2: 6 ×27, 8 ×5, round 0 aside).
* **HTTP/3, independently of the page.** nginx's access log holds 170 data requests, all `HTTP/3.0`: Sa 3 a check (the
  aborted `bytes=0-` range 206, frame 40's GET 200, the rest's range 206) × 34, Sb 2 a check × 34, exactly the rows' count;
  the 11 TCP requests (5 HTTP/2.0, 6 HTTP/1.1) are page and manifest reads, none timed.

**m1 (the plain words).** "our own transport, raced against itself, varies by 12 to 20 %, more than the difference between the
two" is untrue of run 1: there S's ask medians were +16.8 % (Sa) and +33.4 % (Sb) above W's, both intervals above zero
([+5.5, +30.6], [+10.7, +47.0]), against an A/A median of −2.2 % and a floor of 11.9 %. The verdict is right (each interval's
lower end inside the floor, and run 2 the other way), but the reason in plain words is the runs' disagreement, not a difference
smaller than the noise. Say: "one run had our transport clearly faster, the other the web server; our own spread is 12-20 %".

**m2 (an unreported slow check).** Run 1, round 9, W′ (`9-C3-WW-1796960441963`): ask 8 470 ms, fill 25 048 ms, frame 0 3 546 ms,
the only check whose frame 0 landed after T and three times any other fill; not void by any rule, not named in the evidence.
It enters only the A/A; without its round the frame-0 A/A is +0.1 % [−2.6, +3.4] and Sa, Sb −22.2 %, −20.9 %, both still S
better: nothing changes. One clause in §C3 again's limits.

**n1.** The two runs differ in more than the coast the Reading names: RTT 188-196 against 115-122 ms, and `rmem_max` 4 MiB
against 1 MiB (the table prints both). Which, if any, turns the sign is untested; the Reading could name all three.

**n2 (the build's, not this run's).** `sChecked` looks an expected URL up with `entries.find`, so in Sa only the first of the
two requests to the fill's URL (the aborted range) is checked for `h3` and the page's connection; the rest's GET is not. The
access log closes it for this run (all on HTTP/3; the connection is not in the log). For the next build of `h3.mjs`.

## Result

H3-ASK-FILL-RERUN reviewed blind: **no blocker**. Rows byte-equal to both job logs; every verdict, interval and floor
re-derived with a separate reader; the harness fix's test fails on four mutants; all 170 S data requests on HTTP/3 in nginx's
log. As written: **the ask not decided** (§8.2 decides nothing on it), Sa's fill not held, Sb's a tie or not decided, **S's
frame 0 before the ask held better** (×0.78-0.79 against W, band ×0.85-0.90 missed). Two minors: the plain words misstate why
the ask is undecided (m1); one slow W′ check unreported, verdicts unchanged without it (m2). No fix row.

Fixtures and limits (as the run's): `dbts_b1` frames 0-15 (34.3 MB) and frame 40 asked at 2 s; two GitHub-hosted runners (AWS
us-west-2, Azure eastus), one night, Chromium 141 headless; the host's ~53 Mbit/s cap binds every fill (33-40 Mbit/s, the link,
*derived*); never a phone, a radio, Firefox or Safari.

**For the owner, in plain words**: I checked the re-run independently, from the raw logs, and its numbers and its answer are
right: we still cannot tell whether our transport or an ordinary web server delivers a far image sooner in the middle of a
big download. One wording in its summary is off: it is not that the two are too close to tell apart, but that one run clearly
favoured us and the other the web server, and our own repeats vary a lot. What is solid is that the first image of a big
download comes about a fifth sooner from the web server. Nothing for you to decide.
