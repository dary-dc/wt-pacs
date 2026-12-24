state: done
started: 2026-12-24 05:48 UTC
heartbeat: 2026-12-24 05:51 UTC
by: PDu9Z9Sh
outputs: claude/work-ledger docs/queue/BY-HAND-NO-INNER-REVIEW/review.md, 94c7568cd; reviewed claude/host-by-hand f5435574f, PR 758

## Plan

Blind review (§Reviews, code) of BY-HAND-NO-INNER's three commits on `claude/host-by-hand` (3911c6233..f5435574f, PR 758).
1. Diff against the brief: INNER and its setting gone; page() HTTP_LISTEN="$LISTEN ssl", TLS_LISTEN H2+cert only, INNER sed gone;
   step 1 port 4433 alone, name check adds visit_report_body; step 6 and §What the proof ran say one listen; §A host whose nginx
   another program manages; by-hand.yml NEW=8d8f81d40, inner out of matrix, ARM64 keeps host 127.0.0.1:8765.
2. Preconditions: 8d8f81d40 in claude/release-v0 holds PR 772, image.yml green there.
3. Claims rerun: read runs 51508537986 / 51509238668 (four jobs green, logs: reports kept, 0 hops); mutants' runs read (or redone on a scratch branch if missing).
4. Nothing outside the brief changed; simpler form looked for; evidence numbers recomputed from raw rows in docs/queue/BY-HAND-NO-INNER/.
5. Merge-onto-target scratch tree: line-doc size, comment budget.
End: "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-24 05:50 UTC: 2026-12-24 05:50 UTC: brief items, runs 51508537986/51509238668 (4 green each), mutants 51508562333 (green) / 51508566901 (red) and raw rows read, all as claimed; preconditions hold (8d8f81d40 in release-v0, image.yml green). Merged scratch onto claude/deploy-from-zero: comment budget, line-doc sizes ok. Next: gate on merged tree, then findings and done.
2026-12-24 05:48 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: `claude/host-by-hand`, f5435574f (PR 758, into `claude/deploy-from-zero`); not merged here.
Every brief item is at f5435574f (INNER gone, one listen `LISTEN ssl`, step 1 4433 alone plus `upstream visit_report_body`, NEW 8d8f81d40,
ARM64 keeps the host's 127.0.0.1:8765); nothing outside the brief changed. Preconditions hold: 8d8f81d40 in `claude/release-v0`, image.yml
run 51487382791 green there. Runs 51508537986 and 51509238668 green on four runners each; from the raw rows, recomputed: under NEW every report
204 (404 with reports 0) and 0 hops to the host's 8765; back on OLD 502 / 200 from the host's 8765 (1 hop, ARM64) / 404, nothing kept; 4.2-4.3 s
stop to healthy; Chromium exact over WT and WS. Mutants read: plain listen kept on 8765 green (51508562333), the old receiver as NEW red at the
first team's report (51508566901). On the merge onto `claude/deploy-from-zero`: comment budget and line-doc sizes pass; the gate stops at its
WASM prerequisite here (log kept); gate.yml does not run on this branch. Minors m1-m4, wording only, for the gathering row:
`docs/queue/BY-HAND-NO-INNER-REVIEW/review.md` (m1: an old receiver's report reaches whatever listens on the host's 8765, not "none").
Limits: CI runners, not a host. No line doc changed: a review with no branch of its own.
For the owner: the by-hand page's change that drops the second local port for visit reports is correct and proven on four machines;
it can be merged as is. One sentence should add that an image older than the release, which the page already forbids, would send a report
to whatever else listens on the host's port 8765.
