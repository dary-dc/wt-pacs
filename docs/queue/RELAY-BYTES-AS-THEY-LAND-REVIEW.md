state: done
started: 2026-12-28 01:39 UTC
heartbeat: 2026-12-28 01:46 UTC
by: YvirFn7x
outputs: claude/work-ledger 95f5204546 docs/queue/RELAY-BYTES-AS-THEY-LAND-REVIEW/; reviewed claude/relay-bytes-as-they-land 21389c6573, PR 1085

## Resume

2026-12-28 01:42 UTC: 2026-12-28 01:42 UTC: tests 4/4 at 21389c6573; mutants: whole-envelope patch fails 3/3, per-chunk outbox fails interleave (+before-whole), cut-short check off fails its test; counts recomputed from rows.jsonl and relay logs, match; next: workflow, named-link.sh, line-doc size on merged tree, findings
2026-12-28 01:39 UTC: claimed. Next: the brief.

## Result

Done, blind: no blocker. ready to merge: claude/relay-bytes-as-they-land, 21389c6573 (draft PR 1085 into `claude/iphone-scheme-check-stall`, which it already contains); not merged, as the row says.
Tests 4 of 4 pass. Mutants redone: the whole-envelope patch fails all three new tests; each 64 KiB as its own outbox item fails the interleave test; the cut-short check turned off fails its test.
The code gives frames no way to interleave: the writer drains one frame's channel before it takes the next item.
Run 52198496693 (at `ea28b7ced`, protocol pushed at 00:37 UTC, before the run at 00:56) recomputed from its rows, logs and path samples. Every figure matches:
* short visits 1 of 12 in each arm (visit 19: 3 of 56; visit 20: 41);
* sessions 24 and 22, closed with a frame in flight 12 and 10;
* frames over 3 s from head to page 8 and 1;
* RTT peaks 2.4 and 3.2 s;
* 1.06× and 1.14× sent for each byte carried.
The seeded arm order reproduces all 24 visits.
Fixtures: the iOS 27.2 simulator on one `xcode-27` runner, 24 visits, one saturation episode; behaviour only.
Gate `--quick --no-browser --parts lab` OK. The full gate needs wasm-pack, absent here; CI's gate does not run on this base.
Minors m1 and m2 are in `findings.md`, for the row that gathers them. m1: the outbox bound of 64 limits the claim that a queued frame still drains its stream. m2: a server reply now waits behind a frame still arriving.
For the owner: the change makes the test relay pass each picture to the page as it arrives, instead of waiting for the whole picture first. I checked that the new tests catch the old behaviour and that pictures never get mixed together. I also recounted the test run from its raw records, and every number in the write-up is right. The fix works, but it did not stop the one failed visit, which came from the test machine being overloaded. The write-up already says that.
