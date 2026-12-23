state: done
started: 2026-12-23 05:50 UTC
heartbeat: 2026-12-23 05:54 UTC
by: nh3BrFZr
outputs: claude/quic-part-levers 822c98bec, badf76cfe; PR 711 updated

## Resume

2026-12-23 05:53 UTC: 05:53 UTC: B1, M1, m1–m3, n1 pushed on claude/quic-part-levers 822c98bec. Next: line doc, merged-tree size check, PR 711 body, done.
2026-12-23 05:50 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: B1, M1, m1–m3, n1 fixed in place on `claude/quic-part-levers` 822c98bec (page and design) and badf76cfe (line doc), PR 711 updated, not merged.
B1: new §1.6 on the client's keep-alive (R10): why it was closed (adr/transport-idle-sessions.md:26, quoted), quinn's `keep_alive_interval` (quinn-proto 0.11.19 config/transport.rs:261–266, quoted; the timer restarts on each packet received, connection/mod.rs:1938, :1995–2000; the PING at :1205–1207), and the move it predicts (theory, migration-arms-emulated.md:217–223). It is settled by the switch client's emulated C0 fill on Wi-Fi lost, run with a keep-alive and interleaved with C0 without one and with E-err; that needs a keep-alive flag, not built here. Added to §2 and §3. native/design.md Open 2 gains the keep-alive as a third option (no verdict moved).
M1: §1.5 now says that the v6.12 BPF crypto kfuncs do not reach SK_REUSEPORT (kernel/bpf/crypto.c:383–386, sha256 42224d219be6, re-fetched). It lists four options with their costs, labelled theory. §3 corrected with *was*.
m1, m2: one §2 line each for FEC, a forecasting receiver, RESET_STREAM_AT (no frame in quinn's frame.rs) and the client's controller (CLIENTS.md:72–73).
m3, n1: §1.1 (each endpoint's own bound; the server's 1 452 cap) and §1.1/§1.3 (the IPv6 port-only rebind, connection/mod.rs:3068) corrected with *was*.
Checked: every new quote found at its pin. The line docs fit within 12 288 bytes on the tree merged onto claude/release-v0, and check_links shows the base's 3 unresolved links. The gate stopped at its prerequisites in this container (the WASM build is missing).
No row appended: no defect found. The keep-alive's cell belongs in the switch client's existing emulated run.
Limits: sources and reading only; nothing built or run; no phone, no real network change.
For the owner: the page now covers the setting that most likely decides whether a moving phone keeps its connection. That setting is a small "still here" packet the app sends after a few seconds of silence. In theory it lets a download carry on over mobile data when Wi-Fi drops, where today the connection waits 30 s and dies. One existing emulated test can check this once a single option is added to the test client. The page also no longer makes the server-side routing idea sound simpler than Linux allows.
