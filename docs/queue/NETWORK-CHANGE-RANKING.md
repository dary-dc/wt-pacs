state: done
started: 2026-12-21 20:13 UTC
heartbeat: 2026-12-21 20:19 UTC
by: HZFAqZbe
outputs: claude/network-change-ranking, e25edf82a, PR 594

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

Done 12-21: `docs/transport/evidence/network-change-ranking.md` on `claude/network-change-ranking` (e25edf82a), draft PR 594 into `claude/release-v0`; sources only, nothing run.
Ranked by rate x the part of the wait a client can change: (1) Wi-Fi lost to mobile, ~1.3/h (derived from CNSM'16's 2.53/h, unverified), 1.6-2.7 s measured; (2) mobile to Wi-Fi, same rate, 0.25-0.65 s, the only one make-before-break can zero; (3) the resume after a cellular outage/stall (SIGCOMM'21: ~0.14/day/phone, mean 188 s, address kept); (5) handovers down to 3G/2G (IMC'24: 6% of handovers, 2G 95th >3.8 s: can fire the 3 s stall).
Discarded as own cases: cell to cell within a technology (IMC'24: ~68/smartphone/day derived, median 43 ms signalling; TS 23.501 keeps the address) and carrier NAT rebinding (RFC 9308: 30 s idle).
No frequency source: Wi-Fi-to-Wi-Fi new address, IPv4/IPv6, VPN, Ethernet, satellite, tethering, AP roaming (Apple: 802.1X roam "might take several seconds").
Limits: CNSM'16 PDF refused (403) and its rate is from the search index's excerpt; IMC'24 times are signalling, not user plane; populations are not our readers.
Gate not run to the end: the container lacks the built WASM client (gate.log); two Markdown files changed; CI is the check.
For the owner: the work worth doing first is the Wi-Fi pair and a quick resume after an outage; cell-tower changes are frequent but nearly free.
Owner/team questions: where readers use the viewer (hospital enterprise Wi-Fi?), which devices, whether a VPN is required, reading length and pauses.
