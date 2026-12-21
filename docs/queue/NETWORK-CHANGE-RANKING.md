state: started
started: 2026-12-21 20:13 UTC
heartbeat: 2026-12-21 20:18 UTC
by: HZFAqZbe
outputs: (none yet)

## Plan

Decided by the brief: a ranking from published measurements and official sources, no measured claim, no frequency without a source.
1. Read `claude/network-change-theory:docs/transport/evidence/network-change.md` §3 (the switch kinds) and §4 (each one's wait).
2. Survey sources, simplest first: OS vendors' docs (Android ConnectivityManager/NetworkCapabilities, Apple Network framework),
   operators' / 3GPP docs on handover and CGNAT, measurement studies (handover counts per hour, Wi-Fi/cellular switching, NAT rebinding
   timeouts, tunnel/suspension outage lengths). Every quote verbatim with its URL and date fetched; blogs only beside a primary.
3. Per kind: how often, interruption length, address change, wait for our reader (from §4); each cell labelled sourced, derived or theory.
4. Rank by expected cost = frequency x wait; say where a source is missing instead of guessing.
5. Write `docs/transport/evidence/network-change-ranking.md` on `claude/network-change-ranking` (from `claude/release-v0`), with the top
   cases to measure and theorise, and the team-only questions; line doc; draft PR into `claude/release-v0`.
Checked by: each number traced to a quote; the ranking re-derivable from the table.

## Resume

2026-12-21 20:18 UTC: 20:58 sources gathered (IMC'24, SIGCOMM'21, TS 23.501, RFC 9308, Android, Apple 102002; CNSM'16 not fetchable, 403). Branch claude/network-change-ranking made locally from origin/claude/release-v0. Next: write docs/transport/evidence/network-change-ranking.md, push, line doc, PR.
2026-12-21 20:16 UTC: 20:40 sources read: IMC'24 Telco Lens (handovers), SIGCOMM'21 cellular reliability (stalls), RFC 9308 (NAT 30 s), Android NetworkCapabilities. Next: Apple roaming, IPv6 share, CNSM'16 abstract, then write the evidence file.
2026-12-21 20:14 UTC: 20:20 plan pushed; read network-change.md §3-§4. Next: source survey (frequencies, outage lengths), then write docs/transport/evidence/network-change-ranking.md on claude/network-change-ranking from origin/claude/release-v0.
2026-12-21 20:13 UTC: claimed. Next: the brief.

## Result
