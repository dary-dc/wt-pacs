# TRANSPORT-HOST-PROGRAM-REVIEW

state: done
started: 2026-12-09 05:16 UTC
heartbeat: 2026-12-09 05:19 UTC
by: sgNyrtqr
outputs: this file; TRANSPORT-HOST-PROGRAM-FIX and -FIX-REVIEW appended to docs/queue-2026-12-09.md after this row, and HOST-ASK-QUEUE made to wait on the re-review. No product branch, no PR, nothing merged, nothing run against the host.
## Resume
2026-12-09 05:16 UTC: claimed.
2026-12-09 05:19 UTC: done. Read blind: docs/queue/TRANSPORT-HOST-PROGRAM.md (by PPuPKFme, not this session) against its sources at origin 05:16-05:35 UTC:
claude/release-v0 (docs/lines/transport.md §Open; server/src/main.rs, transport/tuning.rs, stream_mode.rs, lab_levers.rs,
server/Cargo.toml, deploy/Containerfile, .github/workflows/image.yml, client/transport/downloader.js); claude/host-ceiling
(docs/transport/evidence/host-ceiling.md); claude/host-server-stats (image.yml, deploy/Containerfile); claude/cell-profiles
(docs/transport/link-profiles.md §4); the ledger's IW-REAL-RTT, -REVIEW, -FIX, TRANSPORT-HOST-RESULTS; RFC 5681 and RFC 9002 (rfc-editor.org, read 12-09).

## Findings

**B1 (blocker): rank 2's two challenger arms are not in any image the host can run.** *Read*: `server/src/transport/stream_mode.rs`
on claude/release-v0: "/// Lab only, a `lab-levers` build's: per-frame, every ask's stream ranked above every fill stream." over
`#[cfg(feature = "lab-levers")] PerFrameAsksFirst`; `lab_levers.rs`: "//! Levers a deployment never pulls, compiled only under
`lab-levers`." and it holds `send_window_follows_cwnd` (also `conflicts_with = "root"`). `deploy/Containerfile` builds
`cargo build --release --locked -p series-server` with no feature; claude/host-server-stats's `-stats` tag adds only
`SERVER_FEATURES=telemetry`. The program reads the arms as "server flags ... two are per-series flags refused under --root" and
HOST-ARMS's brief covers --root but not the compile feature, so HOST-ASK-QUEUE as queued could run P alone: its 120 host minutes,
its rank and its rule rest on arms R and W that do not exist on the host. Fix (small): build the lab-only `-stats` tag with
`telemetry lab-levers` (the product's tag unchanged), carried by HOST-ARMS; W still needs the --root question HOST-ARMS already owns.
The other ranks' arms are in the default build (*read*: tuning.rs `--initial-window-bytes`, `--congestion` with `bbr`, `cubic-restart`).

**M1 (major): no rule has a noise floor.** Rank 1 adopts a product default on "median lower by at least 2 %", rank 2 on "jump median
lower", rank 3 on "2 % or more in 2 runs", with no A/A block and no interval, on a path whose RTT at rest spans 113.65-160.9 ms medians and
p95 up to 203 ms (*measured*, host-ceiling.md). IW-REAL-RTT used paired medians with bootstrap 95 % intervals; Amendment 23 asks each
adoption to state its evidence's quality (A/A or not). The measuring rows may tighten their rule; the program should say how
(an A/A block, or the paired interval excluding 0 beside each threshold), since rank 1 is adopt-without-the-owner.

**m1: rank 1 quotes a withdrawn number and leaves out a standing cost.** "+22 % in one `lte-trace` cell" was withdrawn
(IW-REAL-RTT-REVIEW B1: "the `lte-trace` push cost is the trace's phase, not the window"; corrected by IW-REAL-RTT-FIX). The cost that
stands, "+12 to +25 % on a 250 KB ask behind a 10-packet queue" (*measured*, relay; transport.md T2), is the shallow-queue case, which the
program's own rank 3 theory predicts for this path (a policer "drops without a standing queue"). The prediction should name it as a
possible outcome; the rule's no-regression clause already guards it.

**m2: the slow-start source is TCP's.** The quote is verbatim RFC 5681 §3.1 (checked), but the server speaks QUIC; RFC 9002 §7.3.1 is the
source: "While a sender is in slow start, the congestion window increases by the number of bytes acknowledged when each acknowledgment
is processed." The derivation (about 1.7 round trips) holds either way.

**m3: rank 3 has a rule for one outcome only.** "BBR costs on a clean real path" is defined; the LTE-profile form has a prediction
(0.3-0.8x) but no rule, and neither outcome moves a default this week (T1 needs the phone, as the row says). Give the profile form a rule
or label it a reading.

**m4: an outage on the whole egress also cuts the host's own control path.** Rank 4's `loss 100%` for up to 300 s on the host's egress
also stops the runner's git fetch and push over SSH and any coordinator SSH. HOST-LINK-PROFILE's removal guarantee recovers it; the
protocol should either match the product's ports only or say the control path is cut and that results are pushed after removal.

**n1**: the frame says RTT at rest 114-161 ms (HOST-CEILING) but the derivations use 114-197 ms (TRANSPORT-HOST-RESULTS's checks); name
the source each time. **n2**: PR 473's fill is quoted x1.06-1.10 here and x1.06-1.12 in transport.md (the 6 MiB cells).

**Holds** (*checked*): every rank states the decision it feeds, a labelled theory, a prediction and a rule before any row; the
arithmetic (log2 3.2 = 1.68; 6 MiB at 40 Mbit/s = 1.26 s; 53 Mbit/s x 160 ms / 8 = 1.06 MB; 60+120+90+60 = 330 host minutes) is right;
330 minutes fit the about 48 h between the tools' gather and 12-11 18:00 with one measuring row at a time; the re-dial fix rank 4 tests is in
claude/release-v0 (downloader.js `dialMs: 5000`, the doubling deadline); "never claims" is stated per rank; ranks 5-8 are named for
later with why.

## Result
1. **One blocker, B1**: HOST-ASK-QUEUE's arms R and W are compiled only under `lab-levers`, which no image carries; fixed by one build
   variant (the lab-only `-stats` tag with `telemetry lab-levers`). TRANSPORT-HOST-PROGRAM-FIX and its review appended; HOST-ASK-QUEUE now
   waits on the re-review. Ranks 1, 3, 4 are unaffected and may proceed.
2. **M1**: rules without a noise floor, on a rule that changes a default without the owner; **m1-m4, n1-n2** as above.
3. The ranking itself, the host time and the "never claims" hold.
4. **Fixtures and limits**: a reading only, of the branches and files named in the Resume at 12-09 05:16-05:35 UTC; nothing built or run,
   nothing against the host; the RFCs read on rfc-editor.org.

**For the owner, in plain words**: the plan for the lab host is sound: four questions, each with a written guess and a deciding rule
before any measurement, and they fit in the host time to Friday. One gap stops the second question as written: two of the three server
behaviours it compares (a jump on its own ranked stream, and a send window that follows the congestion window) are lab switches that the
server image on the host is built without, so that test could only run today's behaviour. The fix is to build the host's lab image with
those switches too, which the next row does; the product's image stays as it is. Separately, the deciding rules should say how they tell a
real 2 % difference from the internet's normal wobble, since the first one may change a default without asking you. Nothing to decide.
