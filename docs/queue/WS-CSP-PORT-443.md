state: done
started: 2026-12-24 01:46 UTC
heartbeat: 2026-12-24 01:53 UTC
by: S3XcaTJn
outputs: claude/ws-csp-port-443, 11ca8b7fa, PR 791

## Resume

2026-12-24 01:53 UTC: PR 791 (draft) at 11ca8b7fa, line doc 12 285 bytes on the merged tree; gate --quick stops at the WASM prerequisite (no wasm target/wasm-pack, not installed), deploy tests pass. Next: ledger.py done.
2026-12-24 01:51 UTC: Fix at claude/ws-csp-port-443 59a24f166 (entrypoint adds WS_URL's origin; compose.host.yml passes it; 3 test cases, 2 mutants killed); after-443 row: 8 connections, no refusal. Next: gate --brief --log /tmp/wt-ledger/docs/queue/WS-CSP-PORT-443/gate.log, line doc, size check, draft PR into claude/release-v0.
2026-12-24 01:50 UTC: Shown at the ledger's docs/queue/WS-CSP-PORT-443/rows.jsonl: with WT_URL https://D/ the CSP refuses wss://D:4433/id/ (0 connections; 8 with no CSP or WT on 4433). Next: entrypoint adds WS_URL's origin, compose.host.yml passes WS_URL to web, entrypoint_test.sh case, mutate, gate, on claude/ws-csp-port-443.
2026-12-24 01:46 UTC: claimed. Next: the brief.

## Result

Shown, then fixed. In compose.host.yml with WT_PORT=443, the page's CSP refused the ?client=ws dial: Chromium reported "connect-src blocked wss://pacs.example:4433/id/?ask=fill:0-2 from …/ws-session.js" and 0 connections reached 4433. Two controls each reached it with 8 connections: the same page with no CSP, and WT_URL on 4433 (measured, docs/queue/WS-CSP-PORT-443/rows.jsonl).
Fix on claude/ws-csp-port-443 11ca8b7fa, draft PR 791 into claude/release-v0:
- compose.host.yml passes WS_URL to web.
- entrypoint.sh adds WS_URL's origin to connect-src and refuses a value that is not wss://host[:port]/.
- entrypoint_test.sh has 3 new cases; 2 mutants killed (origin line dropped, check dropped).
- One README sentence. Afterwards, 8 connections reach 4433 and nothing is refused.
Fixtures and limits:
- The real entrypoint and template rendered the CSP. The product page (web-files.sh and the TS bundles) was served by a Node HTTPS stand-in for nginx on 443 (no docker daemon here). The server was a bare TCP listener.
- Only whether the CSP lets the dial out is claimed, not a completed session. Headless Chromium (Playwright's) on a cloud container.
Gate: --quick stops at the WASM client's prerequisite (no wasm target or wasm-pack, and installing is not allowed). The deploy tests, compose_test.py, the comment budget and the line-doc size on the merged tree pass. CI's gate does not run on this branch.
For the owner: with the transport moved to UDP 443, the page's own security policy blocked the WebSocket client (?client=ws) before it left the browser, so in that setup it could not connect at all. The page now allows the server's TCP 4433, which it is told about through WS_URL. WS-CSP-PORT-443-REVIEW is next.
