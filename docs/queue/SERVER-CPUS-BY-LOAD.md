state: started
started: 2026-12-26 11:39 UTC
heartbeat: 2026-12-26 11:47 UTC
by: hYn3UoWX
outputs: claude/server-cpus-by-load 980f66ce4, PR 988

## Plan

Decided: keep `SERVER_CPUS=2`, raise it, or drop the quota for a weight (`cpu_shares`).
1. Theory from what is on file: CPU a session costs in a fill, a scroll, a quiet read (`docs/server/session-cost.md`,
   `docs/adr/disk-access.md`, `docs/transport/evidence/host-ceiling.md`, `sent-bytes.md`), per byte sent where per
   session is not measured; readers two cores hold at the common links (derived, labelled).
2. What a throttled reader sees: CFS bandwidth control's period and quota from the kernel's own documentation, quoted;
   the stall's length at 1 and 2 cores over a burst (derived).
3. If the theory decides it (two cores far from saturating at the links readers have, or plainly short), no run: say
   why. Otherwise a CI-runner workflow on this branch: quotas 1, 2, none interleaved in a seeded order, sessions raised
   until the runner saturates, pre-registered page pushed first.
4. Evidence page `docs/deploy/evidence/server-cpus.md`; `deploy/README.md` §Container settings *A CPU limit* and
   `docs/deploy/design.md` moved by it; compose comment kept one line; draft PR into `claude/release-v0`; gate.

## Resume

2026-12-26 11:47 UTC: 980f66ce4, draft PR 988. Gate here stops at prerequisites (no wasm-pack or wasm32 target; not installed, per the procedure); comment budget, line-doc size, links (3 pre-existing) run by hand and pass. Next: read CI on PR 988, then ledger.py done.
2026-12-26 11:46 UTC: ad49b5946 on claude/server-cpus-by-load: evidence page docs/deploy/evidence/cpu-quota.md, README, defaults, design, line doc. Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SERVER-CPUS-BY-LOAD/gate.log), draft PR into claude/release-v0, PR number into release.md, done.
2026-12-26 11:44 UTC: theory sourced (kernel sched-bwc, cgroup-v2, Docker, tokio 1.53.3; per-MB cost from load-by-transport.md at a5e352555); writing docs/deploy/evidence/cpu-quota.md on claude/server-cpus-by-load (no commit yet). Next: page, README §Container settings, design.md, push, PR.
2026-12-26 11:39 UTC: claimed. Next: the brief.

## Result
