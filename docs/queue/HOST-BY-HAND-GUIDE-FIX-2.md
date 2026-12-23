state: done
started: 2026-12-23 17:33 UTC
heartbeat: 2026-12-23 17:39 UTC
by: mWWg68yW
outputs: claude/host-by-hand 59896d4e3 (fix), ad50e4361 (line doc), PR 758 updated; mutants claude/host-by-hand-fix-2-mutants 1db83e009 (no PR)

## Resume

2026-12-23 17:35 UTC: Fix 59896d4e3 pushed on claude/host-by-hand; mutants on claude/host-by-hand-fix-2-mutants pushed; waiting on by-hand.yml and by-hand-mutants runs
2026-12-23 17:33 UTC: claimed. Next: the brief.

## Result

Done. Fix `59896d4e3` on `claude/host-by-hand` (PR 758 updated; line doc `ad50e4361`).
B2: `check` now asserts `{{.State.Running}}` beside the image (form (a): one word, no new line). B1: step 6's checks one to a line. n1 worded.
The `&&` pass found two lists that neither ended in a check nor were caught later: step 8's undo (n2) and the keep's `docker rm … && docker rmi`; both one to a line. Every other list named with what catches it in findings.md.
Measured: by-hand.yml run 51395958999 at 59896d4e3, all four jobs green (x86-64 and ARM64; reports on/off; nginx without HTTP/2).
Mutants run 51396083309 (`claude/host-by-hand-fix-2-mutants` 1db83e009; x86-64, one runner, no browser): viewer-missing and back-start-fails now red; the other three red; none green.
Scratch merge onto claude/deploy-from-zero: clean, release.md 12 285 bytes, comment budget ok; full gate not run here (no WASM build).
Note: run 51395469936 at de2b231cb had one job red at fixture start (nginx could not bind 443 on that runner), not the page.
Findings: docs/queue/HOST-BY-HAND-GUIDE-FIX-2/findings.md.
For the owner: the final check now confirms the server is running, so a failed way back is caught; all five ways of breaking the guide are caught.
