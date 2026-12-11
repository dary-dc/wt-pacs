state: done
started: 2026-12-11 17:10 UTC
heartbeat: 2026-12-11 17:14 UTC
by: V8SBXRrz
outputs: this file; claude/link-ceiling 4e96931ed (docs/lines/transport.md); docs/queue/FILL-GAP-SPLIT-REVIEW/ (recompute.py, recompute-out.txt); FILL-GAP-SPLIT-FIX and -FIX-REVIEW appended to docs/queue-2026-12-09.md
## Resume
2026-12-11 17:14 UTC: done. Nothing to resume; the fix is FILL-GAP-SPLIT-FIX. No gate run: nothing here touches product code (a status file, a script under docs/queue/, one line in docs/lines/transport.md).
2026-12-11 17:14 UTC: review written (§Findings), fix rows appended. Next: the transport line on claude/link-ceiling, then done and DONE.log.
2026-12-11 17:10 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; the rows above it wait on running or blocked rows; needs met: FILL-GAP-SPLIT done 17:09, by gBvRFm12, not this session).

## What was checked, and how

Against `claude/link-ceiling` `c0c29e391` (§7 of `docs/transport/link-ceiling.md`) and `5dfb44924` (`lab/link-ceiling/fill_gap.py`).
`recompute.py` here is my own, written before reading the page's numbers past its table, importing neither `fill_gap.py` nor `floor.py`.

* **The medians and round trips**: each against `docs/transport/evidence/h3-fetch.md` (`claude/tcp-ways`): line 50 (W 6 757 / 6 668,
  S 6 525 / 6 603), lines 22-25 (TCP connect 128-178, 117-156 ms), line 191 (H2 6 587 / 6 051, WS 6 764 / 6 384), lines 176-180
  (188-198, 146-180 ms). All equal (**measured**, as quoted).
* **The link floors** (RTT + 34 277 351 B at 53 Mbit/s): 5 302, 5 291, 5 362, 5 320 ms. Equal (**derived**).
* **Part 1, headers**: 133-202 ms for 30-45 B of QUIC overhead in each 1 200 B datagram the cap counts; the page's 183 (40 B) is
  inside, its 93-114 (1 452 B datagrams) a case it labels not read. Agrees (**theory**).
