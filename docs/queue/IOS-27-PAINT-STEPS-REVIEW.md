state: done
started: 2026-12-25 18:54 UTC
heartbeat: 2026-12-25 18:58 UTC
by: 5SyPjgbE
outputs: docs/queue/IOS-27-PAINT-STEPS-REVIEW/findings.md at work-ledger 7cf7fe3d1; reviewed claude/engine-fixes-for-the-app 971eb5238, PR 897, not merged

## Resume

2026-12-25 18:54 UTC: claimed. Next: the brief.

## Result

Done, no blocker: docs/queue/IOS-27-PAINT-STEPS-REVIEW/findings.md (work-ledger 7cf7fe3d1). Blind review of the page's
iOS 27.2 sections (7ad54d402) and claude/engine-fixes-for-the-app 971eb5238 (PR 897).
Held: the protocol was pushed (17:28:08) before the code and the run's only run (51822029491); steps.txt rebuilt byte for
byte from the rows; every range, count and the seeded order recomputed; the booted runtime is 24B8117; the code is the
app-features-by-route harness plus the declared ws_url and the scene manifest; CI gate green on 971eb5238.
Minors, no fix row (lab harness and page wording): m1 one 27.2 Safari-control round opened its page three times and its
counted page asked 7 of 8 frames (one read, in theory, from the earlier page's storage; the bound is unaffected), so
"every round asked the server" is not true of it; m2 the protocol heading's 17:40 should be 17:28; m3 the viewer is
release-v0 at 851d5130c, not its tip.
Fixtures and limits as the page's: one iPhone 16 simulator per runtime on GitHub's arm64 macOS runners, the 80-frame grey
series; behaviour only, no time a reader's, nothing of an iPhone's GPU.
For the owner: the iOS 27 test was run as promised, and its numbers check out from the raw logs. One check round in
Safari loaded the page twice by a quirk of the test tool, which the page should mention. It does not change the
answer: the freeze did not show up in the iPhone app's web view on iOS 27.
ready to merge: claude/engine-fixes-for-the-app, 971eb5238 (this row merges nothing).
