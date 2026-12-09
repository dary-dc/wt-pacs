state: done
started: 2026-12-09 07:49 UTC
heartbeat: 2026-12-09 08:19 UTC
by: u2PT6hdD
outputs: claude/release-v0 621caeaa5 (four --no-ff merges on 1eb506963: 25c61be1a, 0cdf9a0bf, 9ac9d3078, 621caeaa5), 5ae01d87e (docs/lines/release.md, transport.md); gate log docs/queue/HOST-TOOLS-GATHER/gate-621caeaa5.txt; image workflow run 48258408225; lab-host jobs 20261209-0815-gather-deploy-stats, -0815-gather-health, -0817-gather-path-stats; docs/lines/coordination.md §Decisions this week; HOST-TOOLS-GATHER-REVIEW appended to docs/queue-2026-12-09.md; no PR (none named), nothing in main
## Resume
2026-12-09 07:49 UTC: claimed. Next: in a fresh worktree of claude/release-v0 1eb506963, `git merge --no-ff` each reviewed commit: claude/host-arms
91b0b60fe (HOST-ARMS-REVIEW; it carries claude/host-server-stats a37823d16, HOST-SERVER-STATS-FIX-REVIEW), claude/host-link-profile
f00b96679 (HOST-LINK-PROFILE-REVIEW), claude/host-ceiling be772bb41 (HOST-CEILING-FIX-REVIEW), claude/transport-host-results
bd42e5e59 (TRANSPORT-HOST-RESULTS-REVIEW); then the whole gate on the merged tree; push only when green; then the image workflow
and one host job deploying with stats (holds HOST-LOCK).
2026-12-09 07:51 UTC: four merges made locally on claude/release-v0 1eb506963 (not pushed): 25c61be1a host-arms 91b0b60fe, 0cdf9a0bf
host-link-profile f00b96679, 9ac9d3078 host-ceiling be772bb41 (docs and gate.sh: both sides kept), 621caeaa5 transport-host-results
bd42e5e59: a code conflict in lab/host/deploy.sh (stats on one side, the host/published/pair modes on the other), combined so
`stats` comes last after any mode, runner_test.py's tests of both kept plus one for stats after a mode (3 mutants killed);
rounds.mjs: jump.mjs for a cell, exact.mjs for "check": "exact", check.mjs otherwise. Next: the gate's prerequisites, then the whole
gate on 621caeaa5; push only when green. If this session ends: redo the merges as above, resolving as described.
2026-12-09 07:56 UTC: prerequisites in (wasm-pack 0.15.0, cargo-audit 0.23.0, .venv, meson 1.9.1, vendor, the WASM client, dockerd with mirror.gcr.io); the whole gate running on 621caeaa5 (not pushed).
2026-12-09 08:10 UTC: the whole gate OK on 621caeaa5 (839 s; log HOST-TOOLS-GATHER/gate-621caeaa5.txt); claude/release-v0 pushed 1eb506963..621caeaa5. Next: the image workflow on 621caeaa5 green and the -stats tag present; then HOST-LOCK, a job deploy.sh 621caeaa5 stats, then health.sh.
2026-12-09 08:15 UTC: the image workflow run 48258408225 on 621caeaa5 green (08:10:37 to 08:14:50Z), wt-pacs-server:621caeaa5...-stats present in the registry (manifest 200); HOST-LOCK taken. Next: job deploy.sh 621caeaa5 stats, then health.sh.
2026-12-09 08:18 UTC: lab-host jobs 20261209-0815-gather-deploy-stats (exit 0, 08:16:00 to 08:16:29Z, the -stats server and the web image of 621caeaa5, both healthy), 20261209-0815-gather-health (exit 0: page headers, the series list, the transport file, both containers healthy) and 20261209-0817-gather-path-stats (exit 0: server 0 rows, no session yet; exact not running); HOST-LOCK freed. Next: the line docs on claude/release-v0, coordination §Decisions this week, the result.
2026-12-09 08:19 UTC: done. Nothing left to resume. Next: HOST-TOOLS-GATHER-REVIEW (a session other than u2PT6hdD); HOST-IW-REAL, HOST-CC-POLICER,
HOST-OUTAGE and (after TRANSPORT-HOST-PROGRAM-FIX-REVIEW, done) HOST-ASK-QUEUE are now due, one on the host at a time.
## Result
1. **Four reviewed branches merged** `--no-ff` into `claude/release-v0` on `1eb506963`, each at the commit its review read (*read*:
   each review closed with no blocker open): `claude/host-arms` `91b0b60fe` (`25c61be1a`; it carries `claude/host-server-stats`
   `a37823d16`, HOST-SERVER-STATS-FIX-REVIEW), `claude/host-link-profile` `f00b96679` (`0cdf9a0bf`, PR 512), `claude/host-ceiling`
   `be772bb41` (`9ac9d3078`) and `claude/transport-host-results` `bd42e5e59` (`621caeaa5`, PR 511). The PRs stay open, drafts.
