state: done
started: 2026-12-12 04:16 UTC
heartbeat: 2026-12-12 07:44 UTC
by: iy58rmSf
outputs: claude/tcp-idle-adopt 637c4dc2c (the setting, test, gate step), 524907d9a (theory and rule), 87cc3a58e (the setting reverted by the rule), 0e4f11868 (results, design.md, line doc); draft PR 522 into claude/release-v0; claude/tcp-idle-adopt-tools 94be4a33c (lab/host/idle-deploys.sh); docs/queue/TCP-IDLE-ADOPT/ (adopt_read.py, clean-*, clean2-*, loss1-*); lab-host jobs 20261212-0510-idla-deploy, -0511-idla-clean, -0601-idla-clean2, -0650-idla-loss1, -0734-idla-back; net-check 48935108965, 48939524550, 48943960133
## Resume
2026-12-12 07:44 UTC: done. HOST-LOCK freed 07:35, the host at 621caeaa5 host stats as found. Gate --quick green on 0e4f11868 (24 skips by name: the dependency audit, ingest builds, GL, nginx, the decoders' rebuild). Nothing to resume.
2026-12-12 06:53 UTC: loss run 1: ask 5891918ef, net-check 48943960133 (cancel it when the job's results land). **If this session dies**: as the 06:01 line, with loss1-rows.txt and loss1-switch.log.
2026-12-12 06:50 UTC: clean run 2 done: job -0601-idla-clean2 exit 0 (all 9 blocks held), net-check 48939524550 (Azure westus3), 128 checks, 6 void at switches; clean2-*.txt here. Firm check passes (H2 C2a5 no change); WS C2a5 E −75.2 % [−79.0, −60.0] against m 77.5 % (WW÷W's own E [−77.5, +10.0]): not decided, so by the adoption rule the line comes out and the trade-off goes to the owner. Loss cell started: job 20261212-0650-idla-loss1 (600 s x 4, loss1-40); ask next; a second loss job after it; then the deploy back (621caeaa5 host stats) and HOST-LOCK freed.
2026-12-12 06:03 UTC: clean run 2: job 20261212-0601-idla-clean2, ask 2b37d6cdf, net-check 48939524550.
2026-12-12 06:01 UTC: clean run 1 done: job 20261212-0511-idla-clean exit 0 (9 blocks, all held), net-check 48935108965 (Azure centralus) success, 128 checks, 2 void at switches; clean-rows.txt, clean-switch.log, clean-reading.txt here. WS C2a5 E −62.8 % lower, but the firm check fails: H2 (unswitched) C2a5 E −2.9 % [−52.1, +14.2] against m 46.2 %, not decided rather than no change, so by the rule run 1 counts for nothing. Clean run 2 pushed: job 20261212-0601-idla-clean2, its ask next; then loss1-40 x2.
2026-12-12 05:14 UTC: HOST-LOCK 05:10. Job 20261212-0510-idla-deploy (524907d9a published) exit 0 05:11. Job 20261212-0511-idla-clean (idle-deploys.sh at 94be4a33c, 300 s x 9) pushed 05:11; ask claude/net-check 5733e5ba0 (T2, 32 rounds), run 48935108965 in progress 05:14. **If this session dies**: wait for results/20261212-0511-idla-clean on lab-host/results; cancel 48935108965 if still running; lab/net-client/read.sh 48935108965 > docs/queue/TCP-IDLE-ADOPT/clean-rows.txt; copy the job's files/switch.log to clean-switch.log; python3 docs/queue/TCP-IDLE-ADOPT/adopt_read.py clean-rows.txt clean-switch.log > clean-reading.txt. Then the loss jobs as the 04:23 line, and the deploy back (621caeaa5 host stats).
2026-12-12 05:03 UTC: gate --quick green on claude/tcp-idle-adopt (deploy/compose_test.sh ok; skips: the dependency audit, the ingest builds, GL and nginx checks, the decoders' rebuild). Waiting for HOST-LOCK.
2026-12-12 04:43 UTC: image run 48930271885 success (524907d9a). check_links fix 2c on claude/tcp-idle-adopt (docs only, the deploy stays 524907d9a). Gate --quick running (wasm-pack 0.15.0, the ingest venv installed here). HOST-LOCK: BBR-HOST-THREE's policer-10 ends about 05:10.
2026-12-12 04:23 UTC: tools pushed (claude/tcp-idle-adopt-tools 94be4a33c: idle-deploys.sh, 4 tests, 4 mutants killed, smoked on a fake docker). adopt_read.py here: on TCP-IDLE-CHECK's rows with its log translated it prints reading.txt byte for byte; a mutant checking server alone keeps a block with web wrong (killed). Waiting for the image run and HOST-LOCK. The run, once both: (1) HOST-LOCK; (2) job deploy.sh 524907d9a720142a22d168154e2b07e69f6354a6 published (900 s); (3) job idle-deploys.sh at 94be4a33c2abbda4a597a45b28c1da88229d44b6 args block_s=300 blocks=9 dbts_b1 usb_cine-q8-g8 usb_cine (3600 s); ~3 min after, ask on claude/net-check {"check":"h3","cells":["T2"],"rounds":32,"run":1}; (4) read.sh <run> > TCP-IDLE-ADOPT/clean-rows.txt, the job's switch.log beside it, adopt_read.py; (5) loss: two jobs block_s=600 blocks=4 profile=loss1-40, asks with rounds 40; (6) deploy back as found (621caeaa5 host stats); HOST-LOCK freed.
2026-12-12 04:21 UTC: the change and the rule pushed (claude/tcp-idle-adopt 524907d9a); image workflow dispatched on it (run 48930271885). Next: claude/tcp-idle-adopt-tools from 8840604d9 with lab/host/idle-deploys.sh (h3.py's nginx + the two settings recreated on the host's clock, read back) and its test; adopt_read.py here; then, when HOST-LOCK is free: deploy.sh 524907d9a... published, job clean (300 s x 9), ask T2 32 rounds; then loss1-40 two jobs (600 s blocks).
2026-12-12 04:16 UTC: claimed. Next: theory (RFC 5681 §4.1, RFC 2861 quoted) on a line branch claude/tcp-idle-adopt from claude/release-v0; the per-container sysctl in deploy/compose.yml; the rule committed before any row; the run waits for HOST-LOCK (held by BBR-HOST-THREE at the claim).
## Result

1. **Built**: `tcp_slow_start_after_idle` 0 on server, exact and web in `deploy/compose.yml`, reset on the host-network
   services (Docker refuses `net.*` there), `deploy/compose_test.sh` (2 mutants killed), a gate step (`637c4dc2c`). Theory and
   rule committed before any row (`524907d9a`, `docs/transport/evidence/tcp-restart-after-idle.md` §1-2, sources verbatim).
2. **Ran** (*measured*): deploy `524907d9a` published; `idle-deploys.sh` recreated server and web at 0/1 every block, every
   read-back held; T2 each run. Clean 1 (Azure centralus): WS C2a5 E −62.8 % [−76.7, −58.8], m 46.2 %, lower, but the H2
   control's E −2.9 % [−52.1, +14.2] is not "no change": void by the firm check. Clean 2 (Azure westus3): control no change;
   WS C2a5 E −75.2 % [−79.0, −60.0] against m 77.5 % (the placebo W÷W′ moved that much): **not decided**. C2a not decided in
   both; C2r inside its floor. WS ÷ W on C2a5: ×6.4 at 1, ×2.4 and ×1.6 at 0.
3. **Loss cell not readable**: `loss1-40`, 36 checks in 40 min, 23 void (TCP 34 MB fills past the 180 s check, W pages
   failing over the lossy path), 2 rounds kept. The second loss job not run: it would void the same way (*derived*).
4. **By the adoption rule the line came out** (`87cc3a58e`); the branch carries the evidence, the PR is a draft.
5. **Fixtures and limits**: `dbts_b1` frames 0-15 (34 277 351 B) and 40 (2 123 432 B); one GitHub-hosted runner a run
   (4 vCPU, software GL, Azure regions named); the host 2 vCPU, ~53 Mbit/s each way, binding the fill; three runs, one
   evening; never a phone, a radio, a path that changes while idle, Firefox or Safari.
6. **Owner**: whether to set it (likely faster after pauses on stable links; the burst risk on a changing link unmeasured;
   host mode needs the host's own sysctl). Worth a row: a burst-cost cell without T2's 34 MB fill (an ask-only cell under
   `policer-10` or `loss1-40`).

**For the owner, in plain words**: TCP, under the WebSocket fallback, shrinks its sending window after a silence; WebTransport
does not. One kernel setting stops that. We put it in the deploy and switched it every five minutes while a browser asked for
an image after 1 and 5 seconds of quiet. In both clean runs the setting cut most of the 5-second slowdown (from about 6.4
times WebTransport's time to 1.6-2.4 times), but WebTransport timed against itself wobbled by up to 77 % on these runners, and
the rule written before the runs needs the effect to stand clear of that wobble: it did not, so "not decided". The risk side,
a burst into a link that got worse while idle, could not be measured (under 1 % loss the TCP fills were too slow for the
harness). So the change is out again and the choice is yours.

