state: done
started: 2026-12-23 12:52 UTC
heartbeat: 2026-12-23 13:30 UTC
by: 6o1Lsceo
outputs: claude/wt-start-probe-rtt, d755e26f3, PR 739

## Resume

2026-12-23 13:19 UTC: counted run 51339877305 at a8468b2c4 running (waiting on it, background poll); gate log pushed (touched steps green; full gate stops at wasm-pack, not installed); next: download rows to lab/wt-start-mode/rows/1000-40-run-3.jsonl + trace, split.py > split-run-3.md, §11, line doc, done
2026-12-23 13:07 UTC: smoke 51338054957 read (WT 2 slow via ProbeRtt, WTs 2 fast, no ProbeRtt; not counted); counted run 3 pushed a8468b2c4; next: wait for it, download rows into lab/wt-start-mode/rows, split.py > rows/split-run-3.md, §11; gate needs the WASM client built first (client/transport/wasm/build.sh)
2026-12-23 12:59 UTC: draft PR 739 into claude/wt-start-mode; smoke run 51338054957 running; next: read it, then counted
2026-12-23 12:58 UTC: page §10 pushed at 45f48aaa1 (pre-registered); smoke pushed 977fd190c (workflow wt-start-probe-rtt.yml); next: read the smoke run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/wt-start-probe-rtt), then plan-clock-at-start.json mode counted (page 45f48aaa1), wait, commit rows, split.py, §11 result
2026-12-23 12:56 UTC: step 1 done at ebdafed22 on claude/wt-start-probe-rtt (patch + feature lab-probe-rtt-clock-at-start, test mutated 4 ways, gate line); next: arm WTs in lab/fast-link/run.mjs (--server-clock-at-start PATH, traced), workflow on this branch, page §10 pushed before any counted run, then smoke, then counted run 3
2026-12-23 12:52 UTC: claimed. Next: the brief.

## Result

Done, lab only. Patch `patches/quinn-proto-0.11.19-probe-rtt-clock-at-start.patch` (BbrConfig::build sets probe_rtt_last_started_at = Some(now)), applied only under the server feature `lab-probe-rtt-clock-at-start`; default build unchanged; test with and without the feature in the gate, four mutants fail it.
Page §10 pre-registered at 45f48aaa1; counted run 51339877305 at a8468b2c4: cell 1000-40, WT (today's bbr) against WTs (patched), both traced, ten rounds, 40 visits, GitHub ubuntu-24.04, Chrome 158 headless, kernel shaper, clean link; times compared only within the run.
Measured: late starts 13 of 20 (WT) against 0 of 20 (WTs); no ProbeRtt before frame 0 on WTs. But WTs's F0 median 278 ms against WT's fast 217 ms (+28 %, predicted within 10 %: refuted), and in 7 of 20 WTs visits BBR left Startup into a 0.25-0.36 MB window it never grew, no loss, pacing reading 2.4-3.0 Gbit/s: four plain fills 3.5-4.5 s (WT's slowest 970 ms), two jumps 321 and 398 ms (WT ≤ 109).
Verdict, scoped: not shown; not proposed for the default build; the 300-40 cell not run (its condition failed). Rows lab/wt-start-mode/rows/1000-40-run-3.jsonl, split-run-3.md, page §11-§12, design.md's open item, line doc.
Gate: gate.sh stops at its prerequisites here (wasm-pack not installed; not installed by this row); every touched step run one by one, green but 3 pre-existing unresolved links in files this row does not touch (gate.log). gate.yml does not run on this branch.
Action appended: WT-START-WINDOW-READ and its review (why the window freezes; source, offline replay, then a traced run).
For the owner: the fix removes the late start but exposes a second quinn BBR defect that leaves a fill 4-5 times slower in a third of visits; nothing in the product changed. Whether to make cubic-restart the default (design.md and the code disagree, §9) stays yours.
