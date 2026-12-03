state: held
started: 2026-12-03 02:27 UTC
heartbeat: 2026-12-03 02:54 UTC
by: Pz4rwQcr
outputs: claude/fixtures-at-a-glance 8d084f19b (fixes) and cc0e14c61 (docs/lines/release.md); findings and the PR body in docs/queue/FIXTURES-GLANCE-REVIEW/pr-body.md; no PR
## Resume
Held 2026-12-03 09:55 UTC by COORDINATION-CHECK: the release's cutoff (Amendment 8) passed with the PR unopened, and RELEASE-REVIEW
claimed at 09:27, so it cannot merge into claude/eval-release before PR 450. The release goes without `docs/studies.md`
(PR 450's body names it as left out); the review stands, and the coordinator opens and merges the PR after PR 450.
Blocked on the PR only: this session's permission layer refused opening it (POST pulls), not retried. The review is
complete and the gate is green on cc0e14c61. Owed: a session or the owner opens the draft PR from
claude/fixtures-at-a-glance into claude/eval-release with pr-body.md as its body; if the branch and the release tip are
unchanged (cc0e14c61, ca3383225), it merges --no-ff by the rule with this review's verdict (no blocker), unless
RELEASE-REVIEW has claimed by then (Amendment 8: then the coordinator merges after PR 450).
## Result
1. No blocker. studies.md checked against FIXTURES.md §AV1 data and lab/av1/data.json: 96/96 sets, every series and
   file link equals the pin; every main figure matches.
2. Headers of 242 files re-read (pydicom 3.0.1, HTTP ranges); ten viewer links opened in headless Chromium, each shows
   its series and frame count; 298 other links answer.
3. Corrected in place (8d084f19b): ffdm_b is R CC + L CC (not one breast); usrgb_crc is 1 Philips EPIQ 7C + 7 Siemens
   S2000 images from two exams, the view link shows the first only; syn2ds_a* carry their views in ViewCodeSequence;
   dbts_b1 is 3.3x (derived), not "almost four times", a 1080x2400 phone; dbts_c1's side added (R CC).
4. ffdm_d: moved, not withdrawn. Its source published a corrected version 2 on 2026-12-01 ("Corrections were made to
   all files in this Collection. Please note that series instance UID have changed. Version 1 is deprecated."); the
   archive's bucket dropped version 1 while its index v25 still lists it. Said in FIXTURES.md §AV1 data.
5. Quick gate GATE OK in 657 s on cc0e14c61 (contains eval-release ca3383225); 13 skips by name.
6. Fixtures and limits: headers only, up to four files a set, no pixels or digests recomputed; ten of 96 viewer links;
   one 4-vCPU container.
In plain words: the new page of studies is accurate in its numbers; four descriptions were wrong and are fixed; one old
mammography set cannot be downloaded because its publisher replaced it two days ago, and the docs say so. It is ready
to merge but needs someone to open its pull request, which this session was not allowed to do. Owner decisions: none.
