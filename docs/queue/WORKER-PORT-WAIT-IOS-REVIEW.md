state: done
started: 2026-12-26 03:14 UTC
heartbeat: 2026-12-26 03:18 UTC
by: BzB6yHbe
outputs: docs/queue/WORKER-PORT-WAIT-IOS-REVIEW/findings.md (b3da9b607); reviewed claude/worker-port-wait-ios 253304e95, PR 952, not merged

## Resume

2026-12-26 03:17 UTC: read page, rows, code at 253304e95: protocol at ed81b47bd pushed 4 s before run 51876902973; read.txt reproduced; theory quotes checked on safari-7624.2.5.10; 8 mutants of the reader (3 survive); next: gate --quick on the branch, findings, ledger done
2026-12-26 03:14 UTC: claimed; reviewing claude/worker-port-wait-ios 253304e95 (PR 952) blind per §Reviews; next: protocol-before-run, recompute from rows, code and mutants, findings
2026-12-26 03:14 UTC: claimed. Next: the brief.

## Result

Done, blind, no blocker. Ready to merge: claude/worker-port-wait-ios, 253304e95 (PR 952; not merged, as the row says).
Checked: protocol ed81b47bd pushed 4 s before run 51876902973 at that commit; read.txt reproduced byte for byte from
rows.jsonl; every figure recomputed (36 of 36 pairs port slower; nested least in 12 of 12 cells); WebKit quotes re-read
on safari-7624.2.5.10-branch; arms equal but for the path; workflow within the CI rules; 8 reader mutants, 3 survive.
Findings in docs/queue/WORKER-PORT-WAIT-IOS-REVIEW/findings.md: M1 the verdict's size is the median only: 2 of 9 port
visits held slow episodes (4.5–9.9 ms a turn, 4.4–6.8 over the page), none in 18 other visits, and they are the noise
that read frames as "no difference"; the page should say so (text only, the registered verdict stands); m1 the test
misses the port's own range in the noise (a surviving mutant flips the verdict); m2 an unused function; m3 a frame turn's
time includes a 1.2 MB allocation; m4 predictions not scored one by one. Why no fix row: the registered rule and the
decision are unchanged, one run cannot attribute the episodes (≈0.10 by chance, derived), and no simulator time is a
phone's; M1 and the minors go to the row that gathers minors. Gate: stops here at the WASM prerequisite; CI's gate did not run.
Fixtures: one page of two workers, not the viewer; three iOS 26 simulators on one shared Mac runner, one run of 3 rounds.
For the owner: the measurement was done as agreed and its numbers hold; the message channel between workers is slower
every time, usually by about a millisecond, but twice it was several times slower for a stretch, and the page should say that.
