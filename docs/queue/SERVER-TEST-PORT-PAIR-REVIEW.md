state: done
started: 2026-12-26 00:23 UTC
heartbeat: 2026-12-26 00:40 UTC
by: fXQtZGJE
outputs: claude/work-ledger docs/queue/SERVER-TEST-PORT-PAIR-REVIEW/; reviewed claude/server-test-port-pair 4ced36228, PR 946

## Resume

2026-12-26 00:35 UTC: Findings pushed (no blocker; m1-m3). Next: read CI gate (product) on PR 946 head 4ced36228, then ledger.py done.
2026-12-26 00:26 UTC: Forced real cause (ephemeral range 40000-40019, TCP held on even ports): before 8/20 red AddrInUse, after 20/20 green (force.tsv); both mutants red; BINDS=2 survives. Next: full server tests on after, CI run 51868194282 + runs.tsv, gate, findings.
2026-12-26 00:23 UTC: Claimed; reviewing PR 946 (4ced36228 vs f238db911). Next: build both trees (/tmp/rv-after, /tmp/rv-before), rerun forced test + mutants, read run 51868194282 and runs.tsv, write docs/queue/SERVER-TEST-PORT-PAIR-REVIEW/findings.md.
2026-12-26 00:23 UTC: claimed. Next: the brief.

## Result

Done. No blocker. Ready to merge: claude/server-test-port-pair, 4ced36228 (PR 946), into claude/release-v0; this row merged nothing.
Forced on the product path (measured, behaviour): ephemeral range narrowed to 40000-40019, TCP held on its even ports,
`a_websocket_session_of_a_paired_view_reads_the_exact_file` 20 runs per tree, interleaved: before f238db911 8/20 red,
each `Address already in use` on a held port's WebSocket listener; after 0/20 red. Fixture: one cloud container,
Rust 1.100.1, a range no host has; the rate is the forced one's, not a gate's.
New test green; mutants one-bind and never-taken red; BINDS 8 to 2 survives (not needed).
200 runs read: run 51868194282 on 7897d5912 (protocol in its tree); artifacts re-downloaded equal the committed rows
as a set, 400 green, alternation as the workflow says; 1.5 % bound right.
Nothing else changed: the only product line is `Clone` on ServeConfig; the product's bind untouched. No simpler form.
Server tests green here; gate --parts lab,native OK (5 steps skipped for missing tools); CI's gate on PR 946 green
(product, lab, native, deploy). Minors m1 (runs.tsv sorted, run order only in artifacts), m2 (a test message), m3
(protocol by its runner, allowed here): docs/queue/SERVER-TEST-PORT-PAIR-REVIEW/findings.md.
For the owner: the fix is right and small: only tests retry, and when the clash is forced it breaks the old code 8
times in 20 and the new code never.
