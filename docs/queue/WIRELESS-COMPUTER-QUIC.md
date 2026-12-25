state: started
started: 2026-12-25 16:43 UTC
heartbeat: 2026-12-25 16:52 UTC
by: nL4jBaYW
outputs: claude/wireless-computer-quic 048c515a2

## Plan

Decided: whether a named mechanism gives a native QUIC client on a computer on Wi-Fi a gain a browser's cannot have, above the 5 % bar (then a cell, written as a row), or none (the browser's QUIC has what matters; no native part on computers).
1. QUIC against TCP on wireless, any client: read `exact-frames-under-loss.md`, `stacks.md`, `transport-by-link.md`, `tcp-controllers.md`, `congestion-controller.md`; one table by link form and metric, controller held alike, scope of each.
2. Native against browser QUIC: split receiver-decided (flow-control windows, ACK frequency, receive offload, socket buffers, process and thread hops, packet size) from sender-decided (loss recovery, pacing: our server, same for both).
3. For each receiver knob: Chromium's value at a named tag, quoted from source; what a native client could set; arithmetic at 100/300/1000 Mbit/s and 5–40 ms (window/BDP, ACK cost, per-packet CPU).
4. What a Wi-Fi laptop meets: roam, sleep/wake, dock cable, VPN; which change the address, frequency from a published source or "not found".
5. Start from `native-window-against-browser.md`; say what it covers and what not.
Simplest first: if arithmetic shows every receiver knob below the bar at these rates, verdict "none"; a knob above it gets a cell row appended. No run.
Checked by: every Chromium value quoted at its tag; each number marked theory/derived/measured.

## Resume

2026-12-25 16:52 UTC: 17:55 UTC: page pushed at 048c515a2 on claude/wireless-computer-quic. Next: gate --quick, the queued cell row in the queue file, draft PR, done.
2026-12-25 16:50 UTC: 17:35 UTC: sources read (Chromium 158.0.8127.88, QUICHE 132bfd90, quinn-proto 0.11.19, quinn-udp 0.5.16; pages on file). Next: write docs/native/evidence/native-quic-on-wifi.md on claude/wireless-computer-quic, push, draft PR into claude/release-v0.
2026-12-25 16:43 UTC: claimed. Next: the brief.

## Result
