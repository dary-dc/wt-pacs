state: done
started: 2026-12-06 02:11 UTC
heartbeat: 2026-12-06 02:50 UTC
by: uiRZW2wK
outputs: claude/endpoint-admission at 680dd09d0 (from claude/release-2026-12-07 at 972b5fe3b); **no PR yet**: the draft PR into claude/release-2026-12-07 is owed, its title and body in docs/queue/ENDPOINT-ADMISSION/pr-body.md
## Result

1. Built: `server/src/transport/admission.rs`, a bound of 1024 sessions in all and 64 from one client address (an IPv6 one by its /64), both carriers; flags `--max-sessions`, `--max-sessions-per-address`. Both numbers are **guesses** (`docs/defaults.md`).
2. Placed before the handshake: QUIC's `Incoming::refuse` (quinn 0.11.11: "Reject this incoming connection attempt"; a CONNECTION_REFUSED close from the Initial keys, quinn-proto 0.11.18), and a WebSocket's TCP closed before TLS.
3. Tests: 3 unit, 1 end to end on both carriers; 10 mutants, all killed (listed in the evidence).
4. *Measured*, headless Chromium 158, loopback: a page past the bound sees `WebTransportError` source `session` "Opening handshake failed." in ~10 ms; a WebSocket closes 1006.
5. *Measured*, loopback, release builds, 20 interleaved triples parent/tip/parent-again x 40 cold opens: session open 1.9/1.9/1.85 ms, first byte 2.2 ms all three: a tie within the A/A. Host not saturated (one session at a time, 4 vCPUs); nothing claimed about a flood of dials or a real link.
6. Docs: `docs/WIRE.md` §How many sessions a server admits, `docs/transport/evidence/admission.md`, defaults, glossary, `transport-conclusions.md` §9 item 9 corrected in place, `docs/transport/design.md`, `docs/lines/release.md`.
7. `scripts/gate.sh --quick` green on 680dd09d0 (57 steps, 20 named skips); the decoders' docker rebuild not run.
8. **Not done**: the draft PR. This session's permission classifier refused `gh api` POST pulls, and `mcp__github__create_pull_request` is not offered here; not worked around. The coordinator or the owner opens it from pr-body.md. ENDPOINT-ADMISSION-REVIEW can read the branch without the PR.

**For the owner, in plain words.** Until now the server said yes to every connection, so one misbehaving client, or one script, could open sessions until the host ran out of memory or file handles. Now it counts sessions: at most 1024 at once, and at most 64 from one address (a whole IPv6 /64 counts as one address, because one home gets a whole /64). The 1025th or the 65th dial gets an immediate "no" before the server does any encryption work for it, so refusing is cheap. A browser shows that "no" as "Opening handshake failed.", the same as for a server that is down. Admitted sessions open just as fast as before: 1.9 ms both ways on loopback, the same spread as running the old server twice. The numbers 1024 and 64 are guesses. The run that would set them (a thousand stalled sessions, measuring memory and file handles) has not been made. Both can be changed with a flag, with no rebuild.
## Resume

Done. Owed by someone else: the draft PR from pr-body.md.
