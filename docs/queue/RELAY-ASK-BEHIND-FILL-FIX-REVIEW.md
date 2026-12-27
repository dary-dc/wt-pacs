state: done
started: 2026-12-27 02:04 UTC
heartbeat: 2026-12-27 02:10 UTC
by: UDVYj2x5
outputs: claude/work-ledger 4ed8213d8: docs/queue/RELAY-ASK-BEHIND-FILL-FIX-REVIEW/findings.md; ready to merge claude/relay-forward-as-read 6d57653c3, PR 1017 not merged

## Resume

2026-12-27 02:08 UTC: code checked: tip passes 4+5 probes, base and 3 mutants fail the ask-first test, lock-per-message mutant caught only by probe_two_whole_fills (m1); probes on ledger; next: rerun 3 rows recomputed, findings
2026-12-27 02:04 UTC: claimed; reviewing claude/relay-forward-as-read 6d57653c3 in /tmp/rv; next: crate tests on the tip, the new test on 1f27e25e1 and on mutants, FoD/several-streams order tests, rerun 3 rows recomputed
2026-12-27 02:04 UTC: claimed. Next: the brief.

## Result

Done 12-27, blind: no blocker. Ready to merge: claude/relay-forward-as-read, 6d57653c3 (PR 1017, draft, into claude/relay-first-picture). Not merged.
Fixtures: this container, loopback, the crate's test server and page; behaviour and order only. Every variant ran 3 interleaved rounds in a seeded order.
The ask-first test passes on the tip 3/3. It fails 3/3 on 1f27e25e1's code and 3/3 on two mutants (every stream as it lands; inverted). Reading the opening whole fails the two earlier tests.
The review's probes all pass on the tip. A FoD message during a fill reaches the page first (m1 of the earlier review answered). With several streams, the ask and the FoD go first and each fill goes whole in the order it ends. A later envelope on the opening's stream is read whole. Asks and FoD wait only behind the opening's rest. Three of these probes fail on 1f27e25e1.
Rerun 3's table recomputed from the committed rows matches every number: the tail 8/12/36/10 ms; read to send 0; dial to last byte +202/-182/+161/+160; first picture -117/-320/-76/+143; fills. The relay's page order equals its read order in all 4 visits.
Only lib.rs changed outside docs. Clippy and fmt show nothing new. A scratch merge onto the base has no conflict, and the line docs are within size. Run 52038967489 is green. scripts/gate.sh was not run (no wasm-pack here), and no CI gate runs on this base.
m1 (test gap): a mutant that takes the page lock once per message passes all 4 crate tests; the probe of two whole fills at once catches it. m2 (wording): the evidence's §The change still names forward_envelope. Both are for the minors-gathering row; no fix row.
Findings, probes and the mutant table: docs/queue/RELAY-ASK-BEHIND-FILL-FIX-REVIEW/. The line doc was not touched: the output branch is the author's.
In plain words: the fix does what it claims. A picture the reader jumps to while the series loads now reaches the page before the background picture still arriving, and the first picture keeps its gain. The numbers in the write-up are what the raw logs say. One small test is missing, for two pictures arriving at the same moment.
