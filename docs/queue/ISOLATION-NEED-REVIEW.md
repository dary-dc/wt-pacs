state: done
started: 2026-12-22 20:45 UTC
heartbeat: 2026-12-22 20:51 UTC
by: ymS31oAT
outputs: review of PR 665 at 77c8ed5b8: ready to merge; findings docs/queue/ISOLATION-NEED-REVIEW/findings.md at d8869e92b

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

Done. Blind review of claude/isolation-need 77c8ed5b8 (draft PR 665 into claude/release-v0): ready to merge: claude/isolation-need, 77c8ed5b8. Not merged (the brief). Findings docs/queue/ISOLATION-NEED-REVIEW/findings.md.
Each need traced: the viewer's cine is `timeout` (viewer.js:138, view.js:162); `pixels: "shared"` is a lab key set only through lab/viewer/levers.js; the three shipped decoders' memory sections re-parsed here, flags 1 (not shared), glue without SharedArrayBuffer/Atomics; transport WASM built without atomics (read); other SharedArrayBuffer uses are check and test pages.
Mutants (node 22): the parent's refusal, a decode:false-only refusal, the lab guard deleted, inverted, and unconditional: all five killed.
Scope: 11 files, all in the brief; the nginx headers kept, only their now-untrue comment changed. Two nits, no fix row.
Gate: --brief stops at the missing transport WASM pkg (no wasm-pack here, not installed); run instead: the gate's 39 node tests, comment budget, check_lab_absent, deploy tests: all pass. Browser steps and contract run not run.
For the owner, in plain words: the change lets the viewer start on a page served without the three "isolation" headers, because nothing the product actually runs needs the shared memory those headers unlock; only two lab tools do, and the one in the page's path now checks for itself. I checked each claim against the code and the shipped decoder files, and broke the code five ways to confirm the tests notice. It is safe to merge; it changes nothing for the deployed reader, since the headers stay.
Owner decision (unchanged from ISOLATION-NEED): keep or drop the three isolation headers on the deploy.
