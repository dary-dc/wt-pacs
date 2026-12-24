state: done
started: 2026-12-24 05:53 UTC
heartbeat: 2026-12-24 05:55 UTC
by: tua63Mgh
outputs: claude/ws-csp-port-443, bb5fe414a, PR 791

## Resume

2026-12-24 05:54 UTC: Done: B1 check, m1 clause 4ca0abf5b; release-v0 merged in bb5fe414a, release.md 12 285 bytes. Next: gate --brief, PR 791 body, done.
2026-12-24 05:54 UTC: Done: B1's check and m1's clause at 4ca0abf5b (mutant: web's WS_URL deleted fails 1). Next: merge origin/claude/release-v0 into the branch (release.md conflicts), fit the line doc within 12 288, gate, PR 791 body, done.
2026-12-24 05:53 UTC: claimed. Next: the brief.

## Result

B1 closed. `deploy/server_start_test.sh` now has one check, next to its `compose.host.yml` server check, that the web service carries `WS_URL: "${WS_URL:-}"` (`4ca0abf5b`). Nothing else in the code changed.
Mutant (measured, in this container): deleting that line from `compose.host.yml` gives `FAIL ... (got '0', want '1')`. With the line restored, the test passes with 0 FAIL.
m1: the README's sentence gains the clause "(a name: an IPv6 literal is refused)".
m2: `claude/release-v0` had moved (#782), and `docs/lines/release.md` conflicted. It was merged into the branch at `bb5fe414a` (`--no-ff`, no force-push). The release line now reads "The WebSocket's CSP on `WT_PORT=443` names `WS_URL`'s origin". To make room, the line doc's own wording was trimmed: dates shortened, fewer words. It is 12 285 of 12 288 bytes on the merged tree.
Gate: `gate.sh --quick --brief` stops at the WASM client's prerequisite. This container has no wasm toolchain, and nothing was installed. These steps were run by hand on `bb5fe414a` and pass: the comment budget, the line-doc size, every `deploy/*_test.sh`, `compose_test.py`, `agent_test.py` and `visit_kept_test.py`. Log: `docs/queue/WS-CSP-PORT-443-FIX/gate.log`. Not run: the client bundles, the type-check, the browser steps and CI.
PR 791's body is updated (draft, into `claude/release-v0`).
For the owner: with UDP 443, the page's WebSocket fallback dials port 4433. The web container's security policy only allows that dial if compose hands web the WebSocket's address. Until now no test caught that hand-off going missing. Now one does, and removing it makes the test fail. The review row WS-CSP-PORT-443-FIX-REVIEW is next.
