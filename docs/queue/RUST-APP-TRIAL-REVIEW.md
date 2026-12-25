state: done
started: 2026-12-25 19:52 UTC
heartbeat: 2026-12-25 20:17 UTC
by: D8sD9rT9
outputs: findings docs/queue/RUST-APP-TRIAL-REVIEW/findings.md on claude/work-ledger 1d4db09a9; PR 901 not merged; RUST-APP-TRIAL-FIX appended

## Plan

Blind review of RUST-APP-TRIAL (PR 901, `claude/rust-app-trial` 24ee286bb) by §Reviews and its brief. Decides: ready to merge, or fix rows.
1. Protocol first: `f1ed349a7` and the amendments against the counted run's start (commit times vs run 51817083202's).
2. Rows: download run 51817083202's artifacts, rerun `verdict.mjs` on them, recompute each number in §Results; sums.txt against the files.
3. Mutants: break `verdict.mjs`'s exactness and network checks on purpose, each must fail on the counted rows.
4. Claims rerun: a second attempt of the same run (same commit), its verdicts read against the first.
5. Recount lines by language (non-empty, generated apart) and the sizes.
6. Outside the brief: `lab/Cargo.lock` changes to existing packages, `lab/safari-session/macos_build.py`.
7. Arms below best: the Android swipe's parameters; the copy out of the GPU.
8. Screens: what a reader would miss first in the screenshots.
9. Line-doc size step on the branch merged onto `claude/release-v0` in a scratch tree; gate.
Findings in `docs/queue/RUST-APP-TRIAL-REVIEW/findings.md`.

## Resume

2026-12-25 20:11 UTC: Gate --quick --no-browser --parts lab OK on a scratch merge onto release-v0 (log in RUST-APP-TRIAL-REVIEW/gate.log, not yet committed). Waiting on attempt 2 of run 51817083202; next: read its verdicts, append RUST-APP-TRIAL-FIX and its review, done.
2026-12-25 19:59 UTC: findings.md pushed (B1: lab/Cargo.lock drift fails dep_audit; M1 crop and fitted bound; M2 amendment 7 s after counted run; m1-m5). Running: gate --quick --no-browser --parts lab on a scratch merge onto release-v0; attempt 2 of run 51817083202. Next: read attempt 2 (gh api repos/dary-dc/wt-pacs/actions/runs/51817083202/attempts/2/jobs), append fix rows, done.
2026-12-25 19:55 UTC: Steps 1-3 done (protocol timeline read; run 51817083202's artifacts re-judged: verdict.mjs reproduces both verdict.jsonl exactly, sums and committed rows match; 7 data mutants caught). Attempt 2 of run 51817083202 started 20:1x UTC (same commit 61b7d89f9) as the claims' rerun; next: lines recount, Cargo.lock, screens, then read attempt 2: gh api repos/dary-dc/wt-pacs/actions/runs/51817083202/attempts/2
2026-12-25 19:52 UTC: claimed. Next: the brief.

## Result

Blind review of PR 901 (claude/rust-app-trial 24ee286bb): not ready to merge; one blocker, fix row appended (RUST-APP-TRIAL-FIX and its review). Findings: docs/queue/RUST-APP-TRIAL-REVIEW/findings.md.
Rerun: verdict.mjs on run 51817083202's artifacts reproduces both verdicts exactly; committed rows and sums are the run's; every number in §Results recomputes; 7 of 7 mutants of the verdict caught; attempt 2 of the same run on 61b7d89f9 repeats every claim (rows in attempt-2/). Lines recounted: as the page, plus build.rs's 3 lines of Rust counted as Cargo; the toolkit's 679 lines of Java confirmed from crates.io.
B1: rust-app in the lab workspace adds 47 entries to lab/Cargo.lock at versions Cargo.lock lacks (four bumps of shared crates, 280 new packages); dep_audit.py's lab_lock_follows_root() fails, so CI's gate would be red (skipped locally without cargo-audit, as in the trial's own gate).
M1: the screens show a 1:1 centred crop, 57 % of the frame upright and 17 % rotated, no fit, zoom or pan; the fitted paint it replaced was 2 to 4 codes off on the emulator, over the 1-code bound docs/native/README.md holds it to.
M2: one protocol amendment pushed 7 s after the counted run started; the counting rule moved past two runs that painted (both reported).
M3: the drag check passes any move above frame 0: attempt 2 moved 1 frame of about 27 and "held".
Minors m1 to m6 (iOS size unit, line count label, merge conflicts and line doc 12 694 bytes after merge, a copied holder, an invisible slider track, a racing first step on iOS).
A reader would first miss the whole image, then the slider's extent.
Gate: --quick --no-browser --parts lab OK on a scratch merge onto claude/release-v0 (log in RUST-APP-TRIAL-REVIEW/gate.log); the full gate needs the WASM build, absent here; CI's gate did not run on PR 901. Line doc not touched (the branch is the trial's; the fix row updates it).
For the owner: the all-Rust trial holds up when rerun, but its merge would break the repository's dependency check, its screens show only the middle of each image, and its drag test can call a broken drag working; a fix task is queued.