2. **One code conflict, resolved here** (so a review is appended): `lab/host/deploy.sh` gained `stats` on host-arms and the `host`,
   `published`, `pair <series> <exact series>` modes on transport-host-results. Combined: `deploy.sh <commit> [mode] [stats]`,
   `stats` last; any other word refused. Both sides' tests kept, one new (`test_deploy_sh_takes_stats_after_any_mode`), and three
   mutants of the merge killed (the overlay left out under `published`, `stats` not taken off the words, extra words accepted).
   `rounds.mjs`: `jump.mjs` for a cell, `exact.mjs` for `"check": "exact"`, the viewer's check otherwise. Docs and `gate.sh`: both
   sides kept. `lab-host.md` §5 now says `arms.py` rebuilds the `host` mode's compose files, so an arms job runs on a `host` deploy
   (*not tested* under `published` or `pair`).
3. **The whole gate OK at `621caeaa5`** (*measured*, 839 s, audit run with cargo-audit 0.23.0, the decoders rebuilt in docker).
   Skipped by name: the ingest's native steps, painter and window, the stacks end to end, cross-codec and Firefox, nginx's check,
   and the link profile's namespace test (no netem here; it ran on a GitHub-hosted runner for its row).
4. **The image workflow** (run 48258408225) green on `621caeaa5`, 08:10:37 to 08:14:50Z; `wt-pacs-server:621caeaa5...-stats`
   answers in the registry.
5. **The lab host deployed at `621caeaa5` with `stats`** (HOST-LOCK held 08:15 to 08:19): deploy exit 0 (the `-stats` server and
   the web image, both healthy), `health.sh` exit 0 (page headers, the series list, the transport file, both containers healthy,
   about 6 MiB each), `path-stats.sh` exit 0 with 0 rows (no session since the deploy: that the sampler writes rows is shown by
   the first measuring job, not here). **The host stays deployed with `stats`**: every arms job passes `stats` (HOST-ARMS-REVIEW M2).
6. **Left to the measuring rows**: HOST-ARMS-REVIEW M1 (a job's results over 1 MiB lose the switch log: size the job) and M2;
   HOST-LINK-PROFILE-REVIEW M1 (the runner is serial: the profile and the arms in one job) and M2 (the outage is one-way). The
   link profile's helper is not installed on the host yet (the coordinator's §10 commands).
7. **Fixtures and limits**: one 4-core cloud container, headless Chromium, loopback, the gate's own fixtures; the host's three jobs
   read from their results; nothing timed, no profile applied, no phone. Nothing reaches `main`.

**For the owner, in plain words.** The four tools the transport program needs for the rest of the week are now in the V0 branch
and running on the lab host: the switch that compares two or three server settings in one run, the server's own per-connection
network log, the switch that makes the host's link look like LTE or cuts it, and the measured ceiling of the host's link (about
53 Mbit/s each way). Two of the pieces had changed the same deploy script in different ways; I joined them so that both work
together and added a test for that, which is why a short review of this merge follows. The full test gate passed, the images
were built, and the host now runs the new build with the network log switched on, healthy. The measuring rows (the initial
window, the ask queue, congestion control under a policer, outages) can start, one at a time on the host. No decision is asked
of you.
