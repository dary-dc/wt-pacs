state: done
started: 2026-12-25 01:18 UTC
heartbeat: 2026-12-25 01:24 UTC
by: EjgYCXqV
outputs: claude/work-ledger 50af40eef: findings, LEFTOVERS-CENSUS-FIX rows; PR 851 not merged

## Plan

Decided: a blind read of `docs/lab-only-in-the-product.md` on `claude/leftovers-census` (PR 851) against the code at its base
`2b7610d05`; docs only, nothing merged, nothing built. Simplest first:
(1) each "nobody uses it" (the three server levers, `d.threads`, `mainScriptUrlOrBlob`, the rest of the tree's list) searched
again: the tree, the lab, CI workflows, the open branches' lab scripts; a hit refutes it.
(2) each "keep" (shared pixels, isolation headers, anything kept for a pending row) attacked: does the named row or user exist,
need it, and does the cited measurement say what the page says it does.
(3) the numbers (17–30 %, < 3 %, ×1.00) read again at their sources; the dav1d README edit and the queue edits (SIMPLIFY-NOW
steps 4–5, IOS-PAGE-THREADS-FIX held) checked against the page.
(4) links and the line doc; gate steps the container can run.
Checked by: each finding with its command and its output; ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-25 01:22 UTC: Read done at f012a120e: B1 client/native/src/decode.rs:44 av1_threads(0) missed; B2 --advise-tile-names is arm A2 of lab/disk-readers/run.sh (PRs 648, 678, 705); M1 flip-glue cannot read its own URL; m1 step 4 file list; m2 fill cores. Next: findings.md, fix rows, link check, done.
2026-12-25 01:22 UTC: Read done at f012a120e: B1 client/native/src/decode.rs:44 av1_threads(0) missed; B2 --advise-tile-names is arm A2 of lab/disk-readers/run.sh on PR 648/678/705; M1 flip-glue cannot read its own URL (new Function eval); m1 step 4 file list; m2 fill cores. Next: findings.md, fix rows, link check, done.
2026-12-25 01:18 UTC: claimed. Next: the brief.

## Result

Done, with blockers: PR 851 (`claude/leftovers-census` `f012a120e`) is not ready to merge. Findings: `docs/queue/LEFTOVERS-CENSUS-REVIEW/findings.md`.
B1: the native client sets one frame's dav1d threads to "0 = number of logical cores" (`client/native/src/decode.rs:44` `av1_threads(0)`, through `ingest/coded-frames/decode.cpp`), and nothing measures that. So "nobody in the product" and §3's "nothing on the native part's list" are wrong for the no-link routes that now come first.
B2: `--advise-tile-names` is arm A2 of `lab/disk-readers/run.sh` on PR 648, which is reviewed ready to merge with its run owed, and on PRs 678 and 705. By the page's own rule it is kept, and SIMPLIFY-NOW step 4 drops it.
M1: `flip-glue.js` cannot take `?all` from its own URL, because it is evaluated as a `new Function` body in a module worker. Step 5 needs a form that works.
m1: step 4's file list is wrong (`server.rs` not `link.rs`; `Cargo.toml:25` and `check_telemetry_absent.sh:42,44` left out). m2: the HTJ2K fill ran on 3 cores, not 4. m3: the branch count needs its time.
Held up: the glue checks, `--fill-resumes-after-asks` and `--hold-sessions` with no runner on 233 branches, every other keep's user, and the 17–30 %, < 3 % and ×1.00 at their sources.
Fix rows: LEFTOVERS-CENSUS-FIX (due 01:45) and LEFTOVERS-CENSUS-FIX-REVIEW, appended. No row needed this review, so none is re-pointed.
Fixtures and limits: no run; code at `2b7610d05`; branches as of 01:20 UTC; nothing from a shell history or from a branch older than 12-10.
Gate: docs only; links checked clean on the census's files; the full gate was not run here and CI did not run. Line doc not edited: the branch is the census's, and the fix row updates `docs/lines/native.md`.
Plain words: the census is mostly right. The web product never splits a frame over threads. But the native client already does, untested, and one lever it would delete is still needed by a planned disk measurement.
