state: done
started: 2026-12-23 22:34 UTC
heartbeat: 2026-12-23 22:43 UTC
by: H22a3x17
outputs: docs/queue/NATIVE-LOAD-RUN-FIX-REVIEW/findings.md; ready to merge claude/native-load-run a5e352555 (PR 777); not merged

## Resume

2026-12-23 22:38 UTC: recomputed from rows/counted by an independent script: §7's CPU table, P3, §1's split, both design lines, prose ranges, verdict CPU lines all hold; Linux v6.8 quotes verified; next: mutate summary.py's new readings and the m2/m3 tests, check diff scope, scratch merge, findings
2026-12-23 22:35 UTC: claimed; reviewing claude/native-load-run a5e352555 against 54e5a2383 (findings B1, M1, m1-m4); next: recompute §7's CPU figures from rows/counted with an independent script, mutate summary.py's new readings, check nothing else changed
2026-12-23 22:34 UTC: claimed. Next: the brief.

## Result

No blocker. **Ready to merge: `claude/native-load-run`, `a5e352555`** (PR 777, into `claude/native-load-baseline`): `docs/queue/NATIVE-LOAD-RUN-FIX-REVIEW/findings.md`.
B1 closed: every CPU figure in §7 (the three-reading table, P3, the verdict's CPU line, §1's split), the plain prose, `docs/native/design.md` and `docs/transport/design.md` recomputed from `rows/counted` by this review's own script (not `summary.py`), each matching to its rounding; the verdict lines rerun by `summary.py --json`; the Linux v6.8 quotes fetched and verbatim.
M1 closed: WT at 16 kept in the 5 run cells with 5 or more unsaturated rounds the page names; P3 "not decided" follows from the two bounds.
Tests: the new readings and m2's and m3's tests pass and fail under six mutants of this review's own (two each in `summary.py`, `readings.mjs`, `tuning.rs`).
Nothing else changed (eight files, all named by B1, M1, m1–m4). Scratch merge onto `3f569f04e`: no conflict, line docs within 12 288 B, comment budget ok, `check_links.py` 3 unresolved, all pre-existing. Not run: the full gate (no WASM build in this container).
Minors, none blocks: m1 P2's "every link and run" for WT at 16 includes run cells WT does not claim (the range holds on the claimed ones); m2 NQ-ackfreq's cut is 31–32 % paired directly against NQ (page 32–34 % via the WS ratios); m3 the m3 test reads quinn's Debug text.
The branch is left at the reviewed commit, so `docs/lines/native.md`'s "Owed: the fix's review" is updated at the merge.
For the owner, in plain words: the corrected write-up's numbers are right. I recomputed each one from the raw test rows myself: the app costs the server more processor time per megabyte than the WebSocket in every case tested, between about 1 and 15 times depending on whether the kernel's own work for the WebSocket is counted, and the test machines cannot narrow that further. The branch can be merged as it is.
