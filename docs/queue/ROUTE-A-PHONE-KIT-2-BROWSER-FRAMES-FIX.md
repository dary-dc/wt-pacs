state: done
started: 2026-12-28 03:40 UTC
heartbeat: 2026-12-28 03:50 UTC
by: K4NiCKMx
outputs: claude/route-a-phone-kit-2, 892f60640, PR 1083

## Resume

2026-12-28 03:45 UTC: fix 0515e118c, line doc 892f60640 (12 284 bytes on the merged tree); full gate stops at its prerequisites (wasm-pack absent here); next: scripts/gate.sh --parts lab --brief, then done
2026-12-28 03:44 UTC: B1 and m1 fixed and tested (3 mutants killed), run 52210837512 re-read, pushed 0515e118c on claude/route-a-phone-kit-2; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES-FIX/gate.log, line-doc size on the merged tree, then done
2026-12-28 03:40 UTC: claimed. Next: the brief.

## Result

Done on `claude/route-a-phone-kit-2` (PR 1083): fix `0515e118c`, line doc `892f60640`.
* **B1 closed**: `frames.py`'s TIMELINE takes each frame's present from its display frame (`cast(d.name as int) = a.display_frame_token`, `d.layer_name is null`, `ts + dur`); the app's own end is kept as `ready`; a frame with no display frame goes to `not_shown`, named, never silently dropped. Docstring and §What is read corrected in place, the old words quoted.
* **m1 closed**: a "Dropped Frame" is not shown; `dropped` and `no_display` are counted apart, per window, at the app's ready time.
* Tests: two new (display end taken over the app's end; dropped and no-display named, not shown), 15 pass; three mutants (ready as present, dropped shown, no-display dropped silently) each killed.
* Run 52210837512 re-read from its artifact's traces (measured, API 36 emulator, SwiftShader, one round; behaviour only): before reproduces the committed rows and table exactly; after, three windows move by one frame (0 burn cine 68→67, 1 journal cine 70→69, 1 wt scroll 20→19), web view cine 67–73, browser unchanged, 12 of 12 whole, none dropped or without a display frame. On the app window 1053 of 1069 timeline presents are within 1 ms of a tracer present (as many as the tracer saw, each visit); the app's ready instant is never within 1 ms, 1.9 to 237 ms earlier. Rows, rows-as-run and `sources-agree.txt` committed.
* Gate: `--parts lab` green (log on the ledger); the full gate stops at its prerequisites here (wasm-pack absent; not installed). `read_test.py` is not in the gate: run by hand. CI's workflow run 52219104016 on `0515e118c` was in progress at the end, not read.
* Line doc trimmed to 12 284 bytes on the merged tree (PR 1083's three lines in one).

For the owner, in plain words: each app frame is now stamped with the moment the screen showed it, not when the app finished drawing it, and dropped frames no longer count as shown. On the emulator's run, three counts changed by one frame; nothing else moved. Not merged; its review is next.
