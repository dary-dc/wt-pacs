state: done
started: 2026-12-23 00:50 UTC
heartbeat: 2026-12-23 01:17 UTC
by: 6yEUEHeL
outputs: claude/work-ledger, docs/queue/ELEMENT-BUFFER-CONTROL-REVIEW/ at 45b77f6f5; reviewed PR 674 at 98ff8aa99

## Plan

Blind review of ELEMENT-BUFFER-CONTROL (PR 674, `claude/element-buffer-control` at `98ff8aa99`) by §Reviews of `docs/queue-measure-2026-12-22.md`.
1. Protocol before rows: `92c9a357b` (page) precedes `e5a1a52b4` (rows) in the branch's history; the predictions are unchanged after the rows.
2. Rows match the page: recompute every number in §3 and the Result from `lab/video-buffer/rows/2026-12-22.jsonl`.
3. Sources: each verbatim quote found at its cited source (spec text, engine code); quotas checked.
4. Claims stay inside the fixtures (headless Chromium, loopback, one clip, 3 rounds); the verdict's scope; Safari unread.
5. Arms at their best: the plain-`src` and MSE arms each given a fair setup; the forced quota a real lever, not a stand-in mislabelled.
6. Code: rerun the cell if the container can (aioquic, ffmpeg, Chromium); a mutant of the cell's accounting; nothing outside the brief changed (`git diff --stat` against the base).
7. Docs rules (CLAUDE.md §Docs, §Names): one home, design.md line moved, no queue names in docs/, comment budget.
Findings in `docs/queue/ELEMENT-BUFFER-CONTROL-REVIEW/findings.md` here; end "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-23 01:11 UTC: 2026-12-23 01:11 UTC: sources verbatim OK; rows recomputed OK; usb_cine fetched, clips rebuilt byte-identical sizes (294080/294996/2279346); rerun of the cell (seed 1, 3 rounds) running in the scratchpad. Next: compare rerun to e5a1a52b4 rows, a mutant (cell's udp accounting / quota flag), write findings
2026-12-23 00:52 UTC: 2026-12-23 00:52 UTC: §1 unchanged after 92c9a357b (pushed before rows e5a1a52b4); every number in §3 recomputed from the rows (medians, 63 B spread, quota sequence identical x3); all Chromium/Firefox/WebKit/WHATWG/MSE quotes found verbatim. Next: read lab/video-buffer code, try a rerun, a mutant, then findings in docs/queue/ELEMENT-BUFFER-CONTROL-REVIEW/findings.md
2026-12-23 00:50 UTC: claimed. Next: the brief.

## Result

Blind review of PR 674 (`claude/element-buffer-control` at `98ff8aa99`): no blocker; not merged (the brief). Findings: `docs/queue/ELEMENT-BUFFER-CONTROL-REVIEW/findings.md`.
Protocol `92c9a357b` precedes the rows `e5a1a52b4`; §1 unchanged after it. Every number of §3 recomputed from the rows; every quote of §2 found verbatim at its source (WHATWG, MSE ED, Chromium, Firefox, WebKit).
Rerun (measured 2026-12-23, the page's fixtures and limits: headless Chromium 159 on loopback, aioquic 1.10.0, usb_cine/usb_cine_long rebuilt to the same byte sizes, seed 1, 3 rounds): every row's state, appends and requests identical, UDP within 100 B. Rows in `rerun/`.
Mutants killed: the quota arm without its switch appends all 65 fragments with no eviction; a server that never answers 304 makes the reload cost 302 744 B.
Minor: m1 P2's cause written as fact in the plain words and §4 unscoped to loopback; m2 P4/P5 judged by criteria narrowed after the run (both match the MSE removal rule and Chromium's collection, which the page should quote); m3 WebKit gives a video-only buffer the whole 304/165 MiB, not 90 %; m4 `us-element-play.md` §4's "append refused" row not updated. Nits n1–n3.
Gate stopped at its prerequisites here (no wasm-pack; nothing installed); the change is `lab/` and `docs/` only, comment budget ok. The line doc is on the author's branch and was not touched.
ready to merge: `claude/element-buffer-control`, `98ff8aa99`.
In plain words: the measurement was done as promised, it gives the same answer when run again on another machine, and its quotes are real. A few sentences claim slightly more than the test showed (mainly why "metadata only" still downloaded the whole clip, which was only seen on a local connection), and the Apple budget is a little larger than written. None of that changes the conclusion that the browser's buffer alone neither rules the video element in nor out.
