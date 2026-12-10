state: done
started: 2026-12-10 17:50 UTC
heartbeat: 2026-12-10 17:54 UTC
by: H1Da4MWW
outputs: findings in this file; reviewed claude/transfer-arms-plan 132654c72 (667d496e2, delivery-prior-art.md §8.2 *The arms plan*); claude/transfer-arms-plan f9a87ea1b (line doc only, docs/lines/transport.md); docs/queue-2026-12-09.md: the plan's first group appended (H3-ASK-FILL-BUILD, -BUILD-REVIEW, -RUN, -RUN-REVIEW; TCP-WAYS-BUILD, -BUILD-REVIEW, -RUN, -RUN-REVIEW), M1 and the minors in their briefs. No blocker, no fix row, no PR, nothing merged, built or run against the host.
## Resume
2026-12-10 17:54 UTC: done. Nothing to resume. Next: H3-ASK-FILL-BUILD and TCP-WAYS-BUILD (from 12-10 18:30; they can run at once), then their reviews and runs.
2026-12-10 17:55 UTC: findings written (below). Next: append the first group's eight rows to docs/queue-2026-12-09.md §Rows after this row; the transport line's entry on claude/transfer-arms-plan; state done, DONE.log.
## Findings

Read blind: §8.2's survey and the plan at `132654c72`, its sources, §8.1's protocol and H3-HOST-RUN's measured table
(`docs/transport/evidence/h3-fetch.md`), `docs/transport/evidence/stacks.md` §5-§6, the RFCs fetched from rfc-editor.org
2026-12-10. The plan's status file was read only after the findings below were written.

**The brief's three checks.**

* **Every "ruled out" holds against its source.** Each quote was checked against the source, word for word:
  * RFC 9221's abstract, "This document defines an extension to the QUIC transport protocol to add support for sending and
    receiving unreliable datagrams over a QUIC connection."
  * §6's QUIC-FEC line, "the FEC overhead negatively impacts the download completion time".
  * [T10]'s "A publish/subscribe protocol that runs over QUIC and WebTransport".
  * RFC 8831 §6.6, "the sender SHOULD limit the maximum message size to 16 KB to avoid monopolization".
  * RFC 9218 §10, "Expressing priority is only a suggestion."
  
  The derived numbers reproduce: 2.15 MB ÷ 16 KB ≈ 131-135 messages; 17 × 2 × 107 MB ≈ 3.6 GB; 17 × 7 × 34 MB ≈ 4.0 GB;
  2 × (4.0 + 2.3) = 12.6 GB. The build facts hold:
  * `lab_get.rs` is 303 lines, with 67 in `server.rs` (`claude/transport-arms`, 2026-11-18).
  * S has `listen 4434 ssl; http2 on;` (`lab/host/h3.py`).
  * The host opens UDP 4433 and 4434 only (`docs/design/lab-host.md`'s rules).
  * `WS_URL` goes through nginx's 443 (`lab/host/deploy.sh`).
* **No way dropped silently.** Each of the survey table's ten ways is placed. Datagrams are added. The brief's variations
  are all placed: a frame, a group, a range, the whole file, the streamed GET, `src`. Four variations named in §8.2's own
  text have no line in the plan; see m5.
* **The order is defensible.** Item 1 is the one cell §8.1 never claims, and §8.1's *What it decides* names it as the next
  question. It needs no server build, and the relay's AD cell measured the largest spread there (×1.67-1.80 for a GET a
  frame). G comes third, behind half a day and 3 h of build, because it needs about a day and a half and a port that only
  the owner can give.

**Blockers**: none.

**Major**

