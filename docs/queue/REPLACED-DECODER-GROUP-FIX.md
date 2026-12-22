state: done
started: 2026-12-22 19:53 UTC
heartbeat: 2026-12-22 20:09 UTC
by: DzEjhV1y
outputs: claude/replaced-decoder-group, c683e86e6, PR 659

## Resume

2026-12-22 19:57 UTC: B1 538d6c198, m1 67d3816cb, m2-m5 9a1ae3b9a. Next: dispatch rig (ts) via client/contract/browser_env.sh, gate --brief, line doc, PR 659 body.
2026-12-22 19:56 UTC: B1 at 538d6c198, m1 at 67d3816cb (aLateAckNothingWaitsOnIsNotDecodedAgain; M7, M8 killed). Next m2-m5 docs on claude/replaced-decoder-group, then dispatch rig ts, PR 659 body.
2026-12-22 19:54 UTC: B1 done at 538d6c198 (test aLostKeyframeSpendsNoReask fails on 574f52385; mutants: line removed, mark-then-return, both killed). Next m1-m5 on claude/replaced-decoder-group, then dispatch rig ts, PR 659 body.
2026-12-22 19:53 UTC: claimed. Next: the brief.

## Result

Done on `claude/replaced-decoder-group` (PR 659 updated, draft, not merged), tip c683e86e6.
B1 (538d6c198): `if (isKey(index)) return;` first in `fromKeyframe`. Test `aLostKeyframeSpendsNoReask` (the review's probe as a check) fails on 574f52385 (2 decoders made, frame 2 failed by name); mutants killed: the line removed, the group marked before the return.
m1 (67d3816cb): `aLateAckNothingWaitsOnIsNotDecodedAgain` pins both `isReference` side conditions; the review's M7 and M8 each fail one check.
m2-m5 (9a1ae3b9a): docs say once a group a visit; design.md's rule one line, the invariant; hidden-page-decode.md §3 strikes the retracted sentence in place; "a draft" dropped; consumer.js's exact counters say a re-decoded frame counts again.
Measured, this container (node stand-in decoders, headless Chromium; no phone, no throttled CPU): downloader node suite green; dispatch rig (ts) 759/759 in 7 of 7 runs, downloader rig (ts) 52/52; comment budget ok; links: same 3 unresolved as the base.
Not run: scripts/gate.sh stops at the WASM client's prerequisite (no wasm-pack, nothing installed; gate.log beside this file); the -wasm rigs are CI's.
For the owner, in plain words: when a video decoder died while holding only the first picture of a group, the client used up its one retry for that group without retrying anything, so a later failure in the same group lost the rest of the group. That is fixed and tested; PR 659 is ready for its fix review.
