state: started
started: 2026-12-21 20:12 UTC
heartbeat: 2026-12-21 20:17 UTC
by: qUppmtvh
outputs: claude/candidate-discovery (not pushed yet)

## Plan

Decided by the brief: a survey, no measurement, no recommendation of one; eliminate only on a sourced hard constraint.
1. Read the design's Open §1 and `evidence/migrating-client.md` §1-§2 for A-D and what they already eliminated.
2. Families, each from official sources fetched today and quoted verbatim: app shells (plain Android WebView, WKWebView,
   Tauri, Capacitor, React Native/Flutter WebView hosts) with each one's native transport; multipath QUIC (check the RFC
   number named) and MPTCP (Android, iOS `multipathServiceType`, Linux server); resumption (0-RTT, tickets, a standby
   connection on the other network); a relay or edge near the reader; the OS's handover services (Android
   `ConnectivityManager`/Wi-Fi-cellular, iOS Wi-Fi Assist, `NWPath`); anything else (application-level resume, prefetch
   buffering ahead of the switch).
3. Per family: phone needs, server needs, platforms, cost (theory, labelled), what it keeps of the client; survives or
   eliminated with the constraint quoted.
4. The premise: "the reader does not notice" vs "the connection migrates": evidence both ways (the measured 1.6-2.7 s
   wait, buffer depth, what a reader sees).
5. Write `docs/native/evidence/candidate-discovery.md` on `claude/candidate-discovery` from `claude/release-v0`, a pointer
   in `docs/lines/native.md`; draft PR into `claude/release-v0`, not merged. Checked by: every quote's URL and fetch date.

## Resume

2026-12-21 20:17 UTC: 20:58 UTC: sources fetched (scratch); branch claude/candidate-discovery made from origin/claude/release-v0 aa8e4958e. Next: write docs/native/evidence/candidate-discovery.md, push, line doc, draft PR into claude/release-v0.
2026-12-21 20:14 UTC: 20:35 UTC: plan pushed; sources being fetched (RFC 10069, 8684, 9000, 9001, Apple MPTCP, GKI defconfig). Next: shells, WebRTC, OS services, then write docs/native/evidence/candidate-discovery.md on claude/candidate-discovery from origin/claude/release-v0.
2026-12-21 20:12 UTC: claimed. Next: the brief.

## Result
