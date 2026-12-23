state: done
started: 2026-12-23 01:32 UTC
heartbeat: 2026-12-23 02:33 UTC
by: wXvyYnLE
outputs: claude/frames-over-http3-design 90f7cf3ba, PR 701 (draft)

## Resume

2026-12-23 02:16 UTC: run 51221367734 still in 'The cell' at 02:16; waiting
2026-12-23 01:56 UTC: run 51221367734 in 'The cell' since ~01:55; gate --quick log 9eaa04740 on the ledger (stops at the WASM prerequisite; server tests default/telemetry,lab-get and handover_test pass by hand). Next as before: artifact into docs/transport/evidence/frames-over-http3/2026-12-23/, Results, Verdict
2026-12-23 01:45 UTC: page pre-registered e8aec4745; workflow dbdc319c5 started run 51221367734. Next: wait for it (gh api repos/dary-dc/wt-pacs/actions/runs/51221367734), download artifact frames-over-http3 into docs/transport/evidence/frames-over-http3/2026-12-23/, read summary.txt and summary-fetch.txt, write Results and Verdict; push only docs/ (paths-ignore) so no second run starts
2026-12-23 01:43 UTC: 80866d6a9: lab GET root/pace/rows, emulator harness merged, lab-get-summary (tested, mutated), local headless dry ok. Next: write docs/transport/evidence/frames-over-http3.md (options, handover cost, pre-registered cell), push it, then add .github/workflows/android-emulator-frames-get.yml (draft in scratchpad wf-new.yml) and push to start the run
2026-12-23 01:32 UTC: claimed; branch claude/frames-over-http3-design from release-v0 2e57ee97a; next: read sources, write docs/transport/evidence/frames-over-http3.md (options, handover cost, pre-registered cell)
2026-12-23 01:32 UTC: claimed. Next: the brief.

## Result

Done: `docs/transport/evidence/frames-over-http3.md` on `claude/frames-over-http3-design` `90f7cf3ba`, draft PR #701 into `claude/release-v0`. Pre-registered at `e8aec4745`, then run 51221367734 at `dbdc319c5`.
The cell ran on the product's `series-server` (`lab-get`) and its downloader: Android 16 emulator, Chromium 162, 10 rounds of three arms in a seeded order, no cellular up at each drop, 0 void. It shows behaviour only, no phone time.
Measured:
- The fill as one ranged `GET` moved at 10 of 10 drops and 10 of 10 returns. No frame was lost, none was asked again, and each body matched its SHA-256.
- The WebTransport session beside it died at 20 of 20 switches, with one re-dial each.
- A `GET` per frame moved at 10 of 10 drops and 5 of 10 returns. At the other 5 returns the next `GET` opened a new connection.
The `fetch` prediction was refuted as worded: 9 moves had no `GET` open at the switch's stamp. Read at the instant Chromium acts, the source's rule holds in 18 of 20. That reading was made after the run and is derived.
The job failed after the rounds because the reading tools (`summary`, `order`) stopped at the fetch rounds. Both are fixed and tested. The rows were read by the fixed tools and are not rerun. Run 51228945498 was cancelled in setup and is not counted.
Lab code only: `--lab-get-root`, `--lab-get-pace-ms` and `--lab-get-rows` on `lab-get`, tested and mutated. The gate step `cargo test --features lab-get` was added.
Not run here: `gate.sh --quick` stops at the WASM prerequisite (log 9eaa04740 on this branch). The server tests, handover and emulator tests, and fetch-range pass when run on their own.
No fix row appended: the defect (WebTransport dies at every switch) has a structural fix, a second wire, which the owner decides.
Owner: whether to build (b) and only (b). That means the fill by ranged HTTP/3 `GET` on the server's own endpoint, in Chromium on Android, behind a flag, with WebTransport keeping the asks. First comes the smallest trial, the phone's migration cell with `fetch-fill` against `built`. It would be refuted if the fill dies at most of the phone's drops, or if the reader's wait is not shorter than 1.6–2.7 s.
