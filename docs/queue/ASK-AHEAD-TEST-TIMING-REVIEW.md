state: done
started: 2026-12-25 01:18 UTC
heartbeat: 2026-12-25 01:34 UTC
by: gyfBGvc2
outputs: review of claude/ask-ahead-test-timing 6a9d9f8fe, PR 852; findings on claude/work-ledger

## Plan
Blind review of claude/ask-ahead-test-timing 6a9d9f8fe (PR 852) against its brief, §Reviews (code).
1. Read the diff: the quinn-proto patch (requeue on set_priority), the patch plumbing (build.rs, patch_crate.sh), the replaced test, docs.
2. Rerun the claims: the new test under the full `cargo test -p series-server`, several runs; alone.
3. Redo the mutant: drop the patch (and one wrong-rank mutant), the test red.
4. Check the patch's correctness against quinn-proto 0.11.19's pending-stream queue (no duplicate entry, no lost stream).
5. Nothing outside the brief changed; a simpler form looked for (e.g. rank set before the header is written, no patch).
6. Docs: evidence file's labels, fixtures, the corrected claim in place; line-doc size on the merged tree.
Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-25 01:21 UTC: alone x5: 1-2 of 48 begun (claim holds); docs read: m1 patched/quinn-proto/Cargo.toml header omits the new patch; 12 full-suite runs in progress (scratch eprintln BEGUN in server.rs, not committed); next: mutants (patch removed; reinsert dropped), findings
2026-12-25 01:19 UTC: diff read (patch, plumbing, test, evidence); patch checked against quinn-proto 0.11.19 source; next: build, rerun the new test alone x5 and full suite x10, mutants (patch removed; reinsert dropped)
2026-12-25 01:18 UTC: claimed. Next: the brief.

## Result

Done 12-25. No blocker. ready to merge: claude/ask-ahead-test-timing, 6a9d9f8fe (PR 852 into claude/exact-own-file; not merged, per the row).
Checked against quinn-proto 0.11.19's source: the patch re-ranks a queued stream once, loses and doubles none; applies; 0.11.19 is the newest release, no upstream fix to take.
Rerun (measured, one 4-vCPU container, the test's 48-fill quinn-client fixture): fill streams begun when the ask ended 1-2 alone (5 runs), 1-3 in 12 full-suite runs, all green.
Mutants redone: patch removed 37-39, red 3/3; stream not reinserted, red 2/2. Raw rows recompute to the evidence page's tables.
One other failure in 12 full-suite runs: the known half-RTT flake (fix fd26e28a2 not in this base), not reachable by the patch.
Minors m1-m4 (a Cargo.toml comment, the alone row's 7 vs 8, line-doc pointers, no product-level test of Media::send's order): docs/queue/ASK-AHEAD-TEST-TIMING-REVIEW/findings.md.
Gate --quick --no-browser stops at prerequisites (no WASM build here); comment budget, line-doc size ok; CI did not run (stacked PR, 0 checks). Line doc not edited: no output branch, transport.md is 1 byte under its limit.
For the owner: the fix is a small, correct change to the network library so a frame the reader jumps to really goes out first; the reviewer reran its test and broke the fix on purpose twice, and the test caught both.
