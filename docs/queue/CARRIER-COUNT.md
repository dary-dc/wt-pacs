state: done
started: 2026-12-11 14:44 UTC
heartbeat: 2026-12-11 14:49 UTC
by: FveDbYHE
outputs: claude/bbr-cost a22d0bf4a (docs/transport/bbr-cost.md §6, §2's dated correction, Fixtures and limits; docs/lines/transport.md, a dated line); this file; docs/queue/CARRIER-COUNT/quotes.txt (each quote's source lines and URLs)
## Resume
2026-12-11 14:49 UTC: done. Nothing left. scripts/gate.sh not run (a docs-only change on claude/bbr-cost); scripts/check_links.py (0 unresolved) and scripts/check_personal_paths.sh (clean) run instead.
2026-12-11 14:46 UTC: sources read (3GPP TS 32.255, 32.251, 23.501, 23.502, 29.244, 37.340, 38.323, Release 19 ETSI copies; Peng et al. MobiCom 2012; Go et al. NDSS 2014; Winstein et al. NSDI 2013; RFC 9000, 9001).
2026-12-11 14:44 UTC: claimed.

## Result

1. **Where a mobile plan counts bytes (source)**: at the core's user-plane gateway, before the radio: TS 32.255 §5.2.1.4 "The amount of data counted shall be the user plane payload at the UPF", TS 32.251 the same at the P-GW.
2. **A byte the base station drops is still counted (source)**: the only correction, pause of charging, covers data dropped in the core for an unreachable phone; TS 23.502 §4.4.4 NOTE 2: it "does not address the issue of packets dropped by the NG-RAN". The radio network's delivered-volume report (TS 37.340 §10.11) exists only for a second radio and is reported "in addition to, and uncorrelated from" usage (TS 32.255 §5.1.10).
3. **Resends (source, then theory)**: 9 of 12 operators measured in 2013-14 bill every IP packet, 3 remove TCP resends (Go et al., NDSS 2014); a QUIC resend is a new, encrypted packet number (RFC 9000 §12.3, §13.3; RFC 9001 §5.4), so no operator can remove ours (theory).
4. **Where a phone's overflow is (theory, sourced)**: in the base station's per-phone queue when the radio is the slowest hop (Winstein et al. NSDI 2013; measured on 3G by Peng et al. MobiCom 2012: the operator saw 6.0 MB, the phone got 1.46 MB); then the overflow is billed.
5. **For BBR-COST (derived, conditional on 4)**: a blown visit's 4.2-19.8 MB lost bills ~x1.2-1.9 of dbts_b1's 23.2 MB; calm visits under 1.2 %.
6. **Unknown**: any carrier's own wording (none found), base-station buffer sizes and drop policies, 5G operators' resend policies, whether BBR blows up on a real cellular link (PHONE-ROUND-SITTING-RANKED's byte counters, not yet run).
7. **Fixtures and limits**: standards (what may be done, not what is deployed), one 3G measurement (2012), one TCP-accounting survey (2013-14); no 4G/5G measurement of dropped bytes billed, no phone, nothing run.
8. **Owner**: nothing to decide here; it raises the stakes of BBR-COST's options on phones.

*For the owner, in plain words*: a mobile operator weighs your data at the door of its core network, before the radio mast; the standard's one mechanism for not charging lost data stops at that door and says so. The mast keeps a waiting line per phone; when our server sends faster than the radio carries, that line overflows after the data was weighed, and QUIC's resends are weighed again (even operators that forgive TCP's resends cannot see ours are resends). So if BBR overshoots on a real phone as it does on the relay, the plan pays: a 23 MB visit could bill about 43 MB. Whether it overshoots on a real cellular link is what the phone's byte counter will show; no carrier's terms we found say any of this.
