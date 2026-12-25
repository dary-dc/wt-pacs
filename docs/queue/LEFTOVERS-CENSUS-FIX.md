state: done
started: 2026-12-25 02:20 UTC
heartbeat: 2026-12-25 02:27 UTC
by: JoGZJnA7
outputs: claude/leftovers-census a21eba31c, draft PR 851; queue file abbbaaaec

## Resume

2026-12-25 02:26 UTC: page corrected (B1,B2,M1,m1-m3) at c35639878; next: docs/lines/native.md, then SIMPLIFY-NOW steps 4-5 in docs/queue-measure-2026-12-22.md on the ledger
2026-12-25 02:20 UTC: claimed; on claude/leftovers-census f012a120e; next: B1, B2, M1, m1-m3 in docs/lab-only-in-the-product.md
2026-12-25 02:20 UTC: claimed. Next: the brief.

## Result

Done. `docs/lab-only-in-the-product.md` on `claude/leftovers-census` c35639878, line doc a21eba31c (draft PR 851, updated); SIMPLIFY-NOW steps 4–5 corrected in the queue file (abbbaaaec). Documents only; nothing removed, nothing run.
B1: a §1 row for native dav1d's thread count (`decode.rs:44` `av1_threads(0)` over `decode.cpp`); nothing timed natively (searched, none); theory from dav1d.h 1.5.1 line 79, quoted: 0 is one thread per logical core, in each of `min(3, cores)` decoders. Verdict: set 1 when the crate is taken up, or a native measurement first for the no-link route with native decoders. §1's opener, §3 and the plain words corrected in place, dated.
B2: `--advise-tile-names` keep while PR 648's run is owed (arm A2, `lab/disk-readers/run.sh:40`, and on PRs 678, 705); dropped from step 4. Also found: `claude/code-the-product-runs:scripts/settings-owners.txt:8` names SIMPLIFY-NOW as that lever's owner.
M1: step 5's flip check as two one-line glues over one module via dynamic import() (theory, not run; fallback: the body twice); `d.dir` not recommended.
m1: step 4's and §2's file lists from the code at 2b7610d05 (`link.rs` dropped; `server.rs`, `planner.rs`, `pipeline.rs`, `Cargo.toml`, the absence check named). m2: the fill "three decoder workers on 3 cores". m3: 225 at about 00:50, 235 at 02:22 UTC, searches rerun and quoted.
Checks: `scripts/check_links.py` adds nothing (3 unresolved, all predating); gate not run (documents only).
Fixtures: none; code at `claude/release-v0` 2b7610d05, branches as fetched 2026-12-25 02:22 UTC.
For the owner: the browser app never splits one frame over several threads, but the paused native app's decoder does, using every core, and nobody has timed whether that helps; it should go to one thread when that app is picked up. One server switch first marked for removal is part of a planned disk test and stays until it runs.
