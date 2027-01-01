state: done
started: 2026-12-31 23:37 UTC
heartbeat: 2027-01-01 00:49 UTC
by: ZevbRWhG
outputs: claude/list-a-stream-each 931ae8f70d, PR 1112 (draft, into claude/ordered-list); ledger docs/queue/LIST-A-STREAM-EACH/page.md 357ce64e11

## Resume

2027-01-01 00:48 UTC: 01-01 all four steps pushed (931ae8f70d branch, 39237e2f7a ledger); running the gate; next: PR 1112 body, done
2027-01-01 00:46 UTC: 01-01 block 4 done, 96 rows at 6ca2dab503; next: read (fresh_tail.py, stream_each.py, recount.py), restate the verdict, line doc, gate, PR
2027-01-01 00:40 UTC: 01-01 block 4 running, rows pushed at b6c39ebd4c; resume: rerun BLOCK=4 only for rounds missing, then fresh_tail.py
2027-01-01 00:31 UTC: 01-01 block 4 running, rows pushed at 9b9880dab4; resume: rerun BLOCK=4 only for rounds missing, then fresh_tail.py
2027-01-01 00:22 UTC: 01-01 block 4 running, rows pushed at 5991e7eae7; resume: rerun BLOCK=4 only for rounds missing, then fresh_tail.py
2027-01-01 00:12 UTC: 01-01 block 4 running, rows pushed at 3a8bddcdfc; resume: rerun BLOCK=4 only for rounds missing, then fresh_tail.py
2027-01-01 00:03 UTC: 01-01 block 4 running, 30 of 96 rows pushed at d4f0af139e; resume: rerun BLOCK=4 only for rounds missing, then fresh_tail.py
2026-12-31 23:54 UTC: 01-01 block 4 running; first rows pushed at 0117d9e071; resume: rerun BLOCK=4 only for rounds missing from stream-each-fresh.jsonl, then fresh_tail.py
2026-12-31 23:54 UTC: 01-01 block 4 running; rows pushed at 0117d9e071; resume: rerun BLOCK=4 only for rounds missing from stream-each-fresh.jsonl, then fresh_tail.py
2026-12-31 23:43 UTC: 01-01 block 4 running (started 23:43, ~62 min, 96 visits) on 0e2ad6c1fb; rows lab/want-message/rows/stream-each-fresh.jsonl pushed as they land; resume: rerun BLOCK=4 for rounds not yet in the rows, then fresh_tail.py, §verdict restated, line doc, PR into claude/ordered-list
2026-12-31 23:42 UTC: 01-01 steps 1-3 done, prereg pushed 0e2ad6c1fb (branch) / e363114155 (ledger page); next: fixtures (series.mjs target/fx/dbts + pack-series), then BLOCK=4 FX=target/fx lab/want-message/stream-each.sh (rows stream-each-fresh.jsonl, rounds 300-323), read with fresh_tail.py
2026-12-31 23:38 UTC: 01-01 step 1 done (manifest repinned, ec8af1e5fc); next step 2: sendList takes the waiting list after the open resolves, test uni:3, mutate; then step 3 doc corrections, step 4 prereg then FLICK c725 1/3 % L,S rounds 200-223
2026-12-31 23:37 UTC: claimed. Next: the brief.

## Result

Done 2027-01-01 on `claude/list-a-stream-each` (PR 1112, draft, into `claude/ordered-list`, not merged), tip `931ae8f70d`.
(1) `manifest.sha256` repinned (`ec8af1e5fc`); (2) `sendList` takes the newest list when the open resolves, so only the
newest is sent as WIRE.md says; `aSlowOpenIsNeverOvertaken` wants `uni:3`, the old take-before-open mutant fails it
(`5d31e190bb`, repinned); (3) TWO's L held 88–116 ms from its own write, r40 0 % L n 4 (p50 1518), the tail and the
owner's "5 of 40" restated as one-seed-dependent, in place in the evidence page and the ledger's `page.md`;
(4) pre-registered (`0e2ad6c1fb`, ledger `e363114155`) before its first visit, then run: FLICK c725 1 % and 3 %, L and
S, 24 fresh-seed rounds each, 96 visits, none failed (rows `stream-each-fresh.jsonl` at `6ca2dab503`). **Refuted:** a
frame late L 1/48, S 0/48 (p 0.50; predicted 10–15 % on L); held L 5/48, S 3/48 (S's by its own loss, as read). Pooled
over every own-seed round: held 11/75 against 3/75 (p 0.023), a frame late 3/75 against 0/75 (p 0.12). Verdict
restated: the stream per list is **not proposed**; the one ordered stream stays. Recount by the review's `recount.py`
agrees. Fixtures: one padded `dbts_b1`, c725 only, a relay in a 4-core container, headless Chromium, no phone.
Gate: the full run stops at the WASM prerequisite here (not built, would need installing); TS tests, tsc, pin, comment
budget and line-doc size run by hand, green (`gate.log`). CI not run (PR not into `claude/release-v0`).
For the owner: nothing to decide unless you want the carrier anyway; the evidence now says a reader would not see it.
