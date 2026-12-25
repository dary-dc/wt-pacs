state: started
started: 2026-12-25 02:43 UTC
heartbeat: 2026-12-25 02:43 UTC
by: dPiT1FSz
outputs: (none yet)

## Plan

Decides: whether PR 854 (`claude/release-gather-7` at `7a6c9b467`) is ready for the owner's one merge into `claude/release-v0`.
1. Each part: the merge's second parent is the reviewed commit the brief names; the merge's diff against its first parent equals the part's own diff (reviewed commit against its merge base) but for conflicts the merge commit names. Checked by `git diff` of the two diffs, part by part.
2. The two left out: 736's fix shown on the release (its test there); 786's revert exact (`git diff` of merge and revert), its failure read in run 51703365772.
3. The fixes past the merges (045ed37c2, 50e3ee42d, 737's port, 3af04b693): read, each simplest form looked for, each mutated where a test should catch it.
4. Nothing outside the brief: the branch against the release holds the parts, the named fixes and line docs only.
5. CI's run 51704977780 read; local `cargo test` of native-client and series-server rerun; gate as far as the container runs it.
Ends "ready to merge: branch, commit" (the owner merges; this row does not) or fix rows appended with their reviews.

## Resume

2026-12-25 02:43 UTC: claimed. Next: the brief.

## Result
