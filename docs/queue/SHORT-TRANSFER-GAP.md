state: done
started: 2026-12-22 00:23 UTC
heartbeat: 2026-12-22 00:51 UTC
by: jdA3hD1p
outputs: claude/short-transfer-gap 3f531a58c, draft PR 610 into claude/release-v0

## Resume

2026-12-22 00:50 UTC: 01:35 UTC: results pushed 3f531a58c. Next: gate (--quick --no-browser), draft PR into claude/release-v0, done.
2026-12-22 00:49 UTC: 01:22 UTC: stage 3 pushed 72767ad9e: WIP (IW 19200, unpaced) ties S (S/WIP +1.1 %), WI -9.9 %, WP -4.8 %. Next: results into the page, design.md line, docs/lines/transport.md, draft PR, done.
2026-12-22 00:45 UTC: 01:12 UTC: stage 2 pushed aa9aa499f: WP/W-1 -4.8 % (pacing: part, not the cause), S/WP -13.6 %, WB (bbr) beats S by 39 %. Next: the traced pass (cc trace, net log) to find what remains; then the result in the page.
2026-12-22 00:40 UTC: 00:57 UTC: stage 1 pushed 3905539eb: S/W-1 -17.9 % [-18.0,-17.7], A/A +0.2 % [-0.2,+0.4]. Next: stage 2 (W, S, WP, WB; 17 rounds), arms on 4433/4436/4437 per the page.
2026-12-22 00:36 UTC: 00:50 UTC: protocol page pushed at 6d2538a4a (docs/transport/evidence/short-transfers-against-http3.md) before any counted run. Next: stage 1 (W, W', S; 17 rounds) once lab/short-transfer-gap/build.sh's lab build is up; rig in /tmp/claude-0/rig (lost with the container: rebuild per the page's Rig).
2026-12-22 00:33 UTC: 00:36 UTC: rig up in netns 'lab' (no netem in this kernel: lab/scripts/link_impair.py relay, 60 ms each way, 50 Mbit, 500-pkt queue; nginx 1.29.8 built from nginx.org with http_v3; series-server release lab-levers,telemetry); harness lab/short-transfer-gap/ pushed. Pilot (n=2, not counted) shows W 787 ms vs S 647 ms. Next: protocol page docs/transport/evidence/short-transfers-against-http3.md pushed before counted runs.
2026-12-22 00:25 UTC: 00:35 UTC: claimed; branch claude/short-transfer-gap from claude/release-v0 aa8e4958e (local, not pushed yet). Next: tools (iproute2, nginx 1.29.8 built with http_v3 from nginx.org, since no docker daemon), the server's lab build, then the page pushed before any counted run.
2026-12-22 00:23 UTC: claimed. Next: the brief.

## Result

1. **Gap reproduced** on a namespace rig (link_impair.py relay, 120 ms, 50 Mbit/s, 500-pkt queue, no netem in this kernel; nginx 1.29.8 http_v3; headless Chromium; 467 kB AV1 usb_cine-q8-g8, lossy-sourced): S/W-1 -17.9 % [-18.0,-17.7], A/A +0.2 % (measured, 16 rounds a stage, interleaved; protocol pushed 6d2538a4a before any counted run, stage-3 addendum 64db478f5 before its run).
2. **Cause, measured on this rig**: first flight 10 kB (W, 12 000 B window) against nginx's 16 kB, so 6 doubling round trips against 5 (net log); IW 19 200 B alone -9.9 %; quinn's pacer alone -4.8 % (prediction -20..-8 % refuted); both together 1.1 % ahead of nginx. Slow-start exit ruled out (no congestion event, relay 0 drops); client ACKs alike (77 vs 81-85 a transfer).
3. Informs: bbr (quinn's 240 kB start, source read) beats nginx by 39 %; W's frame 0 at 511 vs S's 245 ms, every frame's first packet sent round-robin before frame 0 ends (measured; cause theory: priority set after wtransport queues the stream header).
4. Instrument: a first stage 2 ran with the pacing patch silently unapplied (git apply in a work tree); kept, read as W twice; build.sh now checks; stage 2 rerun.
5. Not shown: the real path's cause (theory consistent), nginx's 16 kB from its own window vs the page-warmed connection (no cold S arm), other sizes/loss. Host: load 0.3-0.5 of 4 cores; nothing above 50 Mbit/s.
6. Gate: stops at prerequisites here (no WASM pkg; not installed by rule), log docs/queue/SHORT-TRANSFER-GAP/gate.log; check_links (3 pre-existing), personal paths, comment budget ran. No server code changed.

**For the owner, in plain words**: our server is a round trip slower than nginx on half a megabyte because it starts by sending 10 kB where nginx sends 16 kB. Both then double every round trip, so we need six round trips where nginx needs five, and our even pacing adds about 40 ms. With a 19 200-byte start and no pacing we were 1 % faster than nginx. These are settings, not the protocol. Changing them is your call: T2, the initial window, and pacing, which may protect shallow buffers (theory, not tested here). Under bbr, the current default, we already beat nginx by 39 %.
