state: done
started: 2026-12-22 00:28 UTC
heartbeat: 2026-12-22 00:44 UTC
by: mWLaHxgj
outputs: claude/port-change-ipv6, 517c43bc9, PR 609

## Resume

2026-12-22 00:43 UTC: Run 50935843171 done: every cell as predicted (rows on ledger 123ed7c6e); results 517c43bc9. Next: gate, draft PR into claude/server-port-change-window-review, ledger.py done.
2026-12-22 00:31 UTC: Pushed: tests a2eaa54e4, protocol 20f8d682f (evidence §IPv6), workflow 4a427f523. Next: wait for the ipv6-port-change run on claude/port-change-ipv6 (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/port-change-ipv6), fetch the artifact, write results.
2026-12-22 00:28 UTC: Taken 00:30. Container kernel has no IPv6 (AF_INET6 socket: Errno 97, also inside unshare -rn). Next: workflow on claude/port-change-ipv6 running the port-change tests on a real [::] socket on a GitHub runner.
2026-12-22 00:28 UTC: claimed. Next: the brief.

## Result

Done: PR 589 is complete as scoped. On a real `[::]` socket (GitHub ubuntu-24.04 runner, loopback; the container has no IPv6, not even in a namespace: Errno 97), run 50935843171 at 4a427f523, every cell on its prediction (protocol pushed first at 20f8d682f):
* with the fix, an IPv4 client (seen as ::ffff:127.0.0.1) keeps its window on a port-only change 5 of 5; without it, reset to 12 000 B 5 of 5;
* a move to a new address resets the window 5 of 5, IPv4 (127.0.0.2) and IPv6 (::1 -> fd00::2), with and without the fix;
* an IPv6 client's port-only change resets it 5 of 5, quinn's upstream choice (RFC 9000 §9.4 allows either).
Mutants of the patch killed as predicted. Fixtures: one runner, loopback, Cubic, no NAT, no phone, no time quoted.
Outputs: four tests (ignored without IPv6), lab/port-change/run.sh, workflow ipv6-port-change.yml (this branch only), evidence §IPv6, design Decided row, transport line doc; raw rows docs/queue/PORT-CHANGE-IPV6/rows/; gate by hand (WASM prerequisite missing here) in gate.log.
In plain words: the fix behaves on a machine with real IPv6 exactly as on the imitation; phones on IPv4 keep their speed when the carrier changes their port, and any real move still starts over.
Owner decision (optional): whether an IPv6 client's port-only change should keep its window too; a one-line change to the same patch; left as quinn has it.
