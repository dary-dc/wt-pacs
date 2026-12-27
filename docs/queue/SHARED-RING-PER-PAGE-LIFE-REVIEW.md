state: done
started: 2026-12-27 21:41 UTC
heartbeat: 2026-12-27 21:46 UTC
by: fXPuqQiF
outputs: claude/shared-ring-per-page-life, 768b60a389, PR 1078 (reviewed, not merged); findings cff1496750

## Plan

Review of PR 1078 (`claude/shared-ring-per-page-life` at 768b60a389) against SHARED-RING-PER-PAGE-LIFE's brief, blind (§Reviews).
(1) Protocol 463bf88220 before the counted run 52172501933 (its head_sha and created time from the API).
(2) Mapped bytes recomputed from `rings.jsonl` / `maps-carrier.txt`: flat 16 MiB on the branch over 3 deaths, 32/48/64 on the parent.
(3) The mutants redone: the 3 Rust tests run, each mutant applied and shown failing; the reset removed shown failing (Rust).
(4) The reset's order against a dead page's last read, read in `lib.rs`, `android.rs`, `MainActivity.kt`: what makes the reset wait for every session to release the ring, and what the page can still read from a stale view.
(5) Nothing outside the brief changed; the simpler form looked for; the merge of the parent clean; gate steps runnable here.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 21:45 UTC: 21 carrier tests pass; 3 mutants redone, each fails its test; merged tree b8c96dd06f (scratch, with parent a9602d9f7c) clean: comment budget, line doc 12286 B, links same as parent, fmt, clippy; next: gate --quick on the scratch tree, findings
2026-12-27 21:43 UTC: rows recomputed (18 of 18 match, flat 16 MiB vs 32/48/64); protocol 21:10:53 before run 21:14:37; next: cargo tests and the 3 mutants in /tmp/wt-rev
2026-12-27 21:42 UTC: plan pushed; reading the code at 768b60a389; next: Rust tests and mutants in a worktree of the branch, rows recomputed, run vs protocol times
2026-12-27 21:41 UTC: claimed. Next: the brief.

## Result

Done. No blocker. Ready to merge: claude/shared-ring-per-page-life, 768b60a389 (PR 1078). Not merged.
Protocol 463bf88220 was pushed at 21:10:53, before counted run 52172501933 (created 21:14:37, at e70a239eae).
Recomputed from maps-carrier.txt (measured, android-36 x86_64 emulator, snapshot WebView 162, dbts_a1): all 18 of 18 rows match. The branch holds one 16 MiB mapping at one address through 3 deaths; the parent holds 32, 48, 64 MiB. The reset dropped 3.8 to 5.1 MB at the fill's death. Recovery 9 of 9.
Mutants redone here: the 3 new carrier tests each fail on their mutant, and 21 of 21 pass without one.
Order of the reset against a dead page's last read (read in the code): it holds. The reset is refused while any reader holds the ring, readers stop before run returns, and the reset and dials share the UI thread.
Minor, none blocks: m1 (theory): strong_count is a Relaxed load, and fence(Acquire) after it is a one-line fix. m2 (theory): a page that dies mid-handshake makes the next one wait for its port until the handshake ends. m3: two wording trims in the line doc. m4: the parent moved by one iOS commit, which merges clean.
Merged scratch tree: comment budget, line-doc size (12 286 B), links (none new), fmt and clippy pass. gate --quick stops at the missing WASM build, as the worker's did. CI's gate did not run.
Findings: docs/queue/SHARED-RING-PER-PAGE-LIFE-REVIEW/findings.md.
For the owner: the change does what it says. A crashed page no longer leaves 16 MB behind, the numbers check out, and the safety checks fail when broken on purpose. Two small theoretical gaps are noted for whoever next touches this code.
