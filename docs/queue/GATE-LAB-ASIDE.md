state: done
started: 2026-12-22 22:12 UTC
heartbeat: 2026-12-22 22:28 UTC
by: PaENfLYG
outputs: claude/gate-lab-aside 3e1ccc0fc, PR 676

## Resume

2026-12-22 22:27 UTC: a7ec25765 on claude/gate-lab-aside (gate.sh --parts, gate-parts.sh, gate.yml matrix + cache, nightly schedule gone, README); page docs/queue/GATE-LAB-ASIDE/page.md; next: draft PR into claude/release-v0, release line doc, gate log, done
2026-12-22 22:20 UTC: 7a28408f5 pushed (gate-parts.sh + test, gate.yml matrix, nightly schedule gone, README); guard mutants 7 of 7 caught; lab part running locally (/tmp/claude-0/lab-part.log); next: lab-absent mutant, native part, evidence page in docs/, line doc, PR
2026-12-22 22:17 UTC: 92fffca8a gate.sh --parts; next commit: gate-parts.sh + gate.yml matrix + nightly schedule removed; next: local runs of lab and native parts, guard mutants, evidence page
2026-12-22 22:14 UTC: Claimed; branch claude/gate-lab-aside from release-v0 524e57ed0; next: gate.sh --parts product,lab,native, gate.yml matrix from a parts job, nightly schedule removed
2026-12-22 22:12 UTC: claimed. Next: the brief.

## Result

Done: `claude/gate-lab-aside` 3e1ccc0fc, draft PR 676 into `claude/release-v0`; page `docs/queue/GATE-LAB-ASIDE/page.md`.
`scripts/gate.sh --parts product,lab,native` (by hand, all three by default). In CI, `gate (product)` runs every time. `gate (lab)` and `gate (native)` run as their own jobs only when `scripts/gate-parts.sh` finds a path they use (all three when the base is unknown). The perf workflow lost its schedule; its manual and label triggers stay.
Every gate run keeps the three absence checks, the four deploy tests and the host-name guards (scrub, runner, deploy agent), now outside the `lab:` steps. The `run`/`skip` lines are the old file's exactly.
Minutes (measured: one runner gate, 2026-12-21, warm caches, 934 s of steps): lab 99 s, native 68 s, product 766 s. The product job's saving (~157 s with the new `parts` job's start) is derived, not timed.
Mutants (measured): guards 8 of 8 caught; the parts' path sets 8 of 8 caught by the new test.
Local, 4-core container: `--parts lab` green (215 s, 2 named skips); `--parts native` green (13 s, 3 named skips).
Not run: the product part (no WASM client here; the gate log stops at its prerequisite) and the new workflow, since `gate.yml` does not fire on this branch. The first CI run after the merge is that check.
For the owner: lab tools and the paused native client no longer hold up every push's gate. They still run, in their own jobs, when code they depend on changes. A broken lab tool shows a red `gate (lab)` beside a green `gate (product)`. Nothing that guards the product was dropped, and each guard was broken on purpose and still caught. Nothing to decide.
