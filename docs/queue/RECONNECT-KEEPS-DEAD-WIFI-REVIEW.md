state: done
started: 2026-12-26 01:25 UTC
heartbeat: 2026-12-26 01:35 UTC
by: ZD12viUh
outputs: review only; findings docs/queue/RECONNECT-KEEPS-DEAD-WIFI-REVIEW/findings.md; kept PR 945 at 099f0482b; PR 949 superseded

## Plan

Decided: a blind review of two fixes of one defect; nothing merged (row: "not merged").
1. Read both diffs at their PR heads against their bases (PR 945 at 099f0482b into native-first-version-phone-arm; PR 949 at 1c955b835 into release-v0) and the switch-client code they change.
2. Rerun each branch's switch-client suite; redo each one's mutant (rule taken out) and check its new test fails.
3. Cross-check: run each branch's new test against the other's fix where it can compile (does either miss the other's case: a loss read late, an arrival).
4. Keep the simpler unless the other covers a case it misses, shown by a test; name the other's tests worth taking.
5. Name B3's commit; mark the fix not kept superseded in its status file and PR text (nothing deleted).
Checked by: cargo test -p switch-client on each, mutants, gate --parts lab where it runs.

## Resume

2026-12-26 01:34 UTC: 02:05 UTC: findings pushed 9e3defe42 (945 kept, 949 superseded in its status, B3 on 099f0482b). Next: PR 949's text marked superseded, line doc, ledger done.
2026-12-26 01:26 UTC: 01:40 UTC: plan pushed; both diffs read (945 on native-first-version-phone-arm's switch-client with native.rs; 949 on release-v0's with path.rs/netlink.rs: different lineages). Next: worktrees /tmp/r945 /tmp/r949, cargo test -p switch-client, mutants, cross-test (dark old path with no loss signal on 949).
2026-12-26 01:25 UTC: claimed. Next: the brief.

## Result

Done. Kept PR 945 (claude/reconnect-keeps-dead-wifi, 099f0482b). PR 949 (claude/switch-client-keep-on-lost, 1c955b835) is superseded: its status file and PR text say so, nothing deleted.
Measured in this container (loopback, debug builds, synthetic series): both suites pass (31 of 31, 26 of 26), and each fix's mutant fails its own new test. Then the case that decides it: the old path goes dark at a make-before-break and no loss word follows. 945 passes it. 949 times out at the harness's 20 s (cross-check-949.patch).
949 covers no case 945 misses. 945 is simpler (it removes code), and it does what the product's redial does. 949 also sits on release-v0's older switch-client, not the build B3 runs.
945's cell recomputes from its rows: reconnect A median 0.143 s, 5 of 5. Its page was pushed before the run.
From 949's tests, take its end bound and its wait for a frame in flight (m1, minor). Leaving release-v0's copy as it is costs nothing (m2): the lineage replaces it.
Cost (derived, not run): when Wi-Fi only appears, up to one frame sent twice (1.06×). Nothing is to be done: removing it needs a loss word, which is the failing case. The Wi-Fi-back cells measure it.
B3 runs D1 on 099f0482b; the phone plan says so. Gate --quick --no-browser --parts lab,native passed on 945. The product part did not run here, and neither did CI. The line doc was not touched: that branch is not this row's.
ready to merge: claude/reconnect-keeps-dead-wifi, 099f0482b
For the owner: two sessions fixed the same 30-second stall when Wi-Fi drops. We keep the simpler fix. It asks for everything again on the new connection as soon as that connection opens, so it does not depend on the phone announcing the loss. The other fix stalled when no announcement came.
