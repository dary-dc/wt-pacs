state: done
started: 2026-12-23 09:38 UTC
heartbeat: 2026-12-23 09:41 UTC
by: ntBkjb4H
outputs: claude/work-ledger 3032df55f (findings); ready to merge: claude/first-visit-443 1061a3494, PR 727

## Resume

2026-12-23 09:40 UTC: tests pass on 1061a3494; new cases fail on b53baacb0; 8 mutants killed; next: docs diff, run.sh rerun, scope, line-doc size on scratch merge, findings
2026-12-23 09:38 UTC: claimed; reviewing claude/first-visit-443 1061a3494 vs b53baacb0 (3 commits): diff read, tests on b53baacb0, mutants next
2026-12-23 09:38 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: blind review of PR 727, `claude/first-visit-443` at `1061a3494` against B1 and B2. No blocker.
Ready to merge: claude/first-visit-443, 1061a3494 (into claude/release-v0, by the coordinator; not merged here).
B1 closed: WT_PORT=443 writes WS_URL=wss://$DOMAIN:4433/, compose.host.yml passes it, series-root.sh names ws_url
wss://$DOMAIN:4433/id/<id> (the same path as wt_url), the viewer hands it to the ws client; deploy.sh dials ws_url, else wt_url.
B2 closed: on the ufw path too, WT_PORT=4433 deletes live copies while -C finds one; 443 inserts only if absent.
Checks (stubs, this container: Linux 6.18, dash, iptables 1.8.10; no Docker, ufw, browser or QUIC): the three deploy tests pass;
the new cases fail on b53baacb0; 8 mutants of my own, all killed; run.sh rerun byte-identical; comment budget and line docs ok.
Not run: the full gate (stops at the WASM prerequisite, gate.log); no CI on the branch; no browser, no real ufw host.
Minors m1-m4 (a test that also holds on the old code, a doubled sentence, an unchecked nft/legacy assumption, the line doc's
"Owed" line) in docs/queue/FIRST-VISIT-443-FIX-REVIEW/findings.md.
For the owner: the two faults found in the 443 setting are fixed and checked as far as a container can; the setting stays off
by default, and turning it on now keeps the WebSocket fallback working. It can merge into the release when you say so.
