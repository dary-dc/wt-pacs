state: done
started: 2026-12-05 17:46 UTC
heartbeat: 2026-12-05 18:08 UTC
by: BuKExqAX
outputs: findings in this file; rows, logs and the matrix script in docs/queue/LOSSLESS-BACK-M2-REVIEW/ (rows-a.txt, logs-a/, rows-b.txt, logs-b/, matrix.sh; the probe is the row's docs/queue/LOSSLESS-BACK-M2/press.mjs, unchanged). Read: claude/lossless-back 873c593f4..6e822654a. Nothing merged, nothing pushed to that branch.
## Resume
2026-12-05 18:08 UTC: done. Next for the branch: RELEASE-1207 may take it; its line entry's "Owed: LOSSLESS-BACK-M2-REVIEW" is now done (to be said when the branch is gathered).
2026-12-05 18:00 UTC: set A done (rows-a.txt, logs-a/: stop 10 once, then 10, 60, 300 s; WAIT 60): parent fails both pressed slices within ~1 s of each press every time; fix lossless +1.8/2.5, +31, +5.2 s. Set B (300, 60, 10, WAIT 200) running into /tmp/claude-0/rv/rows.txt and logs/. Next: findings and result.
2026-12-05 17:56 UTC: both new controller tests fail on the parent (69/71); my ten mutants of #wait, quality and show all killed (one by hang). Browser: press.mjs (the row's, unchanged, read from docs/queue/LOSSLESS-BACK-M2/) with matrix.sh here; server built to /tmp/claude-0/tgt, arms /tmp/claude-0/arm-parent (873c593f4) and /tmp/claude-0/lb (6e822654a), dist and dev cert copied; round 2 (10, 60, 300 s, WAIT 60) running, then round 1 (300, 60, 10, WAIT 200).
2026-12-05 17:49 UTC: read the diff 873c593f4..6e822654a; unit tests pass on the tip; new controller test fails on the parent; mutants running (my own, in a worktree of the tip). Next: mutants' results, docs check, then the browser press probe (docs/queue/LOSSLESS-BACK-M2/press.mjs) rerun.
Claimed. Next: read the brief and LOSSLESS-BACK-M2's status, review claude/lossless-back from 873c593f4 to 6e822654a.
## Result
**No blocker, no major.** M2, m1 and n1 of LOSSLESS-BACK-REVIEW are closed as the brief asks; two nits.

* **Tests fail without the change** (*measured*): on the parent's `controller.js` the two new controller tests fail (69/71 pass); on the tip all pass, and `downloader.test.mjs` passes.
* **My own mutants, all killed**: controller (10): no `waiting` flag; no re-ask timer; `#fetching` kept in `#wait`; the loss reported at each loss; a refusal treated as lost; no ask on a step (killed by a hang); no `waiting` event in `#wait`; `quality` never `waiting`; `waiting` never cleared; no `waiting` on a step to an unpaintable slice. Downloader (3): doubling on any error, a 160 s cap, tripling.
* **Code** (`client/view/controller.js` `#fetchExact`, `#wait`): every lost exact ask now waits; a refusal or a failed check still fails the slice; one own ask in flight is kept (`#askedAhead`), a press beside it. A pressed slice never shown exact keeps its view frame in the want (`store.exactSlices` is set only on a checked exact frame), so the grey *Not ready* sits over its view picture. Nothing else touched.
* **Browser** (*measured*, the row's `press.mjs` rerun, parent `873c593f4` and tip `6e822654a` side by side; set A: stop 10 s, then 10, 60, 300 s, WAIT 60 s; set B: 300, 60, 10 s, WAIT 200 s; the row ran 10, 60, 300 then 300, 60, 10):

| stop | parent, both pressed slices | tip, both slices lossless after the server returned (A, B) | row's (round 1, round 2) |
| --- | --- | --- | --- |
| 10 s | failed 1.0 to 1.1 s after each press, every run; never asked again | +1.8 and +2.5 s (A), +1.6 s (B) | 1.0, 0.5 s |
| 60 s | the same | +31.1 s (A), +34.7 s (B) | 33.3, 29.8 s |
| 300 s | the same | +5.2 s (A), +3.1 s (B) | 5.2, 2.0 s |

  Tip: labels *optimal > asking > waiting > lossless*, one status-line report per slice, 4 to 14 exact asks per slice. The row's result reproduces.
* **Open, not a finding of this change** (*measured* in `logs-a/r2-60-fix.txt`, *derived* from the throttle rule `docs/ARCHITECTURE.md` §Re-dial and re-issue quotes): the 60 s stop's ~31 s is two browser holds: a dial started at 54.5 s with a 20 s deadline was held past the server's return and ended by that deadline at 75.5 s, wasted; the next opened at 91.0 s after a 14.5 s hold. The doubling deadline (LOSSLESS-BACK) can end a dial the throttle would have let through. Asking less often while down, or not ending a held dial once the deadline has grown, could shorten it; neither is built nor measured. LOSSLESS-BACK-REVIEW measured 12.0 and 4.2 s for this stop with one slice asking.
* **n1**: `client/README.md` §Optimal quality and `docs/client/design.md`'s 12-04 row still lead with "is never shown as its view"; for a slice pressed during an outage the last picture *is* its view, under the grey label (the README says so two sentences later). "never failed back to its view" is what is meant.
* **n2**: `docs/lines/client.md` on the branch says "Owed: LOSSLESS-BACK-M2-REVIEW"; now done.

Fixtures and limits: headless Chromium (Playwright's), one 4-core cloud container, loopback, `us_cine_smoke` (3 HTJ2K frames) on series-server built here; the product's controller and downloader, decode off, the exact frame's check stood in once its bytes arrived. Not run: the page, a DBT series, a phone, a real link, other browsers; the gate (the row's `gate.sh --quick` on `6e822654a` is green, `docs/queue/LOSSLESS-BACK-M2/gate.log`); this review ran the two touched test files only.

**For the owner, in plain words.** The change does what your rule asks. Before it, if you pressed *Lossless* while the lossless server was down, the viewer gave up after a second and showed the AV1 picture in red with the button back. Now the slice keeps its picture, says *Not ready, lossless asked again when connected*, and keeps asking while you are on or near it. I switched the server off for 10 seconds, 1 minute and 5 minutes, old and new code side by side: the old gave up on both pressed slices every time; the new showed both lossless 2 to 35 seconds after the server came back, the same as the worker found. The slow case, after a 1-minute outage, is Chrome holding back reconnections after many failures, and our own timeout then cutting one of those held attempts short; that could be improved later but is not caused by this change. Two wording nits, nothing to decide.
