state: done
started: 2026-12-20 20:12 UTC
heartbeat: 2026-12-20 20:16 UTC
by: kdBsCVFg
outputs: claude/network-change-theory 3045b36c5, PR 576

## Resume

2026-12-20 20:16 UTC: 20:50 UTC: fixes pushed at 3045b36c5 on claude/network-change-theory (B1, B2, n1-n8, design.md, codecs line; check_links clean). Next: PR 576's body note, then done.
2026-12-20 20:12 UTC: 20:20 UTC: claimed; study read at b09888154 on claude/network-change-theory. Next: re-fetch B1's two quotes, then edit network-change.md (B1, B2, n1-n8), design.md line, codecs line; push; PR 576 body.
2026-12-20 20:12 UTC: claimed. Next: the brief.

## Result

Done 2026-12-20: B1, B2 and n1-n8 fixed on `claude/network-change-theory` at 3045b36c5 (PR 576 updated, draft, not merged); documents only, nothing run.
B1: §2 has a new row, "who notices, and which network a move may use". It quotes, re-fetched verbatim 2026-12-20, Chromium 159.0.8154.59 `quic_session_pool.cc` (1ea765b9c160) and `quic_chromium_client_session.cc` (829f8af76ce4: `FindAlternateNetwork` → `MigrateNetworkImmediately`), `features.cc` (on by default on Android) and Android `Network.bindSocket`. §4 now splits `D` into `D_wt` and `D_os` and labels `S + D` equal across stacks an assumption (theory); the HTTP/3 and native bands are upper bounds. §Answer (2), design.md's handover line and the plain prose are reworded; the old claim is kept as a dated correction.
B2: §4 has a new table, every kept switch × four reader states. Each cell has a formula and a band, or "no band: <term> has no row". The derived bands: Wi-Fi lost, nothing asked 0.29–2.7 s, half a large frame 1.6–3.0 s; mobile to Wi-Fi 0.20–0.65 and 0.25–0.8 s. A download running has no band anywhere.
n1-n8: the review's recomputed numbers are used (n1-n3); the first waiting frame is named (n4). The VPN and IP-family switches are split by direction (n5). `T` is now 2R-3R, plus up to 5 s if the fetch hangs (n6). The bands use the measured first-frame time, and the frame sizes are said to be unread (n7). The native migrating row is an upper bound, citing RFC 9000 §9.2, quoted (n8).
Checked: `scripts/check_links.py` 0 unresolved; every new number labelled.
In plain words: the study no longer says a moved connection would wait just as long as a new one. Chrome's own HTTP/3 connections and native apps hear about a network change from the phone straight away. Chrome's WebTransport only notices when a send fails. So a move could save more than the study first said; the first proposed measurement decides it. The study also gives an estimate, or says why it cannot give one, for every kind of network switch, not only losing Wi-Fi. NETWORK-CHANGE-THEORY-FIX-REVIEW is next.
