state: done
started: 2026-12-27 23:55 UTC
heartbeat: 2026-12-28 00:37 UTC
by: yWopx5fh
outputs: claude/page-redials-on-a-full-memory dfb9f72c3, PR 1082 (draft, not merged)

## Resume

2026-12-28 00:21 UTC: a31a59b96 pushed; run 52192429911 (the counted rerun at a31a59b96) in progress since ~00:20; next: download its artifact page-redials-full-memory, commit rows under docs/app/evidence/redial-while-the-page-holds-the-memory/run-52192429911/, redials.py, dated section, line doc, ledger done
2026-12-28 00:07 UTC: a31a59b96 pushed; gate not runnable here (no WASM client, no install allowed): carrier tests 20/20, TS tests, type-check, contract 468/469 (only transport-wasm, unbuilt); CI gate does not run on PRs into route-a. Waiting on run 52192429911 (a31a59b96, the counted rerun); 52191576034 at e42a1efe8 (carrier only) not counted. Next: gh run artifact download, commit rows under run-52192429911/, dated section
2026-12-28 00:06 UTC: a31a59b96 page M1/M2 + fake + 4 clauses (mutated). Next: rerun slow-5000 beside fill via the workflow page-redials-full-memory.yml (push to branch triggers), read run, add dated section
2026-12-27 23:59 UTC: e42a1efe8 carrier B1 fix + test (mutated: fails). Next: frame-session landing keeps hold (M1), portLink giveBack tells sink (M2), fake-app Places whole/waitsOnPage, contract clauses; then rerun slow 5000 via .github/workflows/page-redials-full-memory.yml
2026-12-27 23:55 UTC: claimed. Next: the brief.

## Result

B1, M1, M2 closed on `claude/page-redials-on-a-full-memory` (PR 1082, draft, not merged): carrier `e42a1efe8`, page `a31a59b96`, evidence `dfb9f72c3`.
* B1: `lib.rs` tells `full` only when the oldest held place (the one the writer waits for) is told whole; a place told whole wakes the waiters so the hold is told once the page has it; `waits` now counts a take once. Test `a_writer_tells_full_only_when_the_page_holds_the_place_it_waits_for` fails with the 36319b366 rule and with the wake removed.
* M1/M2: `frame-session.ts` `landing` no longer ends the hold; every give-back in `portLink` (the unwanted frame's included) ends it; same rule in `fake-app.ts` `Places`/`bridge`. Four contract clauses (shared 78, journal 82 pass): the first two fail on 36319b366; the give-back two pass there (its landing ended the hold) and fail on their mutants.
* Rerun 52192429911 at a31a59b96, workflow as written (*measured*, API 36 emulator, WebView 162, dbts_a1, one run, behaviour only): slow 5000 1 and 1 dial, 1.025 and 1.044 sent per byte needed, the ring written once (67 812 891); fill 1.024/1.028; slow 1000 1.035/1.025; mutant (page ignores `full`) 12 dials, 2.83. The open re-dial is gone; the old 1-dial 1.11 was ~5.9 MB written twice on one dial (*derived*, cause not read). Run 52191576034 (carrier change alone) not counted.
* Gate: `scripts/gate.sh` stops at its prerequisite here (no WASM client; installing wasm-pack is not allowed to a worker). Run instead: carrier 20/20, TS tests, type-check, comment budget, contract 468/469 (the one failure is transport-wasm, unbuilt). CI's gate does not run on a PR into `claude/route-a-app-shared-memory`. Line doc 12 287 bytes, target an ancestor.
* Next: PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-REVIEW.
In plain words: the app was saying "wait, I'm busy with your data" even when it was only busy with its own half-written data, which could hide a dead connection; and the page stopped trusting that message too early, which caused the one leftover re-dial. Both are fixed and tested. On the emulator a slow page now connects once and receives about 1.03–1.04 times what it needs, like a fast one.
