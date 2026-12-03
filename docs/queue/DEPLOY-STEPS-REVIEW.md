state: done
started: 2026-12-03 05:27 UTC
heartbeat: 2026-12-03 06:00 UTC
by: XJkGdPSw
outputs: PR 477 (draft, opened by this row), merged --no-ff into claude/eval-release as dee246400; the review's fixes on claude/deploy-steps 8d151ca60; findings in PR 477's body and docs/queue/DEPLOY-STEPS/pr-body.md §Review
## Resume
Done. Nothing owed.
## Result
1. Verdict: no blocker open; merged (PR 477, `dee246400`) before RELEASE-REVIEW's claim (Amendment 8).
2. B1, fixed (8d151ca60): the exported variables were lost in any later shell, so update and roll back (`$D up -d`)
   recreated both containers on 127.0.0.1 with the smoke series and no certificate (measured, dry run). Now `deploy/.env`,
   git-ignored; from an empty environment update and roll back keep the bind, the list and every frame exact (measured).
3. M1-M3, fixed: no AAAA record (the server binds ADDR alone, derived); 8765 is open beside 443 (ufw cannot close a
   published port; measured 200 over plain HTTP); `PUBLISH_ADDR`'s row. Five minors outside the diff listed in the body.
4. Followed literally from a fresh clone: build, the six checks (page, list, transport, WebSocket 101, 3/3 and 7/7 exact
   over UDP, 7/7 over ws), renewal (new serial on 443 and 4433). The QUIC refusal of a test authority reproduced, even
   with an SPKI flag; `--webtransport-developer-mode` passes. Security: 21 paths probed, only the page's files answer; the
   image holds runtime modules alone; COOP/COEP/CORP/CSP present, no HSTS; ports TCP 443, 8765, 4433, UDP 4433.
5. Gate `--quick` OK in 590 s on the merged tree, absence checks OK, check_equivalence on the image OK; one clock-test
   flake in a first run (untouched code), 6/6 alone. Mutants: both new test lines fail when removed.
6. Fixtures: two series of the gate's grey-16 HTJ2K frame (3, 7 frames): the path only, no speed, no DBT or clip. One x86-64
   container; no public name, ufw, IPv6, ARM64, podman or `--profile pair` run.
For the owner: I followed the deploy page as a newcomer would, on a fresh copy, and it worked end to end: the page, the
list, both transports and every frame exact. One real trap: the settings lived only in the terminal session, so updating
or rolling back from a later login would have quietly restarted the server on the wrong address with a sample series.
They now go into a file, `deploy/.env`, which every later command reads. Do not give the name an IPv6 (AAAA) record, and
know that port 8765 answers plain HTTP to anyone. A real certificate (not a home-made authority) is needed for phones to
open the transport. No owner decision.
