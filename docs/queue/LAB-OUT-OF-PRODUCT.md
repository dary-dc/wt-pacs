state: started
started: 2026-12-22 16:25 UTC
heartbeat: 2026-12-22 16:43 UTC
by: gerqzdDw
outputs: claude/lab-out-of-product aa2578212, no PR yet

## Plan

Decided (the removals brief, COMPLEXITY-SUMMARY item 3): its list behind `lab-levers` or into `lab/`, the server's stall arm kept in the lab build; what JUMP-WAIT and SENT-BYTES run on keeps working; no behaviour of the product changes. Base `claude/release-v0` 822bfd511.
1. Server, one commit: `cfg(feature = "lab-levers")` on the planner's `served`/`fill_resumes`, `link.rs`'s stall, `cwnd_ahead` and `within`, the tile-name advice and the two-frame window, with their tests; `cargo test` both builds.
2. Client, one commit each: the clock's `raf`/`channel`/`wait` sources, the paint settle and its check pages, `painter.js`, the JS range pass, each moved to `lab/` (or beside its only caller) behind a seam the lab passes in; the product's imports shown free of them by grep and by the bundle.
3. Not removable under "no behaviour changes": the 100 ms progress throttle and the deferred GL start are product timing, not lab code; named in the Result with the reason, not changed.
Options, simplest first: delete outright where nothing in `lab/` or `scripts/` uses it; else move to `lab/`; else gate. Ruled out: deleting what a lab script, JUMP-WAIT or SENT-BYTES still calls (grep `lab/`, `scripts/`, the two briefs).
Checked by: lines removed per area, the tests that covered each and where they now run, grep showing absence from the product build, `scripts/gate.sh --brief` (what the container cannot run named), CI's gate read after push.

## Resume

2026-12-22 16:43 UTC: 2026-12-22 18:50 UTC: pushed through 5a-docs commit (docs, absence check). Range pass, throttle, GL deferral left with reasons (Result). Running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LAB-OUT-OF-PRODUCT/gate.log; next: draft PR into claude/release-v0, line doc release.md PR row, ledger done.
2026-12-22 16:38 UTC: 2026-12-22 18:00 UTC: pushed claude/lab-out-of-product 19dcd7db5 (server arms under lab-levers), 30f625017 (clock sources to lab/), aa2578212 (settle to lab/paint-settle, painter.js out of the image). Next: the JS range pass, then docs and line doc, gate --brief, draft PR into claude/release-v0.
2026-12-22 16:29 UTC: 2026-12-22 17:00 UTC: plan pushed; server's lab arms gated under lab-levers in the work tree (planner, link, pipeline, read_path, server, lab_levers), building. Next: cargo test both builds, commit, push claude/lab-out-of-product; then the client's lab code (clock sources, settle, painter.js, range pass).
2026-12-22 16:25 UTC: claimed. Next: the brief.

## Result
