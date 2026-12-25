state: done
started: 2026-12-25 17:25 UTC
heartbeat: 2026-12-25 17:34 UTC
by: hYZTD38H
outputs: claude/work-ledger: page 10df81e5a, rows 5fbd57fe2, line 8067f8f60; no PR

## Plan

Decides, per item (8, 9, 10, 12, 13, 17, 31 of `what-stays-list.md`): answered by theory (recommend, no run), owned by
an existing row or phone cell (name it), or owed a run (append the smallest, protocol pushed first; at most four).
Steps, simplest first: (1) read each item's code at `claude/release-v0`'s tip and the evidence it cites; (2) item 8:
`git grep` for the range pass and the deferred GPU start, then the throttle's message rate by theory; (3) item 17: since
PR 861, does anything still send or need `end_stream`; (4) item 9: the phone plan's C; (5) items 12, 13, 31: what
DISK-READERS-PLAN and existing rows already own; (6) item 10: the idle-session and initial-window evidence. Checked by
quoting the code line and the document for every claim. Output: `docs/queue/CHOICES-OWED-A-MEASUREMENT/page.md`, the
rows appended to `docs/queue-measure-2026-12-22.md`, its review row already there.

## Resume

2026-12-25 17:31 UTC: items 8, 9, 10, 12, 13, 17, 31 read (release 9c7399ff8; quinn-proto 0.11.19 source for the windows). Next: write docs/queue/CHOICES-OWED-A-MEASUREMENT/page.md, append rows to queue-measure-2026-12-22.md, done
2026-12-25 17:27 UTC: 17:45 UTC: plan pushed (0764ef54d); item 8 read at release-v0 9c7399ff8 (all three pieces exist). Next: items 17, 9, 10, 12, 13, 31, then the page in docs/queue/CHOICES-OWED-A-MEASUREMENT/page.md
2026-12-25 17:25 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: `docs/queue/CHOICES-OWED-A-MEASUREMENT/page.md` (ledger 10df81e5a), a reading of `claude/release-v0` 9c7399ff8 and quinn-proto 0.11.19; nothing run.
Theory answers four: the 100 ms throttle stays (a bound for 12 lines); the JS range pass runs for no reader (our decoder has `getRange`), move it to the lab; the deferred GL start's reason is gone (`join`'s dial is empty), call it directly under the standing timing check; `end_stream` has no sender and no reason since PR 861 (the wake arm cannot apply; on one session it would end the reader's fill): remove it. Item 31 follows 12.
Found: sitting C (item 9) runs image B5 (`0e3174c89`), which lacks PR 803's loss-bound fix; the initial-window flag's "12 000" and proposed 38 400 are Cubic's, while `bbr`, the default, starts at 240 000 B (source), so the proposal would slow the start.
Rows appended with reviews (ledger 5fbd57fe2): SITTING-C-IMAGE-AFTER-BOUND-FIX; INITIAL-WINDOW-WORDS-UNDER-BBR (words only); KEEP-ALIVE-IDLE-CELL (a phone cell's protocol: without a keep-alive a read past ~30 s closes the session and Lossless pays a dial; the radio's cost unmeasured); DISK-READERS-FORCED-ON-RUNNERS (items 12, 13: PR 648's protocol as written, forced regime, x64 and arm64 runners; the device half stays with its named hosts). One run row of the four allowed.
Plain words: four choices need no measurement; the controller sitting must first get a server with today's BBR fix; the 38 400-byte start was measured under Cubic and would slow BBR; the disk readers' protocol finally gets a first run; the keep-alive is a battery-against-wait trade only a phone can size.
Owner: answer items 8 (range pass, GL start), 10 (initial window: (b) recommended), 17 (remove recommended) by number in `what-stays-list.md`.
