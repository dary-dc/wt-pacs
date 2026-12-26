state: done
started: 2026-12-26 06:33 UTC
heartbeat: 2026-12-26 07:02 UTC
by: xhz3o4v2
outputs: claude/wireless-computer-quic, e7e06bffe, PR 898

## Resume

2026-12-26 06:52 UTC: all findings closed at e7e06bffe; waiting on CI gate (product) for PR 898, then ledger.py done with the result
2026-12-26 06:37 UTC: B1 M1 m1-m4 closed: fa36b190f fixes, e7e06bffe merge of release-v0 (native.md 12265 B); doc steps logged; next: read CI on PR 898, then done
2026-12-26 06:36 UTC: B1 M1 m1-m3 closed at fa36b190f on claude/wireless-computer-quic; next m4: git merge origin/claude/release-v0, resolve docs/lines/native.md, trim to 12288 B, gate doc steps
2026-12-26 06:34 UTC: claimed; on claude/wireless-computer-quic at 048c515a2; next: read sources (arXiv 2310.09423, quinn-udp 0.5.16 windows.rs, quinn issue 2041), fix B1 M1 m1-m3, then merge release-v0 (m4)
2026-12-26 06:33 UTC: claimed. Next: the brief.

## Result

B1, M1 and m1 to m4 of WIRELESS-COMPUTER-QUIC-REVIEW closed on `claude/wireless-computer-quic` (PR 898), reading only: fixes `fa36b190f`, merge of `claude/release-v0` `e7e06bffe`.
B1: WWW '24 quoted whole and read at its PDF (the 45.2 % is "compared to the TCP+TLS+HTTP/2 counterpart", §1 Chrome against HTTP/2); the browser-against-native gap derived from §3.2 and §3.3 as ×1.5–1.95 (Chrome's 478 Mbit/s against cURL QUIC 7–16 % and quic_client 8–12 % under HTTP/2, HTTP/2 taken at 872–1 000 Mbit/s); fixture named (one Ubuntu 18.04 i7-6700 desktop, LSQUIC server, 2023's Chrome; Mac and Windows "similar", §5.1, no figures). Still above the bar, so the verdict's direction holds; it now says the size covers neither today's Chrome nor the Windows/macOS one-datagram path. §3.2 c, §6 (correction dated in place), §7, §8 and `design.md` §Open 7 corrected.
M1: URO opt-in in quinn-udp 0.5.16 (`windows.rs` 128 quoted); issue quinn#2041 read through a fetch tool's excerpt only (open since 2024-11-14, packets larger than the MTU on one Windows machine, not reproduced by the reporter; no maintainer reason found).
m1: quinn's ACK policy cited to `spaces.rs` 651 and 618, `transport_parameters.rs` 60 (read in the 0.11.19 crate). m2: Chromium's `min_ack_delay` only on `kAFIA`, QUICHE `132bfd90ea37` `quic_session.cc` 233–236 (read). m3: the IO thread's measured "at most 0.48 of a core" quoted; the 0.17–0.34 within one run.
m4: `docs/lines/native.md` conflicts resolved, both entries kept, trimmed to 12 265 bytes.
Checked: the gate's doc steps on the merged tree (line sizes, links: the base's same 3 unresolved, personal paths, comment budget) in `docs/queue/WIRELESS-COMPUTER-QUIC-FIX/doc-steps.log`; the full gate not run (docs only). CI on PR 898 at `e7e06bffe`: gate (product), parts, deploy and gate-passed all green.
For the owner: the study we leaned on compared Chrome's QUIC with ordinary HTTPS, not with a native QUIC program; read properly it still puts 2023's Chrome on Linux well behind native QUIC programs at a gigabit, so the open question and its planned test stay, but the number no longer claims to describe Chrome on Windows or Mac today.
