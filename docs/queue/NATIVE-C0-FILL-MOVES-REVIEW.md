state: done
started: 2026-12-25 03:07 UTC
heartbeat: 2026-12-25 03:13 UTC
by: J7zTKzyH
outputs: docs/queue/NATIVE-C0-FILL-MOVES-REVIEW/findings.md on claude/work-ledger; PR 860 not merged (B1); fix rows appended

## Plan

Decided: whether PR 860 (`claude/native-c0-fill-moves` 945019754) stands: C0's fill moves because of the server's BBR patch `ad291e2c1`.
1. Same runner: did the five builds run interleaved in one job, in a seeded order, and does b76b09bcc reproduce 12-22's deaths there (rows, not the page's word).
2. Cause not the machine: the arms' order and per-round host load from the rows; old/new split by run index; the no-patch arm differs from the new server only by `ad291e2c1` (git diff of the two `--bin` builds' sources).
3. Pre-registration: b22b2cdf4 and the amendment ef3865af5 both before the counted run 51696963328 (commit vs run start times); attempt 1 rows not counted.
4. Recompute 2/20, 20/20, 20/20, 3/20, 0/20 and the client-side first-send times from the committed rows.
5. Claims inside fixtures; the `phone.py --fill-arms` change: tests rerun, mutant redone; nothing outside the brief changed.
Ends "ready to merge: branch, commit" or fix rows (blockers append FIX and FIX-REVIEW).

## Resume

2026-12-25 03:13 UTC: 03:15 UTC: findings pushed (B1 blocker; m1-m4), fix rows appended. Next: line doc, ledger done.
2026-12-25 03:07 UTC: claimed. Next: the brief.

## Result

Done, not ready to merge: one blocker. Reviewed `claude/native-c0-fill-moves` 945019754 (draft PR 860), blind; findings in `docs/queue/NATIVE-C0-FILL-MOVES-REVIEW/findings.md`.
Held (measured, from the rows): one CI job on one runner ran all 100 runs; order.tsv is the seed's shuffle; `old` died in 18 of 20 there, so 12-22's deaths reproduce and the runner did not set them. `new` and `new-nopatch` share the client byte for byte and differ by the one patch word, so the patch, not the machine, is the cause. Pre-registration and its amendment both precede their runs; runs.tsv recomputed byte for byte; the dying runs' silence on `cell` confirmed by the router's capture; tests pass, three mutants redone and killed.
B1: the verdict returns C0 fill rounds on "new, the build N runs", but Sitting 3 serves B5 (0e3174c89), which lacks `bbr-min-rtt-from-start` (ad291e2c1 is on neither main nor claude/release-v0); without it C0's fill died here in 37 of 40. The sitting's phone.py branch also lacks `--fill-arms`. m1: "37 of 40" in the Why paragraph is 35 of 40; m2 to m4 are a missing positive control, the patch's scope (necessary, not shown sufficient) and the plain words.
NATIVE-C0-FILL-MOVES-FIX and its review appended (not-before 12-25 03:13). Local gate not runnable (no WASM pkg); no CI on PR 860. The line doc is left to the fix row, which owns PR 860's branch.
For the owner, in plain words: the test itself is sound, and it shows the server's 12-23 congestion fix is what keeps the simplest client alive when Wi-Fi drops. But the server image planned for the phone sitting predates that fix. As written, the sitting would spend about 11 minutes and 0.4 GB on a client that the test says dies on that server. The fix row puts the sitting back to no C0 fill rounds until a server with the fix is built.
