state: done
started: 2026-12-21 20:12 UTC
heartbeat: 2026-12-21 20:20 UTC
by: qUppmtvh
outputs: claude/candidate-discovery 1e37f05de, PR 596 (draft into claude/release-v0)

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

Done 12-21: `docs/native/evidence/candidate-discovery.md` on `claude/candidate-discovery` 1e37f05de, draft PR 596 into
`claude/release-v0`, not merged; `docs/lines/native.md` §In flight points at it. Documents only, every quote fetched 12-21.
A-D are not the whole list. New survivors, no hard constraint against them: E frames held ahead deep enough to cover a
switch (k >= 4 at reading pace on the one S23, derived); F the rest of a half-received frame asked from its offset;
G iOS: the WebSocket path over Multipath TCP handover; H a WebRTC data channel with ICE restart (every browser, Safari
too). A gains hosts (Tauri 2, Rust in-process; a TWA with a native part); A and C gain a multipath QUIC backup path
(RFC 10069, published 11-2026) and a 0-RTT re-dial. Eliminated on sources: MPTCP on Android (not in GKI), 0-RTT for a
WebTransport session (webtrans-http3-17), a page holding a connection on another network (WebTransport IDL).
Fixtures: NC §5's one S23 rows (lab page, nothing held ahead), carried by arithmetic. Gate not run (docs only);
check_links: 3 unresolved, all pre-existing elsewhere.
Plain words: most of the measured 2-3 s wait is the phone switching, which no connection trick avoids; a reader with
the next pictures already held would not see it, and asking for just the rest of a half-downloaded picture gives what
migration gives, in any client.
Owner: adopt "the reader does not wait noticeably longer across a network change" as the requirement instead of "the
connection migrates"? Then the first run is a Wi-Fi-lost switch under the product's viewer, not the lab page.
