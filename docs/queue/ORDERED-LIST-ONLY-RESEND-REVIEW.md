state: done
started: 2027-01-01 03:57 UTC
heartbeat: 2027-01-01 04:04 UTC
by: 9Wgyasak
outputs: claude/ordered-list-only, 27eebeff2a, PR 1110 (reviewed, not merged); docs/queue/ORDERED-LIST-ONLY-RESEND-REVIEW/

## Plan

Blind, §Reviews (queue-measure-2026-12-22.md), on `claude/ordered-list-only` at `27eebeff2a` against its parent before the row (`ed67c3cb7e`/`50ede1eddb`).
1. (1) The merge: diff the merge against both parents; the conflict resolution (downloader and its test) keeps both sides' intent; nothing of PR 1102 lost.
2. (2) The passed step: read `view/store.js`'s settle against the brief (passed, not failed; newest always comes; a late frame kept); grep the viewer for a need of the passed frame; rerun the new node test and the mutant (settle removed) and see it fail; the evidence line corrected and dated.
3. (3) `git grep -i forget` over wire, page, server, WASM, tests, docs; the rename's rules unchanged (diff of server logic beyond names).
4. (4) `WIRE.md` §The list: a few lines, what the brief says, nothing more.
5. Outside the four: `scripts/perf_counts.mjs` counts a `want`; the baseline unchanged; nothing else outside the brief.
6. Server tests and node tests rerun here; `gate.sh --quick --no-browser --brief`; CI's product job read on `27eebeff2a`.
Ends "ready for the trial: branch, commit" or fix rows (with their reviews, added to ORDERED-LIST-ONLY-TRIAL's needs). Not merged.

## Resume

2027-01-01 04:02 UTC: node tests rerun (controller 86/86), settle mutant killed; over-broad settle mutant survives node tests (m1 candidate); gate here stops at the wasm pkg prerequisite as the row's did; CI product green read on 27eebeff2a; next: the browser on-demand check over ts, and its mutants
2027-01-01 03:58 UTC: read: the merge (release files kept, conflicts resolved to lists-only wire + release's keep-part removal), the settle in view/store.js, the rename (word-level pure), WIRE.md; next: node tests + mutant, cargo test, gate --quick --no-browser, the browser check and its mutant, CI read
2027-01-01 03:57 UTC: claimed. Next: the brief.

## Result

**Done: ready for the trial: `claude/ordered-list-only`, `27eebeff2a`** (PR 1110, draft, not merged). No blocker. Findings are in `docs/queue/ORDERED-LIST-ONLY-RESEND-REVIEW/findings.md`.
* The merge: only the downloader and its test conflicted, and they resolved to the lists-only wire plus PR 1102's removal of the keep part. 38 of the release's 42 files are byte-equal to the release's. Each of the other 4 was also changed on the lists side.
* The passed step: rerun here. Node test 86/86. With the settle removed, the node test fails, and the browser check (ts) fails 3 runs of 3, at page 9, 11 and 5 of 20. Nothing in the viewer needs the passed frame.
* The rename is names only (word diff with the forms masked: both sides identical). No `forget` is left for the wire field.
* `WIRE.md` says what the brief asks. The perf counter's port to `want` matches its unchanged baseline (CI: 9 as in the baseline).
* CI run 53082900938 read: `gate (product)`, `deploy` and `parts` success; native and lab red, as listed. The gate here stops at the wasm pkg prerequisite, as the row's did.
* m1 (minor, a test only): a mutant that settles even a still-wanted wait survives every check. `m1-test.patch` kills it (87/87, and 86/87 on the mutant), and goes with the next row that writes to the branch.
Fixtures: loopback, headless Chromium with SwiftShader, a 3-frame grey series; ts here, wasm on CI only; nothing timed.

**For the owner:** The lists-only version is ready for its trial. I checked the four changes one by one.
* The release merged in cleanly: nothing of it was lost.
* The page no longer waits for a frame the reader has stepped past. I broke that fix on purpose, and the check caught it every time.
* The rename from `forget` to `resend` changes only names.
* The wire doc explains why `resend` exists.
One small gap: nothing tests that the page keeps waiting for a frame the reader still wants. I wrote that test and it is ready to add. It changes nothing the trial measures.
