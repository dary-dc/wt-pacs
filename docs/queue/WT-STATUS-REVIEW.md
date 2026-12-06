state: done
started: 2026-12-06 19:10 UTC
heartbeat: 2026-12-06 19:15 UTC
by: JCPBPcxP
outputs: findings in PR 505's body (claude/wt-status at a5c576f9e, read only); verified.md S6's date corrected in place on claude/work-ledger; not merged
## Resume
Done 2026-12-06 19:15 UTC. Nothing to resume. For the coordinator: PR 505 has no blocker; its base claude/eval-release is already in main, so it is not merged there; retarget it (into main or the next release branch), where only docs/lines/codecs.md conflicts, and add libp2p's post date (2025-02-13) beside F3 in the page's §2 then. The codecs line's entry was not updated with this review: a push to claude/wt-status was refused to this session (the auto-mode classifier), so the line's update is owed at the retarget.
## Result
1. Every quote in verified.md and the PR fetched again 2026-12-06 19:20-19:45 UTC: all hold (MDN and BCD, web-features, W3C TR, the three drafts and datatracker, RFC 3155/3481/3819, moq docs and code, WebKit 319818, h2o 650bece, libp2p, kubo, chromestatus usage and feature, WebKit's 26.4 post, Bugzilla 1874097 and 2071107, wtransport, aioquic 1.8.0, Kestrel, Deno, quic-go, OSV, nginx trac, Caddy c7b36dc against tags to v2.11.9, HAProxy at 8844e24, Envoy PR 47270). github.com pages are refused here; read through git refs, raw files and APIs.
2. Every claim about our code holds: --websocket defaults off (server.rs:61); race-session.ts is reached only from the contract and its build; deploy/compose.yml publishes 4433 and 4434 UDP and TCP from the servers directly; wtransport 0.7.2 sends 0x2b603742 and 0xc671706a = 1; V4's bound and its line numbers are where stated.
3. No blocker. Notes: N1 libp2p's post (F3) is dated 2025-02-13 and the page states it undated; N2 verified.md S6 dated draft -15 by its expiry (corrected here); N3 a BCD quote drops its backticks; N4 S7's derived Safari line lives in two places that cite each other.
4. Not merged: the base is already in main (719 commits behind); against main only docs/lines/codecs.md conflicts.
Checks: check_links on the branch (2 unresolved, pre-existing in docs/cloud-queue.md). Docs only; the WASM build and browser steps not run.
Fixtures: none; sources only, re-fetched 2026-12-06.

For the owner, in plain words: I re-read every source the WebTransport status page quotes, on the day, and checked each thing it says about our own server and client against the code. Everything holds: the browser feature is standard in all three engines, the protocol is still a draft in its last working-group review, nobody's server library or proxy calls its support finished, and our server's library bounds the stream the Go library's security advisory was about. One sentence needs a date: the libp2p blog post that says they moved their browser priority away from WebTransport is from February 2025, not this year. The page changes no default and needs no decision from you; where it lands (its target branch is already in main) is the coordinator's step.
