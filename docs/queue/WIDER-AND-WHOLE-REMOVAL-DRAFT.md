state: done
started: 2026-12-30 21:12 UTC
heartbeat: 2026-12-30 21:51 UTC
by: YKDaCQCV
outputs: claude/wider-and-whole-removal 88cd87ac9, PR 1102 (draft, never to merge); docs/queue/WIDER-AND-WHOLE-REMOVAL-DRAFT/page.md

## Resume

2026-12-30 21:42 UTC: page.md pushed; branch 88cd87ac9, PR 1102; still waiting on CI's gate for 88cd87ac9, then ledger.py done with /tmp result
2026-12-30 21:31 UTC: page.md pushed (ledger 0d16d8929); branch 88cd87ac9, PR 1102; waiting on CI's gate for 88cd87ac9, then ledger.py done
2026-12-30 21:29 UTC: 6fd972e5d1 pushed, draft PR 1102 into claude/release-v0; gate's prerequisites and browser steps not runnable here (no WASM build, no decoder vendor), CI on PR 1102 is the check; next: page.md with the count, (3) and (4)
2026-12-30 21:26 UTC: 6fd972e5d1: unit tests, budget, links pass (links' 3 unresolved are the base's); gate's prerequisite refused: no WASM client build (wasm32 target and wasm-pack not installed, not installed here); next: browser steps by hand, page.md
2026-12-30 21:20 UTC: 1f78555775: client, lab, docs done; next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/WIDER-AND-WHOLE-REMOVAL-DRAFT/gate.log), then the count and page.md
2026-12-30 21:17 UTC: e1c02b81f: client/ and server reports range done, unit tests pass; next: lab/ users of wider/keepMs, docs, gate, page.md count
2026-12-30 21:13 UTC: claimed 21:15; branch claude/wider-and-whole-removal from claude/release-v0 8f4e57e66 (local, nothing pushed yet); next: remove keep part in client/, then tests, checks, lab, docs; then page.md count
2026-12-30 21:12 UTC: claimed. Next: the brief.

## Result

Done 12-30: *wider* and *whole series* removed whole on `claude/wider-and-whole-removal` `88cd87ac9` (draft PR 1102 into `claude/release-v0`; never to be merged or marked ready). The count is in `docs/queue/WIDER-AND-WHOLE-REMOVAL-DRAFT/page.md`.
Counted from the diff: client product −151 / +50 (net −101, not the ≈ 80 the earlier page said); server product 2 lines changed (the report's schema range 1 to 8, because `view.cachedAhead` goes); tests −266 / +30; page checks −11 / +9; lab −37 / +18; docs ±26.
The earlier count missed four things: the want's decode count, which existed only for the keep part (store, consumer, worker message, controller); the run's goodput timing; the report's schema; and the screen's and tests' cached-ahead reads. It also called the `uncached` message keep-only, but that message stays.
The server has no keep code of its own (read).
*Nearby*, *on demand* and the device's cache behave as before. Every client unit test passes, and so do `crafted.mjs`, the server's `reports` tests, the comment budget and the links.
The gate's prerequisite step and its browser steps were not run here: there is no WASM build and no decoder vendor, and the worker installs nothing. CI on PR 1102 at `88cd87ac9`: the whole gate passed (product, lab, native, deploy; run 52843922110).
On `claude/ordered-list`, read only: if the list became the only way, about −240 more product lines would go (the fill, `stream_frames`, `end_stream`; estimated), plus about −150 test lines, with about 500 test lines rewritten.
Lost (measured elsewhere, quoted; one series, `dbts_b1`): the scroll past the window +0.96 s, a short silence +0.36 to +1.24 s, and the jump inside the keep part ×1.37 and ×1.74. The far jump's +80 to +98 ms goes too. Offline reading through a long loss goes.
The one-way keep default proposed in keep-ahead-depth §9.2.1 would need most of the removed code back.
Lab harnesses that rerun recorded runs on pinned trees are left unchanged (keep-ahead-depth, read-ahead, return-seen-wait W/DW, ranked-deep-cause K).
Seen, not acted on: `store.js` `#order` is written and never read. It predates this branch and is not the keep part's; 2 lines, left as they are.
For the owner: keep both, keep *wider*, remove both (this diff), or fold a one-way K into the default (which keeps most of the keep part). The decision is yours, on PR 1102.
