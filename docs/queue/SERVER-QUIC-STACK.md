state: done
started: 2026-12-25 22:08 UTC
heartbeat: 2026-12-25 22:15 UTC
by: VDCGPYBd
outputs: claude/server-quic-stack, 72f87eb50, PR 935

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

Theory, nothing built or run: `docs/transport/server-quic-stack.md` on `claude/server-quic-stack` (72f87eb50), draft PR 935 into `claude/release-v0`. Sources: crates read 2026-12-25 (quinn-proto 0.11.19, noq-proto 1.7.0, wtransport 0.7.2, web-transport-quinn 0.15.0, web-transport-noq 0.6.0, quiche 0.30.2), RustSec, the noq announcement; Google QUICHE, msquic, picoquic, neqo, quic-go, s2n-quic from quic-compared.md's 2026-10 pins, not re-read.
* The experimental label is on one controller, quinn's BBR ("Experimental! Use at your own risk."), not the stack: Cubic is quinn's default; quinn-proto has had ten 2026 RustSec advisories, all DoS, all fixed at the 0.11.19 we pin. The WebTransport layer (wtransport, "not considered completely production-ready") is the less mature crate; web-transport-quinn is its alternative on quinn.
* What quinn denies a controller (source): its pacer paces 1.25 windows a round trip and ignores `pacing_rate`; its trait has no per-packet send/loss events. noq 1.7.0 has both and ships a BBRv3 (draft-05), also marked experimental; noq has the same re-rank gap our patch fixes.
* Eliminated on a hard constraint: Cloudflare quiche, msquic, s2n-quic (no WebTransport server). Costed out: Google QUICHE, picoquic (another language, no releases); neqo, quic-go (no controller hook).
* Recommendation (theory): stay on quinn; decide the controller apart (T1, the controller rows). For a rate-paced BBR, a pacer patch on quinn (noq's form is one branch) is cheaper than a move; noq only if a full BBRv3 needs more of quinn than we can carry. Stack-bound code: 1 618 code, 3 513 test lines; the WebSocket path is untouched by every option.
* Gate: `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no WASM build); line-doc size and check_links.py run by hand (3 unresolved, pre-existing, other files). CI did not run.
For the owner: the immature part is one of quinn's three controllers, the one the release uses by default, not quinn. Keeping quinn and choosing the controller on its own evidence costs nothing now; a small pacer patch would let a BBR pace itself on quinn.
