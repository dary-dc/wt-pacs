state: done
started: 2026-12-25 13:42 UTC
heartbeat: 2026-12-25 13:57 UTC
by: n3T79z5c
outputs: claude/plan-parity-rust, da79093cf, PR 880

## Resume

2026-12-25 13:53 UTC: results + verdict pushed da79093cf; next: gate --brief (log to ledger tree), draft PR into claude/release-v0, done
2026-12-25 13:52 UTC: wire layer pushed 786b8bf00 (lab/plan-parity/wire.mjs, wire-rows.json); mutants red both sides; next: results §2-§5 in docs/native/evidence/plan-parity.md, design.md line, line doc, gate, draft PR
2026-12-25 13:50 UTC: rig + rows pushed 874caae98 (lab/plan-parity: rig.mjs, gestures.json, rows.json, plan-probe crate); mutations red both sides; next: wire layer (browser downloader.js with fake transport vs Rust Asking), then results §2-§4, draft PR
2026-12-25 13:46 UTC: theory pushed 3aaefc605 (docs/native/evidence/plan-parity.md §1); libdecode built in scratch (ingest/tools.sh, BUILD=scratch); next: lab/plan-parity rig (rig.mjs + Rust probe crate), run, results §2
2026-12-25 13:43 UTC: claimed; branch claude/plan-parity-rust from claude/release-v0 2b7610d05 (PR 861 not in it); next: read both plans, write theory page, then the rig
2026-12-25 13:42 UTC: claimed. Next: the brief.

## Result

Done: `claude/plan-parity-rust` da79093cf, draft PR 880 into `claude/release-v0`; theory pushed first (3aaefc605), page `docs/native/evidence/plan-parity.md`.
Rig `lab/plan-parity/`: 16 gesture cases through the release's Controller/FrameStore and the Rust `view::Store` (plan-probe crate) over one stand-in downloader, virtual clock; 8 want cases through `downloader.js` and `view::Asking`. Both red on mutants in either plan, one browser mutant uncovered (named).
Measured, at 2b7610d05 without PR 861: the wire matches in 6 of 8 cases, every frame delivered in the same order. Where they part, the Rust fills only a want ascending all through.
The planner differs where a reader meets it: no reading direction (fast scroll, 4 of 24 frames not ready in the Rust), clamped ends where the browser wraps, turns asked again. It lacks presets, groups, level pictures, exact on request and the withheld set. Verdict: outcomes 2 and 3.
Price (estimated from the browser's line counts): ~50 lines of Rust for the differences, a few hundred for the whole behaviours, against a script engine.
Theory missed T10 (a series that fits: same, not different) and did not predict the 3-frame window's late frame in the browser.
Nothing to fix: the Rust plan serves no reader today; the browser's late frame needs a window of 4 frames or fewer, which no default reaches.
Limits: synthetic 60-frame series, same-size frames, g=1, window set in frames; no time is a reader's; the Rust's view loop is re-stated in the probe; the wider preset's asked count is the stand-in's.
Gate: --parts lab,native green; product part not run (WASM client prerequisite needs wasm-pack, absent); repo checks by hand passed but 3 pre-existing unresolved links in untouched files; CI did not run.
Owner: whether ~50 + a few hundred lines of Rust is the price to pay instead of a script engine in the app (for the app routes' ordering).
