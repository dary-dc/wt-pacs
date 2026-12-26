state: done
started: 2026-12-26 03:35 UTC
heartbeat: 2026-12-26 03:40 UTC
by: zvcYWZrp
outputs: reviewed PR 957 at 1b8a235f6 (not merged); findings docs/queue/VIEWER-SCROLL-FRAMES-IOS-REVIEW/findings.md at d62f77a74

## Plan

Decided: whether `claude/viewer-scroll-frames-ios` at `1b8a235f6` (PR 957, into `claude/viewer-scroll-hold-fix`) is ready to merge; blind, §Reviews; not merged.
Checks, in order: (1) the page and its amendment pushed before the counted run (commit times against run 51883261759's head and start, from the API);
(2) the rows are what the page says (arms, order by the seed, 27 visits, the still arm's paints off); (3) every figure of Results recomputed from
`rows.jsonl` by a reader written here, not `frames_read.py`; (4) the claims inside the fixtures, theory and measured labelled, the WebKit quotes
checked verbatim against `6cd733493799`; (5) no arm below its best (does `still` remove only the canvas's commit); (6) code: the new reader's
tests rerun and mutated, the workflow as §Rules *CI machines*, nothing outside the brief changed, the simpler form looked for; the gate as far as
this container runs it; the line doc's size on the merged tree. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 03:35 UTC: plan pushed. Next: checks (1)-(6) on claude/viewer-scroll-frames-ios at 1b8a235f6
2026-12-26 03:35 UTC: claimed. Next: the brief.

## Result

Done, blind (§Reviews), not merged. Ready to merge: `claude/viewer-scroll-frames-ios`, `1b8a235f6` (draft PR 957 into `claude/viewer-scroll-hold-fix`). No blocker.
Checked: protocol `62266fcde` and amendment `3535fcdcf` pushed before counted run 51883261759 (at `3535fcdcf`, started 02:21:16); rows byte-identical to the run's artifact; `read.txt` reproduces; arm and phase orders match their seeds in all 27 rows; every figure of §Results recomputed by an independent reader (`docs/queue/VIEWER-SCROLL-FRAMES-IOS-REVIEW/recompute.py`); the WebKit quotes are verbatim at `6cd733493799`; six mutants of `frames_read.py` killed; the workflow keeps §Rules *CI machines*; nothing in `client/` or `server/` changed; merged tree clean, line doc 7 681 bytes.
Minors (`findings.md`): m1 the verdict and plain prose put the slowdown on "the scroll itself", but the empty page gets the same scripted events and does not slow: it is our viewer's other work while scrolling (the window pass kept by `still` included), not the drawing; m2 the paired middle values are −21 and −8, not −8 and +10; m3 the worker-direct path holds only while nothing needs the placeholder's frame buffers.
Gate: could not run here (the WASM client's build missing, nothing installed); CI ran no gate on `1b8a235f6`.
Fixtures: three iOS 26 simulators on one shared Mac runner, scripted events, `dbts_a1` on demand; no time is a phone's.
For the owner: the test that said our drawing does not cause the slower refresh rhythm while scrolling on the iPhone simulator holds up: the data are what the run recorded and every number checks. One sentence needs correcting: the slowdown is not caused by scrolling as such (a blank page scrolled the same way stays smooth) but by the rest of our viewer's work during a scroll, other than drawing. That does not change the conclusion that there is nothing to fix in the drawing; a real phone is still to be measured.
