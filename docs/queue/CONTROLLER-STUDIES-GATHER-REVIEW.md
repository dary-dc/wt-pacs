state: done
started: 2026-12-26 08:14 UTC
heartbeat: 2026-12-26 08:21 UTC
by: UtEW8wzr
outputs: claude/work-ledger docs/queue/CONTROLLER-STUDIES-GATHER-REVIEW/findings.md 4c6e424cd; PR 975 ready at 68364e04b, not merged

## Plan

Decided: a blind review of PR 975 (`claude/controller-studies-gather` 68364e04b); nothing merged (the row says not merged).
Checks, simplest first:
1. Each of the ten PRs: the commit its last review named is an ancestor of the tip (git merge-base), and that commit's diff
   against its own base is present at the tip outside the line doc (per-file `git diff` of the PR's added lines).
2. Conflicts: re-merge each in a scratch tree, compare the conflicted files with the tip; 963's `CubicClassify` removal checked against #905.
3. Minors: each finding file's items read, each mapped to a commit or a one-line answer.
4. No default changed: diff tip vs the base 26597eb66 on server defaults (tuning, main.rs flags, config).
5. 958 and 959 heads not ancestors and their added lines absent.
6. `link_facts.py` vs `docs/queue/PHONE-SITTING-C.md` facts; its test run.
7. cargo test, CI run read by number; line doc size in a scratch merge onto the target.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 08:17 UTC: 08:40 ten PR tips = named review commits, all ancestors of 68364e04b; 958/959 not in; every added line present at each merge except 963's tuning.rs doc line (merged with #905's removal, right); minor commits read (numbers unchanged, reorder/end_rtt recomputed); ledger M1-M4 and link_facts.py read against PHONE-SITTING-C.md, consistent; next: tests, mutants, defaults diff, CI read, line doc size
2026-12-26 08:14 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26, blind. PR 975, `claude/controller-studies-gather` `68364e04b`: **no blocker**. Not merged (the row says so).
Each of the ten PRs (941, 950, 955, 939, 935, 960, 962, 963, 964, 965) is in the tree at the commit its last review names, and that commit is its head today. 958 and 959 are not in the tree.
Conflicts: every line each PR adds outside the line doc is in its merge's tree, except one. 963's doc line for `CubicClassifyBound` was rewritten because #905 had removed `CubicClassify`. That is a comment, so no result changed.
The minors: each one is closed in place, or on the ledger, or answered. Those commits change words, not numbers; the reordering figures were recomputed here from `end_rtt.txt`.
No default changed: only `lab-levers` flags were added. `link_facts.py` matches `PHONE-SITTING-C.md` (q*, M3's `min_rtt > 0`, the 2 % bound, the 100 ms wake, the quiet sample, the outcomes, M2's count).
Reruns, on one cloud container with nothing timed: `cargo test` gives 197 and 222. Python and node tests pass. Five mutants fail their tests. A scratch merge onto `claude/release-v0` is clean, the line docs are within size and the comment budget is ok. CI run 51918232576 is green in all six jobs. `scripts/gate.sh` was not run here.
Minors for the next gathering row, none of which moves a verdict: m1, K2's band edge at equality is not pinned (a `<` mutant survives); m2, the clone test does not pin `rtt_latest`; m3, the Result's count of 220 tests is 222 at the tip. Details are in `docs/queue/CONTROLLER-STUDIES-GATHER-REVIEW/findings.md`.
ready to merge: claude/controller-studies-gather, 68364e04b (after PR 972)
In plain words: the one branch that gathers the ten controller and link studies holds each of them exactly as its reviewer approved it, with the small corrections made and no setting changed. It can be merged once PR 972 is in. Three small test and count gaps are noted for later; they change no conclusion.
Owner: merge PR 972, then PR 975, into `claude/release-v0`, and close the ten single PRs.
