state: done
started: 2026-12-23 16:21 UTC
heartbeat: 2026-12-23 17:15 UTC
by: NcB9Ev9d
outputs: claude/wt-start-window-read 257a0f240, PR 744

## Resume

2026-12-23 17:13 UTC: 927c89321: §16-§17 results (WTf passes all three tests at 1000-40 and 300-40), design.md, line doc. Next: append LOST-BEFORE-THE-SHAPER + review rows to queue-measure-2026-12-22.md, PR 744 body, line-doc size in a merged scratch tree, gate log, ledger done.
2026-12-23 16:54 UTC: run 5 passed all three tests (rows 51dec58db); 4816a362b counted run 6 at 300-40 pushed (page 514dc6f79). Next: wait for that run, commit rows run-6 + split-run-6.md, §16 results (runs 5, 6) + §17 plain words, design.md line, line doc, PR 744 body, ledger done.
2026-12-23 16:34 UTC: b183b60c4 counted run 5 pushed (smoke 51381347319 read, not counted). Next: wait for the wt-start-first-sample run at that commit, download its artifact, commit rows/1000-40-run-5.* and rows/trace/1000-40-5-*, split.py > rows/split-run-5.md, §16 results + §17 plain words, design.md line, line doc, PR 744 body, ledger done.
2026-12-23 16:25 UTC: f3a723143 the line + test (mutant: patch at 1cf3b2aa2 fails 0ns vs 40ms); f8443d20a §15 pre-registered; 0b24430b2 smoke pushed (workflow wt-start-first-sample on claude/wt-start-window-read). Next: read the smoke, then plan mode counted (page f8443d20a), push, wait, commit rows from the artifact, split.py > rows/split-run-5.md, §16 results + §17 plain words, design.md line, line doc, PR 744 body, ledger done.
2026-12-23 16:21 UTC: claimed 16:22; next: the line in the lab patch + test + mutant on claude/wt-start-window-read, then §15 pre-registered, then a 3-arm workflow (WT, WTs, WTf) run 5 at 1000-40
2026-12-23 16:21 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: `claude/wt-start-window-read` 257a0f240, PR 744 updated (draft, into `claude/wt-start-probe-rtt`); not merged.
The line (f3a723143): the lab patch takes BBR's first min_rtt sample while it is zero (quiche's rule), same feature; bbr_window's test claims min_rtt 40 ms and window > 4 MB with the clock at start; the patch at 1cf3b2aa2 fails it (0ns vs 40ms), default passes.
Page `docs/transport/evidence/late-quic-start.md` §15 pre-registered at f8443d20a (run 6 added at 514dc6f79 before its rows); §16 results, §17 plain words; design.md's open item and the line doc moved.
Measured (runs 51383286279 at 1000-40 and 51387485467 at 300-40; 120 visits, 0 failed, every frame exact; WT / WTs (clock only) / WTf (with the line), interleaved, 20 each, traced): WTf passes all three tests in both cells: late starts 0/40 (today 32/40), held windows 0/40 (clock only 11/40), F0 269 and 278 ms, -218 ms (-232 to -189) and -207 ms (-229 to +10) against today's median. Reported: ~50 ms behind today's few fast visits; jumps at 300-40 median 385 vs 344 ms.
Found: at 300-40 every arm (today's too) sends 18-25 packets that never cross the shaper per counted drop (~10-11.5 MB of ~35 MB lost a visit); theory: the shaper counts a dropped GSO send as one drop. Action: SHAPER-DROP-COUNT and its review appended (8515566c6).
Fixtures: GitHub ubuntu-24.04 runners, Chrome 158 headless, kernel netem+tbf shaper, clean, 1000-40 and 300-40 only, the first ~1.5 s of a connection; not 10 s in, not a phone, not another browser. Two duplicate run-5 runs started by row pushes were cancelled, unused.
Gate: stops at its WASM prerequisite here (log on the ledger); bbr_s_ tests in both builds, the mutant, comment budget, check_links (3 pre-existing), line-doc size on a scratch merge all pass by hand. No CI gate on this base.
For the owner, plainly: putting back the one line quinn lost from Google's code makes the clock-at-start patch work: no late starts and no stuck windows on the test link at two speeds, first image ~275 ms every time (today ~485 typical, ~220 when lucky).
Owner: whether this patch goes into our build (carried as a patch) or to quinn's maintainers.
