state: done
started: 2026-12-28 00:32 UTC
heartbeat: 2026-12-28 01:34 UTC
by: 3g8Jwaib
outputs: claude/relay-bytes-as-they-land 21389c6573, PR 1085; run 52198496693

## Resume

2026-12-28 01:31 UTC: results+verdict pushed; target claude/iphone-scheme-check-stall merged into this branch (its head-of-frame stamp kept in frames), line doc within size at 21389c6573; next: lab gate, PR body, pointer row for PR 1080's two lines, done
2026-12-28 01:28 UTC: rows of run 52198496693 committed; 1 short of 12 each arm (v19 with, v20 without, one saturation episode); fix keeps 8 slow frames vs 1; next: results+verdict in evidence, earlier verdict corrected, line doc, pointer row
2026-12-28 01:16 UTC: run 52198496693 still in its visits; waiting; next: download relay-pair-ios27
2026-12-28 01:06 UTC: run 52198496693 at ea28b7ced0 running the visits; waiting; next: download relay-pair-ios27 into docs/app/evidence/scheme-check-stops-short/runs/52198496693-ea28b7ced-relay-pair/
2026-12-28 00:56 UTC: run 52196300834 a setup miss (bash 3.2 arithmetic, no visit); fixed ea28b7ced0, run 52198496693 running; next: wait, download relay-pair-ios27 into docs/app/evidence/scheme-check-stops-short/runs/52198496693-ea28b7ced-relay-pair/
2026-12-28 00:45 UTC: run 52196300834 running (visits); waiting; next: download artifact relay-pair-ios27, commit rows, table, results
2026-12-28 00:43 UTC: gate --quick --no-browser --parts lab OK (log ea86c7d56b; full gate needs wasm-pack, absent in this container); run 52196300834 running; next: download artifact relay-pair-ios27 when done
2026-12-28 00:41 UTC: draft PR 1085 into claude/iphone-scheme-check-stall; run 52196300834 running; next: wait (gh api actions/runs/52196300834), download artifact relay-pair-ios27, commit rows, results
2026-12-28 00:38 UTC: protocol pushed at 2739a57a5e; paired job run 52196300834 at a584f48890 running (relay-bytes-as-they-land.yml); next: wait, then download artifact relay-pair-ios27 into docs/app/evidence/scheme-check-stops-short/runs/52196300834-a584f4889-relay-pair/, table, results, verdict
2026-12-28 00:35 UTC: relay fix + 3 tests pushed (mutants: whole-envelope read fails 3/4, per-chunk outbox fails interleave); next: the scheme-repeat job with fix vs without, visits alternated by seed
2026-12-28 00:33 UTC: branch claude/relay-bytes-as-they-land from claude/iphone-scheme-check-stall 94f45a5edf; next: relay streams each frame's bytes as read (lab/loopback-relay/src/main.rs), test + mutation, then ARMS=scheme-repeat job
2026-12-28 00:32 UTC: claimed. Next: the brief.

## Result

Done. The loopback relay hands the page each frame's bytes as they are read, 64 KiB a message, one frame at a time on the socket; a frame cut short closes the socket (`claude/relay-bytes-as-they-land` 21389c6573, draft PR 1085 into `claude/iphone-scheme-check-stall`). Three tests, each failing on a mutant (the whole-envelope read put back fails all three).
Paired run 52198496693 at ea28b7ced (iOS 27.2 simulator on `xcode-27`, 24 visits, protocol at 2739a57a5e): 1 short visit in 12 in each arm, both in one saturation episode (loopback RTT up to 2.4 and 3.2 s). The fix keeps slow frames alive (8 frames of 3.1 to 17.3 s finished, against 1 without), but in the episode the server's own bytes fell under one 64 KiB message per 3 s. Outcome G by count, P4 refuted; earlier verdict corrected in place (`docs/app/evidence/scheme-check-stops-short.md` §The relay's rule).
Misses: run 52196300834 ran no visit (bash 3.2); no CPU sampler this run; run 52202818712, started by a merge push, cancelled. Gate: `--quick --no-browser --parts lab` OK; full gate needs wasm-pack (absent here); CI's gate does not run on this base.
Appended: IPHONE-STOPS-SHORT-POINTER and its review (PR 1080's two lines). Why the server's bytes slow stays with IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX.
For the owner: the relay used to make the page wait for a whole picture before passing on any of it, so on a slow, overloaded test machine the page decided the line was dead and started over. It now passes the picture on as it arrives, and slow pictures get through. But when the test machine is badly overloaded, the server itself goes quiet for over three seconds, and the check still falls short either way. That part belongs to the test machine and to the server's own row, not to this fix.
