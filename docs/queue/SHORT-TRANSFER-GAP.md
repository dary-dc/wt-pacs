state: started
started: 2026-12-22 00:23 UTC
heartbeat: 2026-12-22 00:50 UTC
by: jdA3hD1p
outputs: claude/short-transfer-gap 3f531a58c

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
