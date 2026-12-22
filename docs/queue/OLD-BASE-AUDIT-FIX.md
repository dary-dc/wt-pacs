state: done
started: 2026-12-22 01:02 UTC
heartbeat: 2026-12-22 01:27 UTC
by: 3Trka2Su
outputs: claude/old-base-audit ce543bdca (mirrored to claude/release-old-base-audit), PR 600 updated, not merged; docs/queue/OLD-BASE-AUDIT-FIX/grep.md

## Resume

2026-12-22 01:18 UTC: Waiting on CI gate run 50941585971 (ce543bdca); result drafted; then ledger.py done
2026-12-22 01:07 UTC: All pushed: claude/old-base-audit ce543bdca (mirrored to claude/release-old-base-audit for CI), PR 600 body updated, grep list on ledger; next: CI's gate on ce543bdca, then ledger.py done
2026-12-22 01:05 UTC: Corrections pushed on claude/old-base-audit 85571fe66; next: write the grep's classified list to docs/queue/OLD-BASE-AUDIT-FIX/grep.md, line doc, PR 600 update, done
2026-12-22 01:04 UTC: B1's listed lines, m1, n1 corrected on claude/old-base-audit 984a0b59a; next: grep docs/ for shared/stream mode/per-frame, classify each hit, correct remaining present-tense ones
2026-12-22 01:03 UTC: Reading B1's lines on claude/old-base-audit 026837e23; next: correct them in place, then grep docs/ (335 hits of shared stream/stream mode/per-frame) and classify each file
2026-12-22 01:02 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. B1, m1 and n1 closed on `claude/old-base-audit` (`984a0b59a`, `85571fe66`, `ce543bdca`, PR 600 updated, not merged).
B1: every line the review listed is corrected in place and dated (decode/README.md, quic-compared.md, av1/adr-unit.md, native/README.md, WIRE.md).
One conclusion moves (theory, not measured): in decode/README.md a pause's memory bound is now the connection's window, Chromium's 15 MiB, not one stream's 6 MiB.
So a pause can pay only where the queue is well over 15 MiB, and an ask still ends a pause, now because paused fill streams can hold the connection's credit.
Then a grep of docs/ for shared stream, stream mode and per-frame found 324 hits: 32 corrected in place and 292 dated history (evidence, reviews, queues, dated sections, run fixtures).
Each hit is listed with its class in docs/queue/OLD-BASE-AUDIT-FIX/grep.md. quic-compared.md is dated as a whole at its head, and eight more lines are rewritten so they no longer name a stream mode.
m1: CLIENTS.md now gives the release's 2026-12-11. n1: `--allow-origin` now sits on the server command.
Checks: check_links.py shows the same 3 unresolved links; comment_budget ok; CI gate on claude/release-old-base-audit at ce543bdca: green (run 50941585971).
In plain words: the docs no longer describe the old single shared stream as current. One memory estimate for pausing a download had relied on that old shape, and it is restated, unmeasured.
OLD-BASE-AUDIT-FIX-REVIEW is next.
