state: done
started: 2026-12-26 14:14 UTC
heartbeat: 2026-12-26 14:17 UTC
by: jecX9kE6
outputs: findings: docs/queue/SERVER-REFILL-WHEN-BUSY-REVIEW/findings.md (ledger ae6b3de68); fix row SERVER-REFILL-WHEN-BUSY-FIX appended

## Plan

Blind (by: hVgLVLjK wrote the work; this session jecX9kE6). §Reviews for a measurement, on claude/server-refill-when-busy 3faff9b64:
1. Page before the first counted run: 8f75d4c4c (protocol) and the run-2 amendment (d37f0185e) both older than the CI runs' head commits.
2. Rows are what the page says: arms, N, links, interleaving seed, 96 visits; recompute summary.txt from rows.jsonl with summary.py and by hand.
3. Theory recomputed: budget.py's table, the ratios quoted (0.89-1.78) against the ADR's figures.
4. Claim inside fixtures: one runner, 2 cores, no device miss, no quota, no loss; the edge named.
5. Each arm at its best; lab code (client, run.sh, summary rule test, its mutant) read; nothing in server/ changed.
6. Result: findings file docs/queue/SERVER-REFILL-WHEN-BUSY-REVIEW/findings.md; blockers append fix rows; else "ready to merge: branch, commit".

## Resume

2026-12-26 14:16 UTC: 2026-12-26 14:35 UTC: read page, rows (= CI artifacts of both runs), summary.py rerun (same), budget.py (same), quinn-proto quotes verified, rule test passes. Next: svg, mutant of the rule test, findings.md, fix row.
2026-12-26 14:14 UTC: claimed. Next: the brief.

## Result

SERVER-REFILL-WHEN-BUSY-REVIEW done 2026-12-26: blind review of claude/server-refill-when-busy 3faff9b64 (PR 993). Findings: docs/queue/SERVER-REFILL-WHEN-BUSY-REVIEW/findings.md on the ledger.
Held: the protocol (8f75d4c4c) and the amendment (d37f0185e) were pushed before the runs that counted. The committed rows are byte-identical to both CI artifacts. summary.py and budget.py reproduce every table cell. The quinn-proto 0.11.19 quotes are verbatim. Four mutants of the rule's test each fail it. Nothing under server/ changed.
B1 (blocker): §6 claims the verdict on 1–40 ms and 20–1 000 Mbit/s, but §5 finds the lan cell host-bound at one session (846 of 1 000 Mbit/s). The cell tests the host, not the bound: a claim past saturation.
Minors m1–m5: the cancelled third CI run goes unreported; the rows' cwnd field is the client's own; the device-miss figures need their ADR scope; quinn's default controller is Cubic, not BBR; "seconds" for today's buffer should be 78–700 ms on most links.
Appended: SERVER-REFILL-WHEN-BUSY-FIX (doc edits only, no rerun) and its review. Not ready to merge.
Gate: the comment budget passes. scripts/gate.sh stops at its prerequisites here (no transport WASM). CI's gate did not run. The line doc was not touched: it lives on the author's branch.
For the owner: the measurement is sound and its answer stands. A small pile of unsent bytes did not leave the link idle more often than today's 10 MB, on 2–40 ms links, until the test server's cores were full. One overreach needs fixing. The page also claims the 1 Gbit/s, 1 ms case, but the test machine could not even fill that link with one reader, so that case tested the machine, not the idea. It stays open, beside the slow-disk case.
