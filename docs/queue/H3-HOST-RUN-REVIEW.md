state: done
started: 2026-12-10 16:38 UTC
heartbeat: 2026-12-10 16:40 UTC
by: hR2fDRKY
outputs: this file; docs/queue/H3-HOST-RUN-REVIEW/ (rederive.py, frame0.py, rederived.txt) on claude/work-ledger; H3-HOST-RUN-FIX and H3-HOST-RUN-FIX-REVIEW appended to docs/queue-2026-12-09.md; the transport line's entry on claude/h3-host-build 6f17b7466
## Resume
2026-12-10 16:38 UTC: claimed (docs/queue-2026-12-09.md: HOST-OUTAGE running, HOST-OUTAGE-REVIEW waits on it; H3-HOST-RUN done 16:36 by hzg97Fqv, so its review is the first due row with its needs met).
2026-12-10 16:40 UTC: done. Rows re-read from both workflow logs, verdict re-derived with code of my own, the access log tallied, findings below; one blocker, its fix loop appended. Nothing to resume.
## Findings

Read blind against `claude/h3-host-build` `28e23b97b` (`docs/transport/evidence/h3-fetch.md`, `delivery-prior-art.md` §8.1's
rule and measured table, `docs/levers.md`, `docs/lines/transport.md`) and `lab-host/results` `results/20261210-1543-h3-run/`.

**Reproduced (measured, re-read):**

* **Rows.** Both runs' logs fetched afresh (`gh api repos/dary-dc/wt-pacs/actions/runs/{48583967427,48587115979}/logs`, step
  "The check, scrubbed of the host"): 170 `h3 {"round"...}` lines each, byte-equal to `lab/net-client/rows/h3-2026-12-10-run1.txt`
  and `-run2.txt`. No row carries a `void`; no `rcvbufErrors` above 0 in any of the 340.
* **Verdict.** Re-derived with my own reader (`H3-HOST-RUN-REVIEW/rederive.py`, not `h3_read.py`): round 0 dropped, each S arm
  paired with W of its round (C1e with C1's W fill, C2f with C2's W fill), median of R − 1, 10 000 bootstrap resamples of rounds,
  seed 1, the floor the larger of 2 % and the A/A interval's larger end (C1 for C1f and C1e; C2r for C0, C1x, C2r, C2f, C2a; C2r's
  frame 0 for both frame-0 readings). Every median, interval, floor and verdict equals `h3-2026-12-10-read.txt`; the answer is
  **not decided**, no cell worse for S, as written. Every median in the evidence's table, the A/A medians and W's dial (372 / 354 ms,
  C0's `readyMs`) reproduced (`rederived.txt`).
* **Order.** Every round holds every arm of every cell once; C2's arms rotate through the Williams order round by round.
* **HTTP/3, independently of the page's void check** (the rows print no protocol reading, the build review's minor): nginx's
  access log holds 1 296 HTTP/3 requests (1 228 × 200, 68 × 206) and 11 over TCP. The 748 data requests are all HTTP/3 and are
  exactly the rows' count (22 a round: C0 1, C1 Sf 2, Se 1, C2 Sr 2, Sf 16; × 17 rounds × 2 runs); the 274 page and
  `session.js` loads are 8 checks a round × 34 plus each run's settings page, all HTTP/3. The 11 TCP requests are 5 HTTP/2.0 at
  15:45:02-04 UTC, before run 1's first check (15:45:07), and 6 HTTP/1.1 manifest reads; none is timed. C1e: one media request a
  check in all 34, `bytes=0-` answered `0-472940/472941`.

