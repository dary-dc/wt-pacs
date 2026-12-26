state: done
started: 2026-12-26 11:39 UTC
heartbeat: 2026-12-26 12:07 UTC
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

done 2026-12-26: `claude/server-cpus-by-load` 980f66ce4, draft PR 988 into `claude/release-v0`; page `docs/deploy/evidence/cpu-quota.md`.
Theory on measured costs; no run (none of its outcomes would move the choice; the brief runs one only if theory leaves it open).
* The quota (kernel `sched-bwc.rst`, `cgroup-v2.rst`, Docker's docs, quoted): 100 ms period. Two tokio workers alone never
  exhaust a 2-core quota; a pause of every session needs extra threads (the blocking pool, io_uring's workers), at most
  100 × (1 − q/k) ms once a period: under 50 ms on a 4-core host, 75 on 8 (derived). Below 2 cores of demand it changes nothing.
* Cost (derived from load-by-transport.md §7 at a5e352555: x86 runners, 20 Mbit/s a session, N ≤ 16, no phone, no ARM):
  WebTransport `bbr` 15–23 ms CPU a MB needed, `bbr-bound` 4.9–6.3, native QUIC 10–18, WebSocket 0.84–2.75 (process only).
  Cross-check: 16 × 20 Mbit/s predicts 0.60–0.92 core; the run saw 0.9 in exactly that cell.
* Two cores hold 7–10 fills at once at 103 Mbit/s (mobile median) on the default, 3–5 at 218 (fixed median), ~3× with
  `bbr-bound`; quiet readers cost ~nothing (keep-alive off). Readers held ~100–150 at one new series every 2 min (assumption).
* Verdict: keep 2 as the default, raise per host where more fill at once; keep the quota (the owner's 12-15 ask) over a weight.
  Refuted by a deploy's `cpu.stat` `nr_throttled` rising under 2 cores of use. Also fixed: README named a removed `exact` service.
* Gate here stopped at prerequisites (no WASM build tools; not installed); comment budget, line-doc size, links run by hand
  and pass (3 unresolved links pre-existing); CI on PR 988 green (gate product, lab, deploy, parts).
Owner: keep the hard cap (as asked 12-15), or trade it for a weight that lets the server use idle cores.
