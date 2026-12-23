state: done
started: 2026-12-23 08:52 UTC
heartbeat: 2026-12-23 08:58 UTC
by: pf9yazwZ
outputs: claude/work-ledger docs/queue/FIRST-VISIT-443-BUILD-REVIEW/findings.md; PR 727 reviewed at b53baacb0, not merged

## Plan

Blind review (§Reviews) of PR 727, `claude/first-visit-443` at b53baacb0 against `claude/release-v0` d38be878b, read
against FIRST-VISIT-443-BUILD's brief. Checks, in order: (1) the found fault — `deploy.sh` runs `compose.host.yml`,
so the diff's publish line moves nothing — read from the sources; (2) host-setup.sh's nat rule and its removal, ufw and
iptables paths, rerun in a netns as `docs/transport/evidence/udp-443/run.sh` does; (3) deploy.sh's new checks and the
two test files rerun, the 8 mutants redone plus own ones; (4) the evidence page's quotes found at their sources,
theory/derived/measured labels, the "which takes the port" verdict inside its fixtures; (5) nothing outside the brief
changed, the simpler form looked for (e.g. a publish in compose.yml instead of a nat rule); (6) CI's gate on the
branch read, line-doc size on a scratch merge. Ends "ready to merge: branch, commit" or fix rows + their reviews.

## Resume

2026-12-23 08:54 UTC: 09:10 UTC: read the deploy diff at b53baacb0. Two candidate blockers found (not yet written): B1 WT_PORT=443 makes ?client=ws dial wss://DOMAIN/ (TCP 443, nginx, no /id/ in host mode) since compose.host.yml empties WS_URL (ws-session.ts:27); B2 ufw path: WT_PORT=4433 leaves the live nat rule (ufw-init with MANAGE_BUILTINS=no never flushes nat; iptables-restore -n shown in a netns). Next: evidence page quotes, mutants, CI, findings.md in docs/queue/FIRST-VISIT-443-BUILD-REVIEW/.
2026-12-23 08:52 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. Blind review of PR 727 (`claude/first-visit-443` at b53baacb0). Two blockers, not ready to merge. FIRST-VISIT-443-FIX and its review are appended. Findings: `docs/queue/FIRST-VISIT-443-BUILD-REVIEW/findings.md`.
Holds: the found fault (compose.host.yml empties the server's ports). run.sh was rerun and its three lines repeat. Every RFC 9460, iptables and ufw quote was found verbatim. The deploy tests pass, and 5 mutants of my own were all killed. Nothing outside deploy/ and docs changed.
B1 (read from the code): with WT_PORT=443 the transport file names no ws_url (compose.host.yml sets WS_URL ""). The ws client therefore dials wss://DOMAIN/, which is TCP 443, nginx, and has no /id/ in host mode. So `?client=ws` breaks, and so does a CLIENT=ws deploy. deploy.sh's WebSocket check still passes because it dials :4433. The README and udp-443.md say the opposite.
B2 (shown in a netns with iptables-restore -n): ufw's reload never flushes the nat table (MANAGE_BUILTINS=no). So on ufw, WT_PORT=4433 leaves the live redirect until a reboot, and each reload adds another copy.
Minors: m1 (run.sh shows no 443→4433 transition), m2 (no CI on the branch; the gate stops at the WASM prerequisite here).
For the owner: the port-443 setting works for the picture connection, but turning it on would quietly break the WebSocket fallback. On hosts using ufw, it also can't be switched off without a reboot. Both fixes are small and are queued. Nothing is merged.
