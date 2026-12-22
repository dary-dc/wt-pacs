state: started
started: 2026-12-22 20:45 UTC
heartbeat: 2026-12-22 20:47 UTC
by: ymS31oAT
outputs: (none yet)

## Plan

Decided: whether `claude/isolation-need` (PR 665) is ready to merge into `claude/release-v0`, or which fix rows it needs.
1. Each need the page lists traced to the code at the branch's base and to its quoted source (MDN, emscripten, wasm flags): re-read the code paths, re-derive the WASM memory flags from the shipped binaries.
2. The tests: run them on the branch, then on the parent; mutate the dropped refusal and the lab guard by hand and see the tests fail.
3. Diff scope: nothing outside the brief (consumer.js refusal, lab guard, docs, page); simpler form looked for.
4. Comment budget and the gate's runnable parts on the branch.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file with their reviews.

## Resume

2026-12-22 20:47 UTC: needs traced (claims hold; WASM memory flags 1 re-derived), 5 mutants killed (parent refusal, decode:false-only, guard deleted, inverted, guard unconditional); next: gate --brief on claude/isolation-need 77c8ed5b8 in /tmp/claude-0/mut, then result
2026-12-22 20:45 UTC: claimed. Next: the brief.

## Result
