state: done
started: 2026-12-21 21:06 UTC
heartbeat: 2026-12-21 21:10 UTC
by: F43k393Y
outputs: claude/candidate-discovery, 4e3bf5b6f, PR 596

## Resume

2026-12-21 21:08 UTC: 21:35 claimed; sources fetched (WireGuard, RFC 9484/9000/9110/6877, VpnService, NEPacketTunnelProvider, Apple MPTCP, kernel MPTCP, gki android17-6.18), k per round from handover.jsonl (switch->first landed 2027-3090 ms, k=3 in 7 rounds, 4 in 1). Next: edit docs/native/evidence/candidate-discovery.md on claude/candidate-discovery, push, update docs/lines/native.md and PR 596.
2026-12-21 21:06 UTC: claimed. Next: the brief.

## Result

Done 12-21: the findings of CANDIDATE-DISCOVERY-REVIEW closed in `docs/native/evidence/candidate-discovery.md` on
`claude/candidate-discovery` 4e3bf5b6f (PR 596, body updated), not merged; documents only, nothing run.
B1: family I added (§2.7, §3, §4, plain prose), a device tunnel that roams (WireGuard, RFC 9484), keeps the whole browser
client on Android and iOS; costs quoted (VpnService consent and one VPN at a time, NEPacketTunnelProvider entitlement,
QUIC's 1200-byte floor, RFC 9484 §10.1 MTU); browsers under a VPN whose network changes: not read. M1: RFC 9000 §9.6.1/
§9.6.3 preferred address of the other family; 464XLAT (RFC 6877) as theory. M2: silence named (switch to the first frame
on the new session), k per round from handover.jsonl: 2 027-3 090 ms, k=3 in 7 of 8 rounds, 4 in one; 3.30 s called an
upper bound. M3: Apple's entitlement and two Wi-Fi Assist limits, the server's IPPROTO_MPTCP socket. m1 scoped, m2
android17-6.18 (no MPTCP), n1 RFC 9110 §14. §6 lists each correction. Every new quote fetched 2026-12-21 with its URL.
Fixtures: NC §5's one S23, one carrier, 8 rounds, the lab page; nothing timed. Links: base's 3 unresolved, none new.
Gate not run (documents only). CANDIDATE-DISCOVERY-FIX-REVIEW next.
Plain words: the survey now includes a phone VPN-style tunnel that survives network changes and keeps today's viewer
untouched on both phones, at the cost of the reader installing it (and, on Android, no other VPN); and holding three
pictures ahead would have hidden the switch in 7 of 8 tries on our one test phone.
