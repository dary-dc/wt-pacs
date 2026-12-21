state: done
started: 2026-12-21 20:21 UTC
heartbeat: 2026-12-21 20:26 UTC
by: 9aatwEAv
outputs: claude/work-ledger 0c7342902 (findings in this status file); reviewed claude/candidate-discovery 1e37f05de, PR 596, not merged

## Plan

Decided by the brief: a blind review of `docs/native/evidence/candidate-discovery.md` on `claude/candidate-discovery`
(PR 596, `1e37f05de`); findings graded B, M, m here; nothing merged, nothing run.
1. Every quote re-fetched today from the source §5 names; verbatim or not, and does it say what it is cited for.
2. Every elimination: is the constraint sourced and hard (MPTCP on Android via GKI, 0-RTT for WebTransport, a page
   choosing a network, Electron on phones).
3. Families missed: look for approaches the survey did not weigh (e.g. HTTP/3 fetch in the browser with Chromium
   migration on Android, MASQUE/connect-udp relays with migration, iOS `NWConnection` viability/better-path, Android
   `MultipathPreference`, QUIC server preferred address, a service worker or background fetch, CDN/anycast).
4. Every *derived* number re-derived (k >= 4, 0.19 s); labels; no recommendation; no private names; CLAUDE.md doc rules.
Checked by: each finding with its source and the fix it asks; B blocks the owner's reading, M misleads, m minor.

## Findings

Reviewed: `docs/native/evidence/candidate-discovery.md` on `claude/candidate-discovery` at `1e37f05de` (PR 596), with its
pointer in `docs/lines/native.md`; the design read at `d8c27147e` (`docs/native/design.md` §Open 1) and *NC* at `3045b36c5`.
Read 2026-12-21 ~20:25-21:00 UTC by a session that wrote none of the design or the survey. Nothing was run. Grades: B blocks
the owner's reading, M misleads a reader on a cell or a conclusion, m minor, n a note.

**Quotes: all verbatim** (re-fetched today, each found word for word): RFC 10069 (Standards Track, November 2026) both,
RFC 9000 §9, RFC 9001, RFC 8445, RFC 9298, draft-ietf-webtrans-http3-17; W3C WebTransport (CR Snapshot dated 30 July 2026;
the `WebTransportOptions` IDL lists exactly the members named) and W3C WebRTC (Recommendation 13 March 2025, `restartIce`);
Apple's MPTCP article, `URLSessionConfiguration` and `NWParameters` `.handover`, Support 102228 (published September 14,
2026, all three quotes); Android `requestNetwork`, `Network.bindSocket`; AOSP Settings `wifi_cellular_data_fallback_summary`
and SettingsLib `mobile_data_always_on_summary`; `gki_defconfig` at `android15-6.6` and `android16-6.12` (no `MPTCP`),
`net/mptcp/Kconfig` (`bool`, no `default`); docs.kernel.org MPTCP; quinn 0.11.12 `Connecting::into_0rtt`; Tauri 2 (both
pages), Capacitor, Chrome's TWA overview and postMessage page, `webview_flutter`, react-native-webview's README. Every
quote says what it is cited for, with the exceptions below. **Derived** 0.19 s (3.1 x 60 ms) re-derived; holds.

**Eliminations:** MPTCP on Android (GKI), 0-RTT CONNECT (draft-17) and Electron on phones rest on hard sourced constraints.

**B1. A family is missed: a device tunnel that roams.** A VPN-style tunnel whose inner address stays fixed while its
outer path changes keeps the *browser* client and its WebTransport session unchanged on Android and iOS, the one thing
the owner asked for ("ideas that keep the current client are wanted") that the survey's list reaches only on iOS
through WebRTC (H). Sources (fetched today): WireGuard, "Built-in Roaming": "Both client and server send encrypted data
to the most recent IP endpoint for which they authentically decrypted data. Thus, there is full IP roaming on both ends."
(wireguard.com); RFC 9484: "This document describes how to proxy IP packets in HTTP." (a QUIC tunnel that itself can
migrate). Its costs are sourced too: Android `VpnService`: "User action is required the first time an application creates
a VPN connection. There can be only one VPN connection running at the same time. The existing interface is deactivated
when a new one is created." (a reader on a hospital VPN cannot run a second one). §2.4 weighs only RFC 9298 as "chosen
by a page"; a device tunnel is not chosen by the page. *Fix:* add it to §2 (phone: a VPN app, `VpnService` /
`NEPacketTunnelProvider`; server: a tunnel endpoint; platforms; what it keeps: the whole browser client; costs: the
one-VPN rule, consent, a hop, MTU overhead against QUIC's 1200-byte floor), to §3 and to the plain prose; *not read*:
whether Chrome or Safari close a session when the network under a VPN changes (theory: the default network is the VPN's
and does not change). Without it the list the owner reads omits the only family found that keeps the browser client
whole on both phones.

