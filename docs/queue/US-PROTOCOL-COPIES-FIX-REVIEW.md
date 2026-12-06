state: done
started: 2026-12-06 18:51 UTC
heartbeat: 2026-12-06 18:58 UTC
by: aaRXZEJd
outputs: findings in this file; claude/us-element read at 5b4ea910f (ef9710e94..5b4ea910f, US-PROTOCOL-COPIES-FIX by wDBXSZMn), on it only the codecs line updated (567c05a28); no PR, not merged
## Resume
Done 2026-12-06 18:58 UTC. Nothing to resume. No blocker: HW-WEBCODECS-CLIP, ELEMENT-CLIP-PHONE and ELEMENT-STEP-PHONE no longer wait on this review.
## Result
Read: `git diff ef9710e94..5b4ea910f` (hwclip.py, hwclip.js, hwclip_test.py, lab/devices/README.md, us-element.md §5.1, the codecs
line, the fresh dry rows). Run here: hwclip_test.py green at the tip; the new claims against the parent's hwclip.py; 13 mutants of my
own; `hwclip.sh dry` from scratch (coders built, uscine_crc1 fetched), on 783aceeb3, whose lab/ equals 5b4ea910f.

**B1 closed.** Cell C is a page a run, the browser closed before each (`visit`), the order built by the host (`cell_order`), `seq`
on every row. The five claims fail on the parent (no `pages`). My dry run (*measured*, 1 round, 10 s cines): each run started on
298-330 MiB of Chrome's PSS, the renderer 71-104 MiB, against 118 to 575 in one page; frame's PSS peak grew 363 MiB (347-379) against
copy's 88 (80-96), the renderer 330 of it; worker CPU 2.7 against 0.9 ms a frame. The fix's own rows read 362 against 81 and 4.3
against 1.1: the memory reproduces; the CPU's direction and ratio (about x3-4) hold, its level moves with the host (2 runs a draw).
**B2 closed.** Threads keyed by (pid, tid, start time), differenced per thread, then summed by kind and name; `f[19]` is /proc's
starttime (field 22), `f[11]`/`f[12]` utime/stime. Two claims fail on the parent; my mutants "a thread new to the run counts its
whole life" and "start time dropped from the key" are killed.
**Nothing else changed** beyond the brief: README, §5.1's amendment (dated, before any phone run), N1-N4, the codecs line, and the
units' per-run copy dropped (a page now holds one run). Numbers in §5.1 match the fresh copies.json and rows.jsonl. Comment budget ok.

**Notes, not blockers.** N1: no claim covers `visit()` waiting for each page's end: removing `ended.clear()` survives hwclip_test.py
(the test's browser sets `ended` on open); the dry claim "every draw ran" catches only a draw with no run at all. A claim that runs
landed equals pages (or a stub that ends late) would cover it. N2: the phone's close (DevTools tab close, `am force-stop`) and the
headless close have no claim (mutants survive); the dry rows show the headless one works; on the phone, read the start marks of
the first cell C run (renderer PSS in a narrow band at every start) before counting it. N3: a `utime`-only mutant survives (the
made-up lines have stime 0), as on the parent. N4: `cell_c`'s error-first `end` and the zygote kind have no claim.
Fixtures and limits: one clip (uscine_crc1, 21 frames, lossy-sourced), headless Chromium 158, software decode, SwiftShader, 4 cores;
no phone: the phone's close path is unrun, and nothing here says what a hardware frame costs.

**For the owner, in plain words.** The two counting faults found in the test that compares copying an ultrasound frame out against
handing it straight to the graphics card are fixed, and I checked the fixes independently: each run now starts in a brand-new browser
(here every run began at about the same memory, 300 to 330 MB, where before one tab grew to 575 MB across a round), and processor
time is counted thread by thread. Rerunning the whole cloud check from scratch gave the same picture as the fixer's: handing the frame
over grew the browser by about 360 MB against about 90 MB for copying, for a frame decoded in software. Four small test gaps are
noted, none blocking. The phone runs that waited on this review can go ahead. No owner decision is needed.
