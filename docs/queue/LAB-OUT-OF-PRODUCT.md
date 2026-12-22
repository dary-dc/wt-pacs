state: done
started: 2026-12-22 16:25 UTC
heartbeat: 2026-12-22 16:49 UTC
by: gerqzdDw
outputs: claude/lab-out-of-product b1c7a996f, PR 637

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

Done: draft PR 637 into `claude/release-v0` (`claude/lab-out-of-product` b1c7a996f, merged with the release at 55da266aa); what was run: `docs/queue/LAB-OUT-OF-PRODUCT/checks.md`.
Server: the planner's served set, the link's byte stall and cwnd window, the tile-name advice and the two-frame fill window compile only under `lab-levers` (the stall arm kept there); default lib tests 170 → 159, lab-levers 177 unchanged.
Client: the clock's `raf`/`channel`/`wait` to `lab/frame-clock/sources.js`; the paint settle and its 230 lines of checks to `lab/paint-settle/` behind a module the lab passes; `settle.js` and `painter.js` out of the product image; the list no longer preloads `settle.js`.
Absence shown: `check_lab_absent.sh` now fails at 822bfd511 (stall literal in the default binary, `painter.js` shipped) and passes here. Found on the way: the paint bench's read settle was never applied (fixed); the settle check's "one poll" mutant survives before and after (README corrected).
Left, with reasons: the JS range pass (the npm stand-in reaches it through the product's `htj2k.js` in the gate's contract rig and ~28 lab scripts); the 100 ms progress throttle and the deferred GL start (product timing; this brief forbids behaviour changes).
Appended ISOLATION-NEED and its review: `connect` still refuses a page without cross-origin isolation for the `wait` clock, now a lab's.
Limits: the full gate did not run here (no wasm-pack, no docker) and no CI runs on this branch; the TS/WASM-dependent tests are unchecked.
For the owner: lab-only switches no longer ride in the server you deploy or the pages readers load; nothing a reader sees changes. Three small items stayed because removing them would change timing or break test rigs; one open question (does the product still need cross-origin isolation?) is queued.
