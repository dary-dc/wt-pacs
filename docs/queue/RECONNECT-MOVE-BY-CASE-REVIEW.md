state: done
started: 2026-12-26 08:06 UTC
heartbeat: 2026-12-26 08:16 UTC
by: AyVgBmJh
outputs: PR 968 reviewed at e7ea56ac5, not merged; docs/queue/RECONNECT-MOVE-BY-CASE-REVIEW/findings.md

## Plan

Decided: a blind review of `claude/reconnect-move-by-case` at e7ea56ac5 (PR 968), §Reviews for a measurement and for code.
1. Page before the run: the protocol commits (85b270efd, 929c1bea2, 419da1416) are ancestors of 773c7936c, the counted
   run's head, and the run's created_at is after them; the run's rows are those the page names (kinds, 15 rounds, arms).
2. Recompute: an independent reader of the committed raw rows gives each kind x cycle's paired difference, against §9.
3. Page arm: the run's log and the harness show `claude/page-dials-at-change` (a115ef76b) merged into the page build.
4. Interleaving: the rows' order is the seeded shuffle across arms and cycles, not blocks.
5. Arms at their best: the two in-a-fill gaps (back +0.20, both -0.42) read for a cause in the harness, not the arm.
6. §7 corrections checked at the cited lines; harness tests run, one mutant each redone; nothing outside the brief.
7. Line-doc size on a scratch merge into the PR's base. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 08:11 UTC: 08:55 UTC: interleaving checked (plan = seed, rows in plan order, 5 kinds); read.jsonl reproduced byte-for-byte; Rust waits recomputed independently (287 tries, 0 off by >15 ms); verdicts, n, medians recomputed; 13 harness tests pass, 7 mutants caught. Found: §9 both-fill theory (333 ms initial RTT) contradicted by quinn's from_previous for a same-IP IPv4 change; medians are median_low. Next: §7 corrections at their lines, line-doc size, findings.
2026-12-26 08:07 UTC: 08:30 UTC: checked: protocol pushed before run (created 06:06:05 after 06:06:01 push; §8 substance at 85b270efd/929c1bea2/cde130b46); page arm holds a115ef76b's product hunks (identical, run log shows patch applied). Next: interleaving and recompute from tries.jsonl, harness tests and mutants, line-doc size.
2026-12-26 08:06 UTC: claimed. Next: the brief.

## Result

Done, no blocker: PR 968 (`claude/reconnect-move-by-case` e7ea56ac5, into `claude/reconnect-keeps-dead-wifi`), not merged. Findings: `docs/queue/RECONNECT-MOVE-BY-CASE-REVIEW/findings.md`.
Checked: §8 was pushed before counted run 51906920666, which was created 06:06:05Z after the 06:06:01 push. The page arm's patch matches `claude/page-dials-at-change`'s product change line for line, and the job log shows it applied. In every kind the rows run in the seed's interleaved order.
Recomputed: `read.jsonl` reproduces byte for byte. An independent reader matches all 287 finished Rust tries within 15 ms. Every n, count, verdict, median and failure count in §9 matches, and so do the derived figures. §7's numbers are at their cited lines.
Code: 13 harness tests pass, and 7 mutants redone each fail one. The merge onto the base is clean, the line doc is within size, and nothing is outside the brief.
Gate on the scratch merge: `--quick --no-browser --parts lab,native` OK (`gate.log`). The product part and CI's gate were not run.
M1 (not blocking): §9 explains the move's 0.42 s loss when both networks drop in a fill by quinn's 333 ms initial RTT on the new path. Quinn's own code keeps the RTT for a same-address change, which this rig's single NAT makes. So the loss has no cause on file. The verdict stands without it, but the recommendation should rest on the saving alone.
m1–m3 are wording: a median that is the lower median, two queue-row names in `docs/`, and "no cell decides" at silent. Left for the minors row.
No line doc was changed: a review here has no output branch.
For the owner: the comparison was run as registered, and its numbers hold when recomputed. Reconnecting first is supported. The only caveat is that the one case where moving looked worse has no explanation yet.
ready to merge: claude/reconnect-move-by-case, e7ea56ac5