**B1 (blocker: the explanation, not the verdict).** The evidence's §Reading, its "So the run says ... our delivery starts every
transfer from a smaller window than a stock HTTP/3 server does" (stated as what the run says, past the **theory** label), §8.1's
measured paragraph ("where the transfer's starting congestion window governs"), the `levers.md` row ("the gap the starting
window's"), the transport line and the plain words ("The likely reason ... our connection starts each transfer cautiously ...
those are settings of ours that can be changed, and two of them are already open questions for you") attribute S's lead on small
transfers to the starting window: S's connection warmed by the page, W's idle restart, W's never-used session. The run's own rows
contradict this for C1f. Frame 0 of the AV1 series is 16 028 B (`manifests.json`), more than W's 12 000 B initial window: on a
connection whose window had grown with the page's ~21 kB (`/h3/` 6 805 B, `session.js` 14 005 B, access log), it leaves in one
flight instead of two, about one round trip (115-180 ms) sooner. Measured, S ÷ W − 1 on C1f's frame 0: **+0.8 % [+0.5, +1.3]**
run 1, **+0.2 % [−1.8, +1.2]** run 2 (`frame0.py`), a tie; the evidence itself prints 243 against 246 ms and does not see the
conflict. So in C1f the two start the transfer alike and S's 140-160 ms lead builds later in the fill. The protocol named another
stack difference that predicts exactly that shape: nginx has no pacer where quinn paces (§8.1, *Why nginx*); ACK handling and the
slow-start exit are others; none is tested. The start window is established by construction only in C1x (W on a never-used
session, named), and C0's gap is W's dial (372 / 354 ms against S's handshake), a protocol cost, not a setting. Telling the owner
the gap is "settings of ours that can be changed", pointing at the initial window the owner holds (HOST-IW-REAL-FIX's B1 kept that
default the owner's), steers a decision on an explanation the run's rows contradict. The verdict and every number stand.

**m1.** The plain words call the 34 MB load "equal: about 6.6 seconds either way" and "the big load ties"; by the rule it is not
held (run 1 not decided, [−8.3, +1.0] %), S's median ahead in all four readings (−3.3, −1.7, −4.0, −4.0 %). Say "within a few per
cent, not a tie by the rule", as the Verdict section does.

**m2.** C1e's reading spans two clocks (the net log's last byte against the page's `src` stamp; the build review's minor). The
evidence's limits do not name it; C1e decides nothing, so one clause in §Fixtures and limits.

**n1.** The rows print no per-request protocol reading; the access log above closes that for this run. Printing them is for the
next run of `h3.mjs`, not a fix here.

## Result

1. **Rows and verdict reproduced** from the workflow logs with a reader of my own: both runs byte-equal to the committed rows,
   340 checks, none void, no `RcvbufErrors` rise; every median, interval, floor and verdict equal; **not decided**, nothing worse
   for S, as H3-HOST-RUN wrote.
2. **HTTP/3 confirmed independently** from nginx's access log: all 748 data requests and all 274 page loads on HTTP/3, the 11 TCP
   requests untimed (5 before the first check, 6 manifest reads).
3. **B1**: the explanation is contradicted by the run's own rows. C1f's frame 0 (16 kB, more than one initial window) ties
   (+0.8 %, +0.2 %), so S's connection did not start that transfer with a larger window; the lead builds during the fill, which
   pacing (named in §8.1) or another stack difference fits as well; untested. The evidence, §8.1, the levers row, the line and the
   plain words state the start window as the cause and point the owner at the initial window. Fix row appended (docs only).
4. **m1, m2, n1** as above.
5. **Fixtures and limits**: the run's (two runs, 16 rounds each, Azure eastus3 and eastus2 runners, Chromium 141, 4 vCPU, software
   decode; the host's ~53 Mbit/s ceiling, the fills at 41-42 Mbit/s under it; `dbts_b1` frames 0-15 and 40, `usb_cine` frame 37,
   lossy-sourced, and its AV1 coding). This review ran nothing against the host.

**For the owner, in plain words**: I re-checked the race between our image delivery and an ordinary HTTP/3 server from the raw
logs, with my own arithmetic. The numbers and the rule's answer ("not decided, and the ordinary server is never worse") are
right, and the ordinary server's requests really were all HTTP/3. What is not right is the explanation offered to you. It says our
connection is slower on small transfers because it starts each one with a small window, and points you at the starting window
setting. But the run itself shows that the first ultrasound frame, which is bigger than our starting window, arrived at the same
moment from both servers; a warmer start would have made the ordinary server's frame arrive a round trip sooner. So the gap opens
later in each transfer, and another known difference (our server paces its packets, the ordinary one does not) fits at least as
well. Nobody has tested which. A fix row corrects the explanation before it is used for any decision; the measurements stay.
