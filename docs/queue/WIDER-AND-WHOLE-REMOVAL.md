state: done
started: 2026-12-31 20:21 UTC
heartbeat: 2026-12-31 20:50 UTC
by: Q1Q8g6gm
outputs: claude/wider-and-whole-removal af56dbfd20, PR 1102 (draft)

## Resume

2026-12-31 20:30 UTC: af56dbfd20 pushed; PR 1102 body and title set to the owner's decision, still draft; next: read CI's gate on af56dbfd20 (check-runs of the commit), then ledger.py done
2026-12-31 20:29 UTC: af56dbfd20 pushed: line doc; local gate stops at the WASM prerequisite (not built here, needs a toolchain install), its client unit tests, budget, settings and links run by hand; next: PR 1102 body, CI read
2026-12-31 20:26 UTC: bf0045a595 pushed: m1-m3 closed, removed names open nearby, design Decided row; next: gate --brief, PR 1102 body, shared files with claude/ordered-list-only, line doc
2026-12-31 20:21 UTC: claimed. Next: the brief.

## Result

Done 2026-12-31. `claude/wider-and-whole-removal` at `af56dbfd20` (draft PR 1102 into `claude/release-v0`, still draft, title and body now the owner's decision of 12-31).
Base: `claude/release-v0` is still `8f4e57e66`, the draft's own base, so no merge was needed and none was made.
Closed (read and run): m1, the cached frame in a group that fails its decode has its test again on a *nearby* visit that finds the group kept; it is decoded once more from its keyframe, both from the cache, nothing asked of the wire, three mutants caught (no retry from the keyframe; the retry from the wire; no regroup on the second failure). m2, `docs/client/design.md` and `docs/adr/stream-shape.md` no longer name removed code. m3, `toCache` inlined.
A saved choice or a link naming `wider` or `whole-series` opens *nearby* without an error (`presets.js`; its test caught both mutants).
The decision is a row of the client design's *Decided* (moved from *Open*), and `client/README.md` §Data usage has one line on what the two gave and what is lost, linking `keep-ahead-depth.md` §8, which stays. The client line doc is updated.
Gate: this container stops at the gate's prerequisite step (no WASM transport build; building it needs a toolchain install, which a worker does not do). Run by hand: every client unit test the gate names, the comment budget, the settings guard, the doc links (3 unresolved, already there before this change). CI on PR 1102 at `af56dbfd20`, run 53033513428: gate (product, lab, native), parts and deploy all green (read through the API).
Shares four files with `claude/ordered-list-only`: `client/transport/downloader.js`, `downloader.test.mjs`, `ask-order.test.mjs`, `docs/glossary.md`. Whichever merges second has to resolve them.
In plain words: the two removed settings are gone for the release, and old links and saved choices now open *nearby* instead of failing. The one test the draft lost for a behaviour that stays is back, and it is checked. Nothing else changed. The review row decides whether it is ready; the coordinator merges it after that.
