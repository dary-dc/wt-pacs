state: done
started: 2026-12-21 14:00 UTC
heartbeat: 2026-12-21 14:09 UTC
by: EkJPwVLV
outputs: claude/migration-mechanics ea5173268, PR 579

## Plan

Decided by the brief: one evidence file, `docs/transport/evidence/migration-mechanics.md` on `claude/migration-mechanics`
(from `claude/migration-official`), documents and sources only, no transport recommendation.
1. Read what exists (connection-migration.md §1-§6, network-change.md §2, quic.md Mobility, quic-compared.md §4.5, §8.5)
   and repeat none of it: cite it.
2. (a) Fetch RFC 9000, 9002, 9308, 9312, the multipath draft and QUIC-LB at their current revisions, nginx's
   `quic_bpf` page; quote verbatim per benefit; say what each mechanism needs of client, server and middle.
3. (b) Read each implementation at its latest release tag (subagents in parallel, one per group of stacks, each cell
   with file and tag, or a dated page; *not found* where nothing is found); servers: quinn 0.11 as this server
   uses it, nginx (the deploy notes' server).
4. (c) Derive per platform which of the owner's benefits are delivered, from (b) and PR 577's §6.3, each *derived*.
5. One-line pointer in `quic-compared.md`; the line doc; draft PR into `claude/migration-official`.
Simplest first: reuse the existing pins where today's tag has not moved the cell; re-read where it may have.
Checked by: every quote fetched today with its URL and date; every code cell by tag, file and line or symbol.

## Resume

2026-12-21 14:09 UTC: 14:09 UTC: the evidence file complete on claude/migration-mechanics ea5173268 (§1-§4, limits, owner); pointers and line doc pushed. Next: gate --quick --no-browser, draft PR into claude/migration-official, ledger.py done.
2026-12-21 14:05 UTC: 14:45 UTC: §1 (standards) and §2 (benefits) pushed on claude/migration-mechanics; three source readings running (Chromium; quinn/quiche/s2n/neqo; msquic/ngtcp2/quic-go/nginx/Apple). Next: §3 table from them, §4 per platform, pointer in quic-compared.md, line doc codecs.md, draft PR into claude/migration-official.
2026-12-21 14:00 UTC: claimed. Next: the brief.

## Result

Done: `docs/transport/evidence/migration-mechanics.md` on `claude/migration-mechanics` (from `claude/migration-official`), draft PR 579; documents and sources only, read 2026-12-21.
§1 each mechanism from RFC 9000/9002/9308/9312, RFC 10069 (the multipath draft, published November 2026, code point 0x3e unchanged) and QUIC-LB -22, with what it needs of client, server and middle; §2 the owner's benefits by mechanism against a re-dial; §3 one table, 13 stacks x 9 columns at today's tags; §4 per platform.
Findings: no browser's WebTransport session gets any benefit (none migrates it). Of native clients only quinn, neqo and quic-go carry WebTransport; neqo and quic-go can probe the new network before moving, quinn cannot (`Endpoint::rebind`, unvalidated). Apple's `.handover` moves only after the primary interface is lost, and has no public WebTransport. The server's port-only exception: QUICHE, msquic, ngtcp2, nginx keep the window; quiche, s2n-quic, neqo, quic-go never.
Derived, not captured: this server's quinn (0.11.18) keeps the window only for an IPv4 peer with an unchanged IP, and on its dual-stack socket IPv4 peers arrive as IPv6, so every port-only change resets the window.
Gate: `scripts/gate.sh --quick --no-browser` stops at prerequisites, "missing client/transport/wasm/pkg/transport_wasm_bg.wasm" (the container has no WASM build; building it downloads tools, not done); the change is Markdown only. Log: docs/queue/MIGRATION-MECHANICS/gate.log.
Limits: nothing run; HttpEngine defaults and Apple beneath its documents not readable; noq, picoquic, mvfst, lsquic not read; "not found" cells are greps.
Next: MIGRATION-MECHANICS-REVIEW (blind).