**M1. §1's IPv4 <-> IPv6 row overstates RFC 9000.** It quotes "except as described in Section 9.6" and then says every
client re-dials. §9.6: "Servers MAY communicate a preferred address of each address family (IPv4 and IPv6)"; §9.6.3:
"A client that migrates to a new address SHOULD use a preferred address from the same address family for the server."
So a QUIC migration across families exists when the server advertises the other family's preferred address. Also, on
an IPv6-only mobile network with 464XLAT the server's IPv4 address stays reachable (*theory*). *Fix:* "a re-dial unless
the server advertised a preferred address of the new family (RFC 9000 §9.6.3) or the network translates (464XLAT)".

**M2. `k >= 4` is not "the S23's worst round".** 3.30 s adds the maximum of switch-to-ready (2 900 ms) and the maximum of
the first frame's landing (397 ms), which *NC* §5 gives as bands over 8 rounds, not per round. The measured reader's
longest wait peaks at 2 668 ms, which gives `ceil(2.668 / 0.937) = 3`; the gap in arrivals (the old session's last frame
2 221-3 343 ms before ready) is a third candidate. Which silence a held window must cover is not stated. Since `k` drives
E and the plain prose ("the next four pictures"), the derivation must name the silence it covers, label 3.30 s an upper
bound from per-band maxima, and give `k` per round where the rows (`handover.jsonl`) allow. *Fix:* as said; the owner
section's number follows.

**M3. G's costs omit Apple's own limits on the page quoted.** The same article: "Wi-Fi Assist prevents flows from using
cellular data when your app is in the background." and "Wi-Fi Assist limits the amount of data that your app can send
over cellular networks. When the limit is reached, Multipath TCP is disabled." (a fill over cellular can hit it), and
the `com.apple.developer.networking.multipath` entitlement is required. On the server, "a server kernel option" (§The
answer in short) understates Linux: "MPTCP can be used by selecting MPTCP instead of TCP when creating the socket"
(docs.kernel.org): the WebSocket listener's code changes (or a wrapper). *Fix:* add all three to G's row and §3.

**m1.** "a connection held ready on the other network, from a browser page" is eliminated on the WebTransport IDL only;
H relies on WebRTC's ICE, a browser API that gathers per interface. Scope the elimination to WebTransport (and `fetch`,
WebSocket, if their specs are read), and cross-refer H.

**m2.** GKI: `android17-6.18` exists today and its `gki_defconfig` also has no `MPTCP` (checked); name it so the
elimination covers the newest generic kernel.

**n1.** F has a standard precedent worth naming for B's `fetch` path: RFC 9110 §14 "When a client has stored a partial
representation, it is desirable to request the remainder of that representation in a subsequent request rather than
transfer the entire representation."

**Verdict:** one blocker (B1), three M, two m, one n; the survey's other conclusions (A-D not the whole list; E, F, G, H
survive; the requirement question is the owner's) hold. Not merged. CANDIDATE-DISCOVERY-FIX and its review appended.

## Resume

2026-12-21 20:21 UTC: claimed. Next: the brief.

## Result

Done 12-21: blind review of `docs/native/evidence/candidate-discovery.md` on `claude/candidate-discovery` 1e37f05de (PR 596),
not merged; findings in this status file §Findings. Every quote re-fetched today and verbatim (7 RFCs/drafts, 2 W3C specs,
Apple, Android, AOSP, kernel, quinn, Tauri, Capacitor, TWA, Flutter, RN WebView); the MPTCP-on-Android, 0-RTT-CONNECT and
Electron eliminations rest on hard sourced constraints. One blocker: B1, a family missed, a device tunnel that roams
(WireGuard, RFC 9484), the only one found that keeps the browser client whole on Android and iOS; its costs sourced
(Android allows one VPN at a time, user consent). M1 the IPv4<->IPv6 row ignores RFC 9000 §9.6.3's preferred address;
M2 `k >= 4` sums maxima from different rounds (the measured longest wait gives 3); M3 G omits Apple's background and
cellular-data limits, the entitlement and the server's MPTCP socket; m1, m2, n1 minor. CANDIDATE-DISCOVERY-FIX and its
review appended. Fixtures: the survey's own (NC §5's one S23 rows, carried by arithmetic); nothing run.
Plain words: the survey's sources are right and its four new ideas stand, but it missed one more that keeps today's
browser viewer untouched (a VPN-like tunnel on the phone that survives a network change), and two numbers need care
before the owner reads them.
