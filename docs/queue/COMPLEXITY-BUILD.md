state: done
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 00:16 UTC
by: DoKASMTQ
outputs: claude/work-ledger 53e8351da, docs/queue/COMPLEXITY-BUILD/page.md, no PR

## Plan

Decides: which mechanisms in `deploy/`, `scripts/`, `.github/`, the gate and the image builds at `claude/release-v0`
`aa8e4958e` earn their cost. Reading only; no code edited, nothing deleted.
1. List every mechanism in the four areas (file by file at that tip), skipping what `docs/paths-inventory.md`,
   the product-and-lab page, `docs/queue/COMPLEXITY-AUDIT-report.md` and `docs/reviews/` already say, and citing them.
2. Per mechanism: what it does; cost (lines incl. tests, states, options, defects from `git log --grep` and fix commits);
   benefit (the failure it stops or the number, labelled measured/derived/theory/source, with its condition);
   simplest replacement and what is lost; the cheapest experiment where evidence is missing.
3. Correctness, data-loss and security guards judged by the failure they stop, never by speed.
4. Order by cost over benefit; at most 15 rows in full, the rest one line each; push the page
   `docs/queue/COMPLEXITY-BUILD/page.md` here as it grows. Checked by: every cost line recomputable by a command in the page.

## Resume

2026-12-22 00:16 UTC: 01:05 page.md pushed. Next: line doc update, then ledger.py done
2026-12-22 00:14 UTC: 00:45 gate-steps.tsv pushed (CI step times). Findings so far: perf-nightly times nothing since 11-04 (BRANCH frozen); io_uring deploy surface vs measured tie. Next: Containerfile wasm stage, image.yml dev image, write page.md
2026-12-22 00:12 UTC: 00:25 plan pushed; reading release-v0 aa8e4958e (worktree /tmp/wt-rel). Next: CI step times from gate run logs, then page.md
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result

Done: `docs/queue/COMPLEXITY-BUILD/page.md` (skeptic's page, `claude/release-v0` `aa8e4958e`), raw step times in `gate-steps.tsv` (one gate run on a GitHub ubuntu-24.04 runner, 50850980975, caches warm, one run, no repeat). Nothing edited or decided.
Gate 934 s on the runner (measured): decoders' rebuild 200 s (a supply-chain guard, pays), lab steps 108 s, native-client steps 68 s.
Does not show its worth today, in order:
1. perf-nightly times nothing since 2026-11-04: its BRANCH `claude/av1-unified-mainbase` stopped (derived; the 12-21 run's build steps skipped, measured).
2. io_uring's deploy surface (883-line seccomp profile, limits, SELinux module, podman-compose) widens what Docker >= 25 refuses by default; the measured benefit is on NVMe misses, a tie on streaming; the deploy target is unmeasured (ADR's P0, a flag, no rebuild).
3. The dev image's arm64 push: 4 of the last 5 red image.yml runs.
4. scripts/pgo_build.sh: -13 % server CPU per MB measured, called by nothing.
5. wtcompat.py/quic_peek.py: a guard against a browser's WebTransport change that runs nowhere.
6-9. Lab and native steps in the product gate; two servers for the page's files; the decoders' rebuild (pays; a path filter would keep it).
Limits: defect counts are a floor (history enters through merges); step times from one run.
Owner: whether server CPU matters at release scale (row 4), and whether to schedule the browser check (row 5).
