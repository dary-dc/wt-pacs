state: done
started: 2026-12-23 04:35 UTC
heartbeat: 2026-12-23 04:46 UTC
by: jXxVtwRN
outputs: claude/fill-one-buffer, f78f47dff, PR 705

## Resume

2026-12-23 04:44 UTC: smoke passed (4 arms, F1 logs alone carry the lever warning), page §Results updated; running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/FILL-ONE-BUFFER/gate.log; then done
2026-12-23 04:40 UTC: PR 705 (draft into claude/disk-fills-first) at dfa55d35f: lever, tests, F1 arm, page, line doc trimmed to 12283 B; smoke of fill stage running in scratchpad (untimed); next: gate --brief --log to ledger tree, then done
2026-12-23 04:39 UTC: 89de00f7c lever+tests (5 mutants caught), then F1 arm in run.sh and page; next: smoke of the fill stage (untimed), gate, line doc, draft PR into claude/disk-fills-first
2026-12-23 04:36 UTC: branch claude/fill-one-buffer at 1062edaf6 (from claude/disk-fills-first); next: FillReader one-buffer lever in read_path.rs, LabLevers --fill-one-buffer, pipeline wiring, tests, run.sh F1 arm, page
2026-12-23 04:35 UTC: claimed. Next: the brief.

## Result

Lab lever and arm on `claude/fill-one-buffer` at `f78f47dff`, draft PR 705 into `claude/disk-fills-first`. Nothing was timed.
Code: `FillReader::reading_one_buffer` keeps the advice as today but starts no read of the next frame. The `--fill-one-buffer` flag (a `lab-levers` build) carries it through `Sessions` to every session's fill reader, the one the planner's fills use. The asked-frame reader doesn't get it. In the default build the only change is a flag that stays false, and the default build refuses the option.
Tests (measured, this container): with the lever, no read is in flight after `read`; without it, the next frame's read still starts; the advice is identical either way; the lever reaches the fill reader and leaves the tile reader alone; `Sessions` takes the flag. Five mutants were run, one per claim, and each failed a test.
Lab: `run.sh` gets a fourth fill-stage arm, `F1` (today's 10 MB send window, one buffer). The page's §3 now states what refutes the predicted tie, and only below the count where `F10`'s device is saturated. The budget at four arms is ~167 GiB (~231 GiB with `MEM_MAX`) on a 16 GiB host, up from ~151 and ~199 GiB. Server README and defaults list the flag.
Smoke (untimed, 4-vCPU cloud container, 20 GiB series on its virtual disk, one round): all four arms ran to the summary, and only F1's server logs carry the lever's warning.
Gate: it stops at the wasm package because wasm-pack is absent and was not installed. These steps passed instead: comment budget, line-doc size (codecs.md trimmed to 12 283 B), and series-server tests in the default, telemetry and lab-levers builds (`docs/queue/FILL-ONE-BUFFER/steps.log`).
In plain words: the server now has a test-only switch that makes a streaming session keep one frame in memory instead of two. The planned disk runs can then check whether the second frame buys anything. The theory says it doesn't, because the network library already holds about 10 MB ahead.
