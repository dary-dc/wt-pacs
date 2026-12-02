state: done
started: 2026-12-02 00:46 UTC
heartbeat: 2026-12-02 01:40 UTC
by: 1PZJbWrq
outputs: claude/release-ws-switch e7ee656bc (CI fix: crafted.mjs counts the TCP connect; CI's Chromium emitted no websocket event) (code 9698fd3b8, docs b30af7f93 and 587380a33, policy 8b543ab18); PR 464, a draft into claude/eval-release; timing and gate log in RELEASE-WS-SWITCH/
## Result

1. `?client=ws` on the page's URL loads the TS client over the WebSocket; `?client=` names the client before the
   transport file, from head.js's fixed map (ts, wasm, ws); unknown names refused by name; default unchanged.
2. `build.sh --product` writes `ws-session.js` too, so the web image serves it (12.1 kB, fetched only under ws).
3. Found and fixed (measured, headless Chromium of Playwright 1.63): the page's policy blocked `wss://h:p` under
   `connect-src https://h:p`; entrypoint.sh, dev-server.py and check_equivalence.sh now name each origin as wss: too.
4. Tests: crafted.mjs under the web image's own policy (ws opens one socket to the transport URL, no QUIC; a plain
   link fetches no ws bundle; `?client=rust` refused), product_test.sh, dev-server.test.py; 6 of 6 mutants killed.
5. Gate --quick OK in 591 s; check_equivalence.sh --local skipped (no nginx), its changed string read only.
6. Timed (measured, ABBA 20 rounds, page to first QUIC datagram): median 67.0 ms parent, 65.4 ms branch, a tie.
7. Fixtures and limits: the test's WebSocket dials a closed port (1006): it proves the setting and the policy, not a
   frame over TCP; Chromium only; no phone, no real link, no image built.

For the owner: adding `?client=ws` to the address now carries the series over TCP instead of QUIC, for comparing
the two on one link; without it nothing changes. On the box it needs `--websocket` on both servers and a real
certificate, since a WebSocket cannot use the pinned development one. The page's security policy would have blocked
it even then; it now allows a WebSocket to the same host and port only.

## Resume

Done. RELEASE-WS-SWITCH-REVIEW appended to the queue so the merge rule has its reviewer.
