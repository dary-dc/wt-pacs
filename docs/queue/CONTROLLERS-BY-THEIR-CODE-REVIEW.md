state: done
started: 2026-12-26 01:37 UTC
heartbeat: 2026-12-26 01:47 UTC
by: H2eifMmv
outputs: claude/work-ledger, findings.md; PR 939 reviewed, not merged

## Plan

Blind review of PR 939 (`claude/controllers-by-code` at `ba1c2db59`, `docs/transport/controllers-in-code.md`); this session wrote none of it.
1. Fetch the sources at the page's §0 commits: quinn-proto 0.11.19 crate (checksum as `scripts/patch_crate.sh`), quinn tags/branches/PR heads, noq and PR 936, the seven other stacks, the drafts and RFCs.
2. Re-read every cell of §1, §2.1-§2.5, §4, §5 at its file:line; mark each confirmed / corrected / refuted.
3. An advocate for quinn as it is (0.11.19 BBR, and quinn with Cubic): the strongest case the page leaves out or overstates.
4. Findings file `docs/queue/CONTROLLERS-BY-THEIR-CODE-REVIEW/findings.md` on the ledger: blockers (a wrong cell that moves §6 or §7), minors.
5. Blockers append a fix row and its review to the queue file; none: "ready to merge: branch, commit" (not merged, per the row).
Checked by: every cell's verdict carries the file:line read here.

## Resume

2026-12-26 01:42 UTC: §0-§2.3, §4, PR pages, advocate checked (notes.md); waiting on §2.4 and §2.5/§5 checks; next: findings.md, verdict, done
2026-12-26 01:41 UTC: §0, §1, §2.1, PR pages checked (notes.md on the ledger); next: §2.3 ours, §4 diffs, subagents' §2.4/§2.5, advocate, findings.md
2026-12-26 01:37 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26, with 2 blockers and fix rows appended. This blind review covered PR 939 (`claude/controllers-by-code` at `ba1c2db59`). Findings: `docs/queue/CONTROLLERS-BY-THEIR-CODE-REVIEW/findings.md`; cell-by-cell notes beside it.
- Holds (source, re-read at §0's commits, crate checksum matched): every quinn 0.11.19 BBR defect in §1; the upstream patch counts and the 3101/3102 conflict; the BBRv3 code cells; every other stack's default, filter, thresholds and cited lines. Verdict points 1, 2, 4 and 5 stand.
- B1: the page quotes the PR threads one-sidedly. The same policer table shows all three controllers reaching 95-100 % of the policed rate, so the cost there is bytes resent (≈2× sent per byte needed), not the reader's speed. A user measured the old BBR beating BBRv3 on live video at 0.5 % loss; the page leaves that out. The "maintainer measured" figures are an LLM-assisted review, and the 2× pacer figure was disputed the same day.
- B2: three derived claims are not in the code. Cubic after idle grows at most one MTU per ACK, with no burst. In BBRv3, ProbeRTT does run when its timer expires during an image. Startup ends after one to three images, not "across images". The "restart from idle" claim holds for 4 of the 7 stacks.
- m1-m8: Cubic's line numbers (all wrong for 0.11.19), quotes that are not verbatim, PR 2798 closed, draft-07 section numbers and names, the s2n-quic HyStart++ cell, and test counts.
- Advocate for quinn as it is: our own adoption rows (ranked streams helped in 18 of 30, cost in none), BBR's loss-blindness winning on random loss, and policer throughput parity. No page says the unpatched BBR works well.
- Action: CONTROLLERS-BY-THEIR-CODE-FIX and its review appended. CONTROLLER-DECISION now also needs the fix review. Line doc not touched (not this row's branch). Not merged. CI did not run.
For the owner: the code reading is right. quinn's BBR really does mis-measure bandwidth, never forgets its maximum, and ignores loss and its own pacing rate. But the page leaves out the evidence on the other side. Under a policer every controller kept full speed, so the cost is the bytes resent, not the reader's speed. And one user found the old BBR better than the new BBRv3 for live video on a lossy link. The fix row adds these, so the controller decision weighs both sides.
