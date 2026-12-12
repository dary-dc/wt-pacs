state: done
started: 2026-12-12 14:06 UTC
heartbeat: 2026-12-12 14:40 UTC
by: 4Ab8wXbK
outputs: claude/policer-cause f7097bac4 (from claude/release-v0 ec48c80dd); claude/policer-cause-doc 942938e89 (from claude/h2-arm-build 12c6a0093)
## Resume
2026-12-12 14:40 UTC: **done.** Gate `--quick` green on claude/policer-cause f7097bac4 (760 s; skips: ingest build, pydicom, the decoders'
rebuild and absence checks). Nothing to resume. No PR: no PR tool in this session; the review reads both branches.
2026-12-12 14:21 UTC: step 1 read (0482043e9): **not reproduced** for either arm (P POL10 / SH10: AB x1.55, R x1.12; x4 asked), so by the rule
no intervention runs. The dated section on claude/policer-cause-doc 942938e89 (h3-fetch.md, from claude/h2-arm-build, which
is not in claude/release-v0), the transport line on claude/policer-cause 26b1c191e. Gate --quick running on claude/policer-cause.
Next: the gate's verdict, then done.
2026-12-12 14:17 UTC: rule amendment 1 (2fbddcc81, before any row): the measure is cell P (frame 0 shown; the 23.2 MB fill is too long under a
collapse), 7 rounds. Rig built (server sha256 a9211b99..., banners in lab/policer-cause/banners-1212.txt). Smoke visit: POL10
policed 1 581 packets, SH10 none; one MTU black hole in the POL10 session. **Step 1 running**: AB,R x POL10,SH10 x P, 7 rounds,
OUT=/home/user/pc/lab/policer-cause/rows-step1.jsonl (run from /home/user/rs/client with run.mjs and link_impair.py copied into
its lab/). Read with `python3 -I lab/policer-cause/read.py lab/policer-cause/rows-step1.jsonl`.
2026-12-12 14:13 UTC: pushed claude/policer-cause 3bf4a786b (the relay's token-bucket policer `--police-kbit/--police-burst`, server->client,
lab/policer-cause/policer_test.py, six mutants killed) and 7ca57b7fd (lab/policer-cause/rule.md: theory quoted from quinn-proto
0.11.19, nginx 1.29.8, tc-tbf(8), RFC 9002; candidates C1-C6; **the rule, committed before any row**; run.mjs; stats.patch).
Rig building: `R=/home/user/rs A=ec48c80dd bash lab/policer-cause/build-rig.sh` (log in /home/user/rs/build.log), then
`cd /home/user/rs/srv && git apply /home/user/pc/lab/policer-cause/stats.patch && CARGO_TARGET_DIR=/home/user/rs/tgt cargo build
--release -p series-server --features lab-levers,telemetry,lab-classify`. Next: step 1 (rule.md), from /home/user/rs/client:
`BIN=/home/user/rs/tgt/release/series-server TREE=/home/user/rs/client DIR=/home/user/rs/demo-series FORMS=POL10,SH10 CELLS=F
ARMS=AB,R RUNS=5 OUT=/home/user/pc/lab/policer-cause/rows-step1.jsonl DROPS=/home/user/pc/lab/policer-cause/drops NODE_PATH=$(npm
root -g) taskset -c 0-2 node /home/user/pc/lab/policer-cause/run.mjs` (run.mjs imports ../ranked-deep-cause from its own tree: copy
it into the client tree's lab/policer-cause first). A resume adds FIRST=<next round> and appends to the same OUT.
2026-12-12 14:06 UTC: claimed. Next: read H2-ARM-EXT's section in docs/transport/evidence/h3-fetch.md and BBR-HOST-THREE's policer rows, the
relay (lab/scripts/link_impair.py), then the theory with quoted sources and the rule, committed before any row.
## Result
**Done: not reproduced on the lab relay; the cause is not found** (`claude/policer-cause` `f7097bac4`; section `claude/policer-cause-doc`
`942938e89`, `docs/transport/evidence/h3-fetch.md` §The policer's cause on the lab relay).
1. **Built**: tbf's token bucket in `lab/scripts/link_impair.py` (`--police-kbit`, `--police-burst`, server to client), its test with six
   mutants killed (`3bf4a786b`); the reader and its test, four mutants killed; path stats patch (black holes, blocked frames).
2. **Rule** (`7ca57b7fd`, amendment 1 `2fbddcc81`, both before any row): theory quoted from quinn-proto 0.11.19, nginx 1.29.8, tc-tbf(8),
   RFC 9002; candidates C1-C6; reproduced if P under `POL10` is at least x4 P under `SH10` with no overlap.
3. **Step 1 (measured, 7 rounds, interleaved)**: frame 0 (467 835 B) `POL10` / `SH10` medians: AB `bbr` 1 580 / 1 018 ms (x1.55), R
   `cubic-restart` 1 533 / 1 370 ms (x1.12): **not reproduced** for either arm, so no intervention ran and no candidate is decided.
4. **Readings (measured, on visits that were not slow, so refuting nothing for the host)**: BBR lost 58 % to the bucket, Cubic 20 %; 0
   persistent congestion, 0 black holes, 0 blocked frames, 0 ACK gaps over 1 s in 14 policed visits. *Corrected 12-12 (POLICER-CAUSE-FIX,
   m1)*: Cubic's 20 % is no policer cost: the plain queue of `SH10` took 24 % (BBR 22 %).
5. *Corrected 12-12 (POLICER-CAUSE-FIX, closing POLICER-CAUSE-REVIEW's B1)*: **C7 leads**, missed by C1-C6: tbf's `limit 3kb` drops
   whole every GSO send of three or more datagrams whatever the bucket holds (Linux v6.18 `sch_tbf.c`, `sch_fifo.c`; measured on a veth
   only, `POLICER-CAUSE-REVIEW/tbf-gso-1212.txt`), and the release sends GSO by default; the relay, datagram by datagram, cannot show it.
   Rule amendment 2 `claude/policer-cause` `5201fcfd1`; section `claude/policer-cause-doc` `92df41c07`. The host check below gains the
   arm `--segmentation-offload false` against the default, with tc's counters (whose drops count sends, not datagrams: m2).
   **Proposed, not queued**: the host confirmation with the server's counters on (W alone through `policer-10`, its dial and first
   transfer timed, the bucket's state at each W check's start). The host has what the relay lacks: the bucket shared by every flow on
   its egress, netem's and tbf's queues, the host's UDP/GSO path, Chromium 141 across a real path.
6. **Fixtures and limits**: `dbts_b1-q8-g8` (frame 0 only timed), one 4-CPU container, loopback through a userspace relay on its own
   CPU, Chromium 158 headless, software decode, tbf's bucket modelled and not its queue; nothing on the lab host.

*For the owner, in plain words*: we copied the lab host's traffic policer into our laboratory link (a 10 Mbit/s limit that throws away
whatever comes faster once a small allowance is spent) and fetched one 467 kB picture through it fourteen times with the release's two
congestion methods, against the same speed delivered gently by a queue. On the lab host that size took 33 to 38 seconds with the older
method; here about one and a half seconds, only 10 to 55 percent slower than through the gentle queue. So the collapse did not come back
in the laboratory and we did not find its cause; the host adds something the copy leaves out (*corrected 12-12*: most
likely its limiter throwing away whole bundles of packets, which the copy never sees; POLICER-CAUSE-FIX). We did learn that BBR, the release's
method, throws away more than half of what it sends into such a policer (the older method about a fifth), and that the slow paths we
suspected never triggered. Nothing to decide now; the next step, if wanted, is the same test on the lab host with the counters on.
