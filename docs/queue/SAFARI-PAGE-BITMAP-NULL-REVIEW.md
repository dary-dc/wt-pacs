state: done
started: 2026-12-27 21:11 UTC
heartbeat: 2026-12-27 21:13 UTC
by: s5xujQEo
outputs: docs/queue/SAFARI-PAGE-BITMAP-NULL-REVIEW/findings.md on claude/work-ledger 4fea04325; reviewed claude/safari-paint-three-ways 9f8797117, PR 1071

## Resume

2026-12-27 21:11 UTC: Claimed 21:12. Read the brief, the parent's code diff 5d29092fb..9f8797117 and rows diagnose-52166291258. Next: hooks.js pixels count, the steps arm passing, §9 text, CI run; findings in docs/queue/SAFARI-PAGE-BITMAP-NULL-REVIEW/findings.md.
2026-12-27 21:11 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: claude/safari-paint-three-ways, 9f8797117 (draft PR 1071 into claude/release-v0).
Checked: §9 and the probe were committed (73c3ec55b, 20:22 UTC) before the [diagnose] run 52166291258 (20:26–20:28) that the commit started.
Every case recounted from both images' ways.jsonl (measured): in Safari 27.2, 4 of 4 rounds, WebGL2 and 2D 64 × 64 transferred bitmaps
exist in the worker and arrive null; cloned TypeError, createImageBitmap InvalidStateError, 800 × 563 and viewer's shape UnknownError;
the viewer's record {sent: 800, arrived: "null"} 4 of 4; Chrome 159 all 13 cases arrive grey. The probe rerun here in headless Chromium
(SwiftShader): all 13 arrive grey. "Safari's" holds: a probe with none of the viewer's code loses a 2D bitmap the same way.
No fix, so no mutant owed; the code change is only the record the brief asked for. CI gate 52169011070 green at 9f8797117.
Scope: Safari 27.2 under safaridriver on GitHub's macos-15 and macos-26 images, virtual GPUs, behaviour only; no real Mac or iPhone.
Minors, all wording, for the gathering row (no fix row): m1 §9's pre-registration time reads 20:50, the commit is 20:22;
m2 "throws at transferToImageBitmap" is not shown, the probe's try holds the post too; m3 the result was not one of §9's listed outcomes
(2D's was predicted to arrive); m4 §8's owner choice still offers waiting for the fault to be found. n1, n2 in
docs/queue/SAFARI-PAGE-BITMAP-NULL-REVIEW/findings.md.
For the owner: the earlier finding stands. In Safari on GitHub's Macs, no picture a worker sends reaches the page, even one with none of
our code, so the third way's empty picture is Safari's fault, not ours. The branch is ready for you to merge; four wording slips remain for the clean-up row.