* **Part 2, slow start from 12 000 B**: 658 ms (run 1), 584 (run 2) by my doubling count; the page's 658-662 and 585. Agrees (**theory**).
* **The model**: `fill_gap.py` reproduces `fill-gap-1211.txt` byte for byte; `fill_gap_test.py` 4 pass; three of its five
  mutants re-run here (slow start's `+= delivered` to `+= 0`, the 0.7 cut removed, repair to 0): 2, 1, 1 failures, as stated.
* **Sources, each read verbatim**: quinn-proto 0.11.19 (crates.io; the release's Cargo.lock names 0.11.19) `cubic.rs` lines 12, 80,
  113; `pacing.rs` 7, 12; `config/transport.rs` 718 ("Defaults to 1452"); `bbr/mod.rs` 217 (`from_secs(10)`), 246, 638 (2.885).
  nginx 1.29.8 `ngx_event_quic_ack.c` 24, 396-397, 520; `ngx_event_quic.c` 315-317; `ngx_event_quic.h` 41; no pacer in
  `src/event/quic/`. quiche main `quic_constants.h` 151, 307, 311; `quic_received_packet_manager.cc` `GetMaxAckDelay`.
  All quoted correctly.

## Findings

**B1 (blocker): "nothing is left unexplained" holds by construction, and the page's own model disagrees.** Part 3 is sized as the
measured gap less the round trip and parts 1 and 2, so part 7 is zero by definition, not a finding. The one independent reading,
the model, leaves **22-531 ms (run 1) and 123-600 ms (run 2) of W unexplained** at the queue depths the page says fit (0.25-1
BDP; `recompute-out.txt`, from `fill-gap-1211.txt`). And at those depths the model puts part 3 in the exit's repair, with
**0-226 ms below the cap**; the ~1 s below the cap that the plain words describe ("backs off by 30 % and climbs back slowly, so it
averages about 90 %") is the model's no-queue case, which the page itself rules out (7 099-7 485 ms, slower than every run). So
"Two readings agree" (§7, part 3) and "Nothing is left unexplained" (§For the owner) are not supported, and `docs/lines/transport.md`
repeats the second. What stands: the residual is ~0.9 of the cap, as HOST-CEILING's one TCP flow (an analogy, **derived**).

**M1 (major): TCP-WAYS-RUN's own W medians are left out.** `h3-fetch.md` line 191 gives W 6 979 / 6 717 ms on the same path
(run 1 ×1.30, the largest W gap on the ledger). By the page's own method their residual is **338-407 and 412-481 ms** (rate
0.94 and 0.93 of the goodput cap), not ~0.6-0.7 s. Over four W runs part 3 is ~0.34-0.67 s, ~6-10 % of the fill, not "~10 %".

**m1**: nginx cuts to 0.7 × bytes in flight, not × window (`ngx_event_quic_ack.c` 909: "`cg->ssthresh = cg->in_flight *
NGX_QUIC_CUBIC_BETA / 10;`"); "its parts are W's, by its source" holds for the factor, not the base.
**m2**: the model's part 3 is 98-592 ms at 0.25-1 BDP (`fill-gap-1211.txt`, exit repair + below), printed "100-620".
**m3**: W's "46.7-47.4 Mbit/s" is a rate over a time with the headers taken out, set beside TCP's 46.85, a goodput with its headers
in. Kept on the same footing (headers left in) W's is 45.9-46.0; the ~0.9 ratio holds either way.
**m4**: the TCP fills do not show "Linux alike": after a 12 000 B-or-larger start their remaining rate is 0.98-1.05 of the cap
(`recompute-out.txt`), so either their windows were open (the page says so of H2 run 2) or they ran nearer the cap than W. Not decided
by the rows; the sentence "W's and Linux's alike" should say it rests on HOST-CEILING's flow alone.

Not found wrong: the floors, the medians, parts 1, 2, 4, 5, 6, the sources, the before/after-`bbr` section's quotes, the
"what would decide it" (C2r, `bbr` against `cubic-restart`, `stats` on).

## Result

1. **B1, blocker**: §7's "nothing is left unexplained" is true by construction: part 3 is the measured gap less the round trip
   and parts 1 and 2. The page's own model, at the queue depths it says fit, leaves 22-600 ms of W unexplained and puts part 3
   in the exit's repair, not in time below the cap, so the plain words' mechanism is the model's ruled-out no-queue case.
2. **M1**: TCP-WAYS-RUN's W fills (6 979 / 6 717 ms) are left out; with them part 3 is ~0.34-0.67 s (6-10 %), not ~0.6-0.7 s.
3. Minors m1-m4 (nginx cuts on bytes in flight; 98-592 not 100-620; W's rate and TCP's on different footings; the TCP fills
   do not show "Linux alike"). Floors, medians, parts 1, 2, 4-6 and every quoted source checked and right; the model reproduces.
4. Fix row FILL-GAP-SPLIT-FIX and its review appended to docs/queue-2026-12-09.md.

Fixtures and limits: `dbts_b1` frames 0-15 (34 277 351 B, one range); H3-HOST-RUN's two runs (Azure eastus3, eastus2, 16 rounds)
and TCP-WAYS-RUN's two (AWS us-west-2, Azure eastus), GitHub-hosted 4-vCPU runners, headless Chromium 141; the lab host's path
~53 Mbit/s (HOST-CEILING, four runs, 12-09), nothing claimed past it; nothing run here, every number theory or derived from those rows.

**For the owner, in plain words.** The split says the 34 MB download's ~1.4 s over its floor is packet labels (~0.15 s), the
cautious start (~0.6 s) and "running below the limit" (~0.6 s), with nothing left over. The first two check out. The third is
simply what remains after subtracting the first two, so "nothing left over" is automatic, not shown. The page's own simulation,
on the queue sizes that match the runs, explains 0.0-0.6 s less than was measured and says the time goes to repairing the packets
lost when the start overshoots, not to running slow afterwards. Two more runs of ours on the same link, left out of the page, put
that third part at 0.35-0.5 s. So the lever is real but smaller and less certain than stated: 6-10 % of a whole-series download,
cause not yet pinned. The decision it points to is unchanged: one run of today's release (BBR) against the old one on this link,
with the server's counters on, measures it instead of inferring it.
