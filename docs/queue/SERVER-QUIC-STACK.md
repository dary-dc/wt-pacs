state: started
started: 2026-12-25 22:08 UTC
heartbeat: 2026-12-25 22:14 UTC
by: VDCGPYBd
outputs: claude/server-quic-stack, 72f87eb50

## Plan

Decides: which QUIC stack the server runs (stay on quinn with Cubic; quinn + own `Controller`; quinn + carried patches; noq; another stack).
Simplest first: stay on quinn + Cubic needs nothing; each other option is ruled out by a sourced hard constraint (no WebTransport over HTTP/3, no priority
overtaking, licence, no Rust binding that a server/ rewrite can carry) or kept with its cost in lines.
Steps: (1) read `docs/native/quic-compared.md`, `docs/ingest/link.md`, the quinn patch and `server/` transport code on `claude/release-v0`;
(2) each stack's own sources (repo, docs, releases, advisories) quoted verbatim, dated; (3) one frame, options x the brief's criteria;
(4) quinn-the-stack vs quinn's BBR separated; (5) recommendation, what would change it; plain prose for the owner.
Output `docs/transport/server-quic-stack.md` on `claude/server-quic-stack` from `claude/release-v0`, draft PR into it; theory only, nothing run.
Checked by: every claim sourced or labelled derived; the review row (advocates for staying and leaving).

## Resume

2026-12-25 22:14 UTC: 22:58 page pushed claude/server-quic-stack 72f87eb50; next: gate --quick --no-browser, draft PR into claude/release-v0, done
2026-12-25 22:12 UTC: 22:40 sources read (repo docs, crates quinn-proto 0.11.19, noq-proto 1.7.0, wtransport 0.7.2, web-transport-quinn/noq, quiche 0.30.2, RustSec); next: write docs/transport/server-quic-stack.md on claude/server-quic-stack
2026-12-25 22:08 UTC: claimed. Next: the brief.

## Result
