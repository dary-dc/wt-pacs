state: done
started: 2026-12-24 15:28 UTC
heartbeat: 2026-12-24 15:30 UTC
by: UQwqsmG4
outputs: docs/queue/E-LOSS-J1-TAIL-TRACE-FIX-REVIEW/findings.md (589501e0e); reviewed claude/one-downloader-trial a7a7cad43, PR 771, not merged

## Resume

2026-12-24 15:28 UTC: claimed. Next: the brief.

## Result

Done 12-24: blind review of `claude/one-downloader-trial` `a7a7cad43` (PR 771, into `claude/one-connection-trial`): B1, M1, M2 (and m1, n1) closed; nothing else changed; not merged. Findings: `docs/queue/E-LOSS-J1-TAIL-TRACE-FIX-REVIEW/findings.md`.
Recomputed from the committed rows (derived, nothing rerun): LOSS XJ split at 1.2 s, E 29 of 48 at 0.62-0.98 s and 19 at 1.23-2.23 s, PRS 48 of 48 at 0.67-1.16 s; the press −20 [−70, +116] (`recount-1224-rule.txt`); `press.py` reproduces `press.txt`; cwnd at the exact frame's write 0.44-0.98 MB in the 16 tail visits, 0.32-0.45 in the 17 others, 0.96-1.47× at the jump, 19-277 lost between; PRS's view connection 0.49-1.11 MB in its 14 bursts; its exact connection at most 40 lost at 0.25 MB.
Merged in a scratch tree onto `claude/one-connection-trial`: the known transport.md conflict, line docs within 12 288 bytes, comment budget ok, links: the target's own 3 unresolved only. Full gate not run (docs and one lab script).
Minors for the gathering row, no fix row: "about twice" / "up to about twice" what the path holds understates (the rows reach 1.16 MB, about 2.9× the 0.4 MB path); "E's 6" bursts means visits over 1.2 s.
ready to merge: claude/one-downloader-trial, a7a7cad43
Fixtures and limits: one 4-vCPU cloud container, headless Chromium, software decode, the relay's LOSS form, `dbts_b1`, 12 uncounted visits an arm; container times between interleaved arms only; no phone.
For the owner: the lossless-frame page now says what its measurements say: on the lossy link 19 of 48 one-downloader jumps were slow and its lossless frame there is not decided. The fix is correct and can be merged into the one-connection trial branch; two wording slips (the controller overfills the link nearer three times than twice) wait for the end-of-queue tidy.
