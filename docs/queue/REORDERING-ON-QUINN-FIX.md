state: done
started: 2026-12-26 05:16 UTC
heartbeat: 2026-12-26 05:36 UTC
by: 5egfwqXg
outputs: claude/reordering-on-quinn, 7b68ddb2f, PR 960

## Resume

2026-12-26 05:20 UTC: 2026-12-26 05:50 UTC: 7b68ddb2f pushed (line doc 12 283 B merged on release-v0). gate --quick stops at prerequisites (no WASM pkg in container). Waiting on CI for 7b68ddb2f on PR 960, then done.
2026-12-26 05:18 UTC: 2026-12-26 05:40 UTC: page, design.md line, line doc corrected at 691ffc2a8. Next: size check merged on release-v0, gate --quick, CI on PR 960, done.
2026-12-26 05:17 UTC: 2026-12-26 05:30 UTC: pushed end_rtt.py and 2026-12-26/end_rtt.txt on claude/reordering-on-quinn. Next: correct §7/§8/§9 in place (B1, B2, m1), design.md line (m2), docs/lines/transport.md; gate --quick; size check merged on release-v0.
2026-12-26 05:16 UTC: claimed. Next: the brief.

## Result

Corrected in place on `claude/reordering-on-quinn` (837b519c7, 691ffc2a8, 7b68ddb2f), PR 960, from the committed rows only, no rerun.
B1: §8, §9, design.md's line and the transport line doc now give BBR's ±2 ms bytes: 1.16 sent for each needed (1.15–1.19, 7/7), 1.01 under p12, fill unchanged (1.01×); §7 P3 reads "holds at ±2 ms on time".
B2: §7 gains the pre-registered end smoothed RTT for all 24 arms, by `end_rtt.py` (committed) from rows.tsv, with each raised arm paired against its stock in the same round. Measured: BBR raised arms end +47 / +40 ms (r2, 7/7) and +58 / +25 ms (r10, 7/7 and 6/7), none on j0 or loss1; Cubic unchanged but two r2 rounds of seven (+54 to +63). §8 names it as the raised threshold's cost; queue held or a sampling effect is stated as not attributed. One correction to the review: BBR p12t5/4 r10's range (81–148) overlaps stock's (69–88), so the page quotes paired differences, not "no overlap".
m1: P4 "within 3.5 %" (cubic p12 loss1 −3.4 %). m2: design.md names Cubic for the time threshold's declaring.
Every new number recomputed from rows.tsv (sent ratios match §7's table). Line doc 12 283 bytes on the tree merged onto `claude/release-v0`.
Gate: `scripts/gate.sh --quick` stops at prerequisites in this container (no WASM pkg built); CI on 7b68ddb2f green (gate product, native, lab, deploy, gate-passed).
Fixtures unchanged: the lab relay, 80 ms, 20 Mbit/s, 1 500-packet queue, uniform per-packet jitter, one 40 × 64 KB warm fill, the rig's client.
For the owner: the verdict still says leave the thresholds as they are for now. Two things it had left out are now in it. At light reordering BBR wastes 16 % more data, and the raised threshold removes that waste. The raised threshold also has a price on reordering links: each session ends with a 25 to 60 ms longer round trip, and these runs can't tell why.
