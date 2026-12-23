state: done
started: 2026-12-23 05:06 UTC
heartbeat: 2026-12-23 05:13 UTC
by: nLp4CadN
outputs: claude/quic-part-levers dac30f484, PR 711

## Resume

2026-12-23 05:12 UTC: page pushed: claude/quic-part-levers dac30f484 (docs/native/evidence/quic-part-levers.md, line doc); next: gate --quick, draft PR into claude/release-v0, ledger done
2026-12-23 05:11 UTC: sources read (quinn-proto 0.11.19 crate, RFC 9000, socket(7), sock_reuseport.c v6.12, draft-ietf-quic-load-balancers-21); next: write docs/native/evidence/quic-part-levers.md on claude/quic-part-levers from claude/release-v0 d38be878b
2026-12-23 05:06 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: `docs/native/evidence/quic-part-levers.md` on `claude/quic-part-levers` dac30f484, draft PR 711 into `claude/release-v0`. Theory and sources only (quinn-proto 0.11.19, RFC 9000, socket(7), Linux sock_reuseport.c v6.12, draft-ietf-quic-load-balancers-21, sha256 in the page); nothing built or run.
Back for A and C: 0-RTT (already in reconnect-0rtt.md, PR 588, and the switch client's --zero-rtt; not redone); ACK frequency (quinn advertises min_ack_delay 1 ms and obeys ACK_FREQUENCY; up to 20 ms off a lost tail's PTO, derived; small beside the RTT reset on a move); the raw receive-cost arm (a cost question, no bearing on a change).
Stays closed: a payload above 1 472 B (the path, not the peer, caps it; quinn restarts MTU discovery on a new address).
One endpoint per core: back only with connection-ID steering (reuseport cBPF/eBPF on the short header's destination ID, IDs encrypted per the load-balancing draft for RFC 9000 §5.1); predicted 0 of 16 lost at four endpoints, against 12 of 16 measured unsteered. Settled by that rebind cell steered, then the switch client's move at one and four endpoints, then the scale cell.
native/design.md unchanged: no lever changes a choice in its Open. No row appended: no defect found; the server changes are the owner's listed decisions (native/quic.md §7.7 items 2, 3) and no QUIC part is built.
Limits: no phone, no real network change; earlier numbers from a 4-vCPU container or 8-core workstation, loopback or userspace relay, headless Chromium 141; path MTU read as quinn's "typical" case, not surveyed.
Gate: --quick --no-browser stopped at prerequisites (client/transport/wasm/pkg/transport_wasm_bg.wasm missing in this container, not built); docs steps run by hand: line docs within 12 288 bytes, check_links 3 unresolved, the same 3 as at base d38be878b. Log: docs/queue/QUIC-PART-LEVERS/gate.log.
