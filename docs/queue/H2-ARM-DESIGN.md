state: done
started: 2026-12-10 21:20 UTC
heartbeat: 2026-12-10 21:29 UTC
by: gzoACzAN
outputs: claude/h2-arm-design 3530cc09a (from claude/tcp-ways 6e200dc50): docs/transport/delivery-prior-art.md §8.1.1, docs/lines/transport.md one entry; nothing built, nothing run against the host, no PR
## Resume
Done. The review reads §8.1.1 on claude/h2-arm-design.
## Result
1. Arm H: §8.1's nginx and files over its existing `listen 4434 ssl; http2 on;`, driven by §8.2's H2 client (TCP-WAYS-BUILD's second Chromium, `--disable-quic`); H2-ARM-BUILD starts from `claude/tcp-ways` (or after it is merged), not bare `claude/h3-host-build`.
2. Controllers, from source: W `cubic-restart` / `bbr` (quinn's BBRv1 port, `tuning.rs`); S CUBIC only (nginx has no other); H the host's default (cubic expected, read at run time) and BBR for the runner's /32 only by `ip route ... congctl lock bbr` (ip-route(8); `tcp_ca_openreq_child` takes it for accepted connections, quoted). Needs one new verb in the root-owned egress helper, installed by the coordinator; no new grant to labrun.
3. Controllers switch in host-clock ABBA blocks (cubic, bbr, bbr, cubic), S the same in every block and the anchor across them; clean-40 adds two stock blocks for S-stock (nginx's defaults).
4. Cells K0 cold GET, K1 one 467 kB response, K2 sixteen GETs with a stall (head-of-line) reading, K3 the 34 MB DBT fill (clean-40, deep-18, none only).
5. Six setup checks before any reading counts: protocol and TLS 1.3; SC2 H's cold GET one RTT after S's (0.5-1.5 RTT); each socket's controller by `ss -tin`; the profile binds (drop share, RTT, cap); BBR at least ×0.7 faster than CUBIC under loss3-40; HTTP/2 and TCP windows at least 2.6 MB.
6. Core profiles clean-40, loss1-40, loss3-40, far-40, about 2 h 10 min of the host for two runs, about 2.2 GB egress a run; extension burst1-40, policer-10, deep-18, none, about 55 min a run more.
7. Predictions per profile in §8.1.1's table, all theory; the owner's expectation corrected (below).

**In plain words, for the owner.** HTTP/2 and HTTP/3 differ in two places only. First, opening a connection: HTTP/2 needs TCP's handshake and then TLS's, HTTP/3 does both at once, so a new HTTP/2 connection is one round trip slower (about 0.11-0.18 s here, 0.21-0.26 s with the far profile). This is certain enough that the run uses it as a check of its own setup: if it does not show, something is wrong and nothing else counts. Second, loss: HTTP/2 puts all responses into one TCP byte stream, so one lost packet holds up every response until it is resent, while HTTP/3 holds up only the response that lost it. That matters when several responses share a connection (the sixteen-frame cell measures it as stalls), not for one big download, where both deliver in order. What decides how fast a download goes under loss is the congestion controller, not the protocol: CUBIC slows down at every loss, BBR does not. Our server can use either, nginx's HTTP/3 only CUBIC, and the kernel's TCP either one per destination. So "HTTP/3 slightly better clean, better under loss" holds for new connections, and under loss only for several responses at once; a single fill is the controller's. The run holds the controller equal first, then lets it go, so the two effects are never mixed. Owner decision: none.

*Corrected 2026-12-10 22:38 UTC (H2-ARM-DESIGN-FIX, B1; the plain words above kept):* "(the sixteen-frame cell measures it as stalls)" does not hold: this nginx sends the sixteen responses one after another in both protocols, so the cell's stalls are each stack's recovery, and HTTP/3's per-response advantage under loss is not tested by this plan (§8.1.1 §Correction, K2, on claude/h2-arm-design).
