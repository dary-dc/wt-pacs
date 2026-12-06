state: done
started: 2026-12-06 11:21 UTC
heartbeat: 2026-12-06 11:47 UTC
by: hRn72SuP
outputs: findings here; `ASK-BOUND-REVIEW/` (the DEEP18 rerun's server logs and rows, the gate log); nothing merged
## Result (2026-12-06 11:47 UTC)

Reviewed `claude/ask-bound` at `15281e056` by a session that wrote none of it. **No blocker**; four minor findings.

1. **Rows re-summarised** (`node lab/ask-bound/summary.mjs` on both files): byte for byte the pushed `summary-1206.txt` and
   `summary-1206-deep.txt`. Re-derived from the rows (*measured*): relay bytes R − P on DEEP18 951 221 B, overflow drops 2 007
   against 1 720, R ÷ W jump 0.53-0.79 and fill 0.80-0.88 (the evidence says 0.87), every figure of the evidence's table.
2. **The cause, read again from the servers' logs.** The original logs were never pushed (`target/asks-first-run/`, lost), so DEEP18
   J1 P and R were rerun, 3 rounds, same rig and fixtures (4 of 6 visits void by the relay's timing: the logs are what was read, not
   times). Every visit: P writes frames 0-13 (6 446 965 B) before the ask; R writes 0-15 within 1 ms, frames 14 and 15 = 931 059 B,
   never wanted after the jump (it wants 40-49); P 24 frames a visit, R 26, in the original 26 rows too. **Confirmed.**
3. **Refuted predictions are said so**, but only on DEEP18. Minor M1: prediction (1) also fails the other way, unreported: P, AA and W
   wrote frames twice in some LOSS visits (up to 4-6 frames, 2.9 MB) and R in two LTE F and one LOSS F visit (no jump at all).
   The evidence should say so in one line; the cause is not known.
4. **The protocol's change after the pilot**: `9710aed9b` 09:39:35, first counted row 09:39:44, DEEP18's rows 10:17-10:20: before
   the counted rows, as written. Minor M2: the same commit also fixed the log parser (its regex never matched `frame written`),
   so the pilot's "no frame twice" was not counted by the rig; the evidence should not lean on it.
5. **Gate** `--quick` green on `15281e056` (741 s; skips: the decoders' rebuild, native painter and window, stacks end to end, the
   cross-codec arm, nginx), log in `ASK-BOUND-REVIEW/`.
6. **The recommendation follows**, as a next step, not an adoption: R beats W on every jump and fill after one on LTE and LOSS
   (medians; minor M3: W's LTE J3 fill interval [0.44-1.14] and R's [0.55-0.99] are wide, AA's [0.88-1.64]). What a reset buys
   is bounded by the part of frames 14-15 still unsent at the ask (cwnd 1.88 MB at R's ask in the rerun, quinn shares equal-rank
   streams): measure the unsent bytes at the ask in that build. Minor M4: "the credit no longer binds by the jump on LTE, and on
   LOSS" reads garbled; the `frame written` debug line in `link.rs` is a lab line in product code, to drop or keep by name if merged.

Fixtures and limits: `dbts_b1-q8-g8` and `dbts_b1`; one 4-vCPU container, headless Chromium, software decode, the userspace relay.

**For the owner, in plain words.** The measurement holds up. When you jump during a download on a slow link with a very deep router
queue, the ranked-streams server has already handed the network two frames of the old download that nobody needs any more, about
0.9 MB; I re-ran it and saw exactly those two frames every time. Elsewhere, ranked streams make jumps 2 to 7 times faster than today
and beat the cheaper fix. Cancelling the unneeded frames at the jump is the sensible next build, but how much it saves depends on how
much of them has not yet left the server, which should be measured in that build.

## Resume
2026-12-06 11:21 UTC: claimed. Next: check out `claude/ask-bound` (`15281e056`), re-summarise its rows with `node lab/ask-bound/summary.mjs`, read the server logs for DEEP18, check the pilot change against the rows' stamps, run the gate, judge the recommendation.
2026-12-06 11:22 UTC: both summaries reproduce byte for byte; the pilot's protocol commit `9710aed9b` (09:39:35) precedes the first counted row (09:39:44). The servers' logs are not on origin (`target/asks-first-run/`, lost with the session): next, rebuild the rig and rerun DEEP18 J1 P and R a few rounds to read the cause from the logs; then the gate.
2026-12-06 11:23 UTC: re-derived from the rows: relay bytes R − P on DEEP18 951 221 B (the evidence's figure), overflow 2 007 against 1 720, frames written R 26 against P 24 in every DEEP18 visit, R ÷ W jump 0.53-0.79 and fill 0.80-0.88. Draft findings: prediction (1) also fails on the other side (P, AA and W wrote frames twice in some LOSS visits, R in two LTE F and one LOSS F visit: not reported); the pilot's twice count came from a parser the protocol commit fixed; W's LTE J3 fill interval crosses 1. Setup for the DEEP18 rerun running (`/tmp/claude-0/abr/setup.sh`, a worktree of `claude/ask-bound` at /home/user/ab). If resumed: redo that setup, then run DEEP18 J1 P,R 3 rounds with run.mjs and read `target/asks-first-run/*-4433.log` and `*-4443.log`.
2026-12-06 11:34 UTC: DEEP18 J1 rerun, P and R, 3 rounds (4 of 6 visits void by the relay's self-timing: the logs are what was read, not the times). Logs in `ASK-BOUND-REVIEW/`: every visit, P writes frames 0-13 (6 446 965 B) before the ask, R 0-15 within 1 ms of each other, 14 and 15 = 931 059 B, never asked after (the jump wants 40-49): the cause confirmed. Next: gate `--quick` on `15281e056`.
2026-12-06 11:47 UTC: done; nothing owed by this row. The four minor findings go to whoever next touches `claude/ask-bound`.
