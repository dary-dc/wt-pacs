state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 17:42 UTC
by: UXVsbntf
outputs: claude/dav1d-on-need 9bc229895, draft PR #649 into claude/release-v0

## Resume

2026-12-22 17:30 UTC: 17:30 run done, all three rules hold; result+docs pushed 9bc229895; gate running; next: gate log to ledger, draft PR into claude/release-v0, ledger.py done
2026-12-22 17:06 UTC: 17:06 counted run at 88/162 rows, pushed; ends ~17:35
2026-12-22 16:56 UTC: 16:56 counted run at 47/162 rows, pushed; ends ~18:00; then summary.py, verdict, docs, gate, draft PR
2026-12-22 16:45 UTC: 16:45 counted run started 16:41 (lab/dav1d-fetch/run.sh, 162 loads, ~27 s each, ends ~18:00); rows pushed as they land to lab/dav1d-fetch/rows/2026-12-22.jsonl; on resume: rerun run.sh OUT FIRST_ROUND for the rounds missing, then summary.py, verdict into the evidence page, README/design lines, gate, draft PR into claude/release-v0
2026-12-22 16:41 UTC: 17:45 protocol pushed c4d370904 (docs/client/evidence/dav1d-fetched-on-need.md §2026-12-22); waiting for demo-series dbts_b1-q8-g8; next: DIR=$PWD/demo-series ARMS=/tmp/arms CARGO_TARGET_DIR=$PWD/target lab/dav1d-fetch/run.sh docs/client/evidence/rows/dav1d-fetch-2026-12-22.jsonl
2026-12-22 16:41 UTC: 17:35 form (c) pushed 820c2d031 on claude/dav1d-on-need (tests mutated); driver lab/dav1d-fetch/ piloted (uncounted); worktrees /tmp/arms/{a,aa,c}; demo-series building dbts_a1,dbts_b1. Next: protocol §2026-12-22 in docs/client/evidence/dav1d-fetched-on-need.md pushed, then DIR=demo-series ARMS=/tmp/arms lab/dav1d-fetch/run.sh rows
2026-12-22 16:32 UTC: 16:45 claimed; branch claude/dav1d-on-need from release-v0 822bfd511 (local, not pushed); reading rig (lab/page-open, lab/proposals r5 on claude/proposals). Next: build form (c), write protocol page docs/client/evidence/dav1d-fetched-on-need.md §dated, push before run
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

Form (c) built on `claude/dav1d-on-need` (`820c2d031`, 5 product files + tests, mutated both ways); draft PR #649 into `claude/release-v0`, not merged.
Protocol pushed before any counted load (`c4d370904`); run 2026-12-22 16:41–17:28 UTC, 162 loads, arms a / A/A / c interleaved by seed, 9 rounds, none missed; result `9bc229895`, `docs/client/evidence/dav1d-fetched-on-need.md` §2026-12-22; rows `lab/dav1d-fetch/rows/2026-12-22.jsonl`.
Measured, all three rules hold: accepted, first picture c − a −263 / −253 ms (T 33 ms, the A/A spread), no dav1d asked, 636 450 B saved; refused −67 / −195 ms (T 63 ms; the −50..+50 prediction refuted on the good side, cause not shown); forced mid-group failure: frames 3–7 unshown in every arm and round (rule 3, open since 2026-11-12, holds).
Fixtures and limits: `dbts_a1-q8-g8-cut`, `dbts_b1-q8-g8`; one 4-core cloud container, software rendering, headless Chromium; 20 Mbit/s, 60 ms RTT, page TCP sharing the link; dev host uncompressed; cold only. No phone, no other engine.
What it gives a phone whose WebCodecs refuses AV1: nil — it fetches dav1d at once, as before, and this run shows it no slower.
Gate: runnable steps pass; not run here: the WASM client's build (no wasm-pack) and what needs it (prerequisites, contract runs, the viewer's page check); no CI workflow covers this branch. Log on the ledger.
No new defect found: the failure withholding its group's rest is REPLACED-DECODER-GROUP's.
For the owner: today every AV1 page downloads the 0.6 MB software AV1 decoder even when the browser's own decoder handles every frame. Now each decoder first asks the browser whether it can decode this series and downloads the software one only if the answer is no. On the test machine the first picture came about a quarter second sooner when the browser can decode, and no slower when it cannot. It is waiting for its blind review; nothing was merged. A phone's own answer to that question is still unmeasured.
