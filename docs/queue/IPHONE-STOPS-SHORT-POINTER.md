state: done
started: 2026-12-28 02:32 UTC
heartbeat: 2026-12-28 02:36 UTC
by: 2kHFAzP1
outputs: claude/iphone-named-buffer-link, ccc26304b6, PR 1080

## Resume

2026-12-28 02:35 UTC: Done: both lines point at the stall page on claude/iphone-named-buffer-link ccc26304b6 (PR 1080); next: ledger.py done
2026-12-28 02:32 UTC: claimed. Next: the brief.

## Result

Done, text only: `docs/app/evidence/iphone-named-buffer-link.md`'s two "stopped short" lines (Q1, about line 98; the iOS 27.2 rerun, about line 182) now give their cause by pointer, on `claude/iphone-named-buffer-link` at `ccc26304b6` (PR 1080, commits a239a2ed96, a315be5b11, ccc26304b6). Q1: `scheme-check-stops-short.md` §Results' verdict (stall branch at `0ff7ceecea`): runner saturated, server's bytes slow, the relay's whole-frame hold made a frame slower than 3 s look dead. Rerun: its §The relay's rule (PR 1085 at `21389c6573`): with bytes as they land, 1 visit in 12 still short in each arm, the server's bytes under about 64 KiB per 3 s; why they slow: §Slow sessions by the server's write times, provisional. Behaviour, no iPhone's time.
Check: every figure (3 s, 1 in 12 per arm, 64 KiB per 3 s) is in the stall page as merged with PR 1085; nothing else copied.
Departure from the brief: the stall page is named by path beside its commit, not linked: it is not on PR 1080's branch until PR 1084 merges, and a link made `scripts/check_links.py` red on 1080 alone (2 new LINK errors; tried, then removed). §The relay's rule exists on PR 1085's branch only, not yet on the stall branch; the pointer names PR 1085's commit.
Checks run: `check_links.py` on PR 1080's branch: 3 unresolved, all pre-existing (docs/av1/queue.md, docs/cloud-queue.md x2), none from this row. PR 1080 + stall branch merges clean; onto `claude/app-docs-gather`, `docs/lines/app.md` is 12 272 bytes (under 12 288; its date line written as the stall branch's, "(slow bytes)", so no conflict). The full gate not run (text only); CI not read.
Seen, not this row's: PR 1085 conflicts with the stall branch's tip on `scheme-check-stops-short.md` and `docs/lines/app.md` (both moved since 1085 branched).
Plain words: the named-buffer page said twice that the iPhone simulator's scheme check "stopped short" and gave no reason. It now says why, pointing at the page that measured it: the test machine was overloaded, the server's bytes slowed, and the stand-in relay held each frame until whole, so the page took slow frames for dead ones; with that fixed, one visit in 12 still stopped short because the server itself sent too little in 3 s.