* **M1. The K and g variations have no reference in their own rounds.** Item 1's seven fills a round are W, W′, S-abort,
  S-beside, K = 1, K = 4 and g = 4. The predictions for K = 4 and g = 4 read "a tie with C2f", and K = 1's read against
  some fill. But C2f (K = 16) and a clean fill do not run in those rounds: W's fill carries frame 40's ask. A ratio taken
  against H3-HOST-RUN's C2f would be a before/after across days, runners and regions, which `CLAUDE.md` §Measurement
  forbids ("Interleave the variants"). Fix in H3-ASK-FILL-BUILD: add S-frames (C2f, K = 16) and a clean W fill (C2r's W)
  to the same rounds. That makes nine fills, about 5.2 GB a run (17 × 9 × 34 MB, **derived**) and about 4 more host
  minutes. The K and g ratios are then taken against C2f in the same round.

**Minors** (each carried into the brief of the row that owns it)

* **m1. K = 1's fill prediction sits below its own mechanism.** One RTT of silence a frame, 15 gaps, at H3-HOST-RUN's
  measured 117-178 ms (`h3-fetch.md` runs 1, 2), on its measured 6.5-6.7 s fill (about 41-42 Mbit/s), gives ×1.27-1.40.
  The plan's 114-197 ms gives ×1.26-1.45. Both are **derived**, assuming the window survives a gap far shorter than an RTO.
  Against these, the plan writes ×1.05-1.30. Re-derive the band before the protocol is fixed.
* **m2. K = 1's frame-0 prediction (×0.85-1.00) names no baseline.** If it is of W, it is C2f's measured ×0.85-0.88 again.
  If it is of C2f, the band should centre on 1. Name it.
* **m3. The WS arm's client is cited as `client/viewer/check.mjs`.** That runs the viewer page, decode and draw included,
  while §8.1's harness reads at the delivery boundary with no decode. TCP-WAYS-BUILD should drive
  `client/transport/ts/ws-session.ts` in `lab/net-client/h3.mjs`'s page, so WS is read where W is.
* **m4. The datagram ruling quotes only "unreliable".** The stronger sourced reason is RFC 9221 §5.4: "DATAGRAM frames
  employ the QUIC connection's congestion controller." So datagrams give no rate a stream lacks; add the quote. The ruling
  holds without it.
* **m5. Four variations are named in §8.2 but are not in the plan's table:**
  * `WebSocketStream` (Chrome 124 only). Read backpressure changes nothing on the wire while the harness reads at once:
    **theory**, not yet written.
  * The WebSocket over HTTP/2 or HTTP/3 (RFC 8441, 9220). Chromium's use is **unconfirmed**, and whether nginx serves
    extended CONNECT was not read.
  * Server-sent events and WebRTC media tracks. Both are ruled out in §8.2's *Left out*, but the plan does not point there.

  One line each in the plan's table, or a pointer to *Left out*.
* **m6. The DBT whole-file ruling overstates C2r.** It reads "C2r, a tie with W in both runs". Measured: "not decided
  (run 1), tie (run 2)" (`h3-fetch.md` line 50). The fill ran "at about 41-42 Mbit/s", not "about the cap". Correct both
  in place. The ruling holds: neither changes the shape.
* **m7. G reuses `claude/transport-arms:lab/transport-arms/fetch-session.ts`.** That is the carrier whose abort "never
  took effect" on the relay, a suspected build defect left unresolved (`stacks.md` §6.3). A G build must find and fix it,
  or write a new carrier.
* **m8. S-abort needs a test that the abort takes effect.** The relay's fill-shaped arm never aborted (§6.3, above). So
  H3-ASK-FILL-BUILD tests that frame 40 lands before the aborted fill's frame 15, kills a mutant that skips the abort, and
  voids any check where the fill's frames keep arriving after the abort.

**Note** (outside this row): §8.1's C2a rationale, "W restarts from 12 000 B", contradicts the record that `cubic-restart`
keeps its window through a silence (`stacks.md` §5.0, from `transport-conclusions.md` §3). The plan's own TCP C2a
predictions follow the record (TCP restarts after an RTO; W keeps its window) and are sound. C2a's measured ×0.91 and
×0.97 fit the record better than §8.1's line.
## Result
1. **No blocker.** Every "ruled out" holds. Each quote was checked word for word against its source: RFC 9221's abstract and
   §5.4, RFC 8831 §6.6, RFC 9218 §10, [T10] and §6's QUIC-FEC line. Every derived egress and message count reproduces. All
   ten ways of the survey are placed, and the order is defensible.
2. **M1**: item 1's K and g variations have no same-round reference. C2f (K = 16) and a clean W fill must join their
   rounds, about 5.2 GB a run (**derived**).
3. **Minors**: m1, K = 1's fill band is below its own mechanism (×1.27-1.40 derived, against ×1.05-1.30 written). m2, a
   prediction names no baseline. m3, WS should be read through `ws-session.ts` in the harness, not `check.mjs`'s decoding
   page. m4, quote RFC 9221 §5.4's congestion-control line. m5, four variations from §8.2's text are missing from the plan's
   table. m6, C2r was "not decided" in run 1, not a tie, and ran at 41-42 Mbit/s. m7, G's carrier is the one whose abort
   never took effect. m8, S-abort needs a test that its abort takes effect. Note: §8.1's line "W restarts from 12 000 B"
   contradicts the record.
4. **Queued**: the plan's first group, eight rows in `docs/queue-2026-12-09.md` from 12-10 18:30, with M1, m1-m3, m6 and m8
   in the briefs. m4, m5 and m7 are left for the plan's next edit and for G's row.
5. **Fixtures and limits**: this is a desk review, and nothing was built, timed or run. The measured numbers quoted are
   H3-HOST-RUN's: two runs from Azure eastus2 and eastus3 runners (4 vCPU, Chromium 141), RTT 117-178 ms, against the lab
   host (2 vCPU, a ceiling of about 53 Mbit/s); and the relay's (`stacks.md` §6: one 4-core container, ≤ 90 Mbit). Nothing
   here is claimed past either.

**For the owner, in plain words**: the plan to try every way a browser can receive our images holds up. The three ways it
rules out are ruled out for the reasons its sources give, and I checked each quote against the original. QUIC datagrams
carry no rate that our streams lack, because they share the same congestion control. DBT's whole file in one download has
the same shape as a test we already ran. Media over QUIC runs on top of the same WebTransport wire. One thing needed fixing
before anything runs. The plan wanted to compare "one frame at a time" and "four at a time" against a result from an
earlier day. That kind of before/after has misled us here before. So the queued build now measures them side by side in
the same rounds, which costs about 4 more minutes of host time a run. The other fixes are small: one predicted range was
too optimistic for its own arithmetic, and the WebSocket must be read the same way as our transport, not through the full
viewer page. The two first experiments are now queued. The first is a jump while a download is running. The second is the
two TCP fallbacks. Each has a build, a review, a run and a review of the run. Nothing is for you to decide now.
