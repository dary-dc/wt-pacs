# OPENING-RUN-SENT-TWICE-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/opening-run-sent-twice` at `51664e7c3` (PR 774, draft,
into `claude/release-v0` at `f893d7743`), 2026-12-23. Not ready to merge: B1. Fix rows appended:
OPENING-RUN-SENT-TWICE-FIX-2 and its review.

## What holds

* **The code** (read): one condition in `fillHandlers`' `onFrame` (`owed && !owes(from, to)`) and the helper `owes`;
  nothing else in `client/` changes but the test. The brief's (a), with a guard the brief did not name (`owed`); no
  simpler form found that keeps the guard's behaviour (B2 below shows the guard is load-bearing).
* **The test** passes at `51664e7c3` (`node client/transport/downloader.test.mjs`). Every client `*.test.mjs` passes on
  `claude/release-v0` (`f893d7743`) merged `--no-ff` with the branch in a scratch tree; the comment budget holds; no line
  doc over 12 288 B there.
* **Mutants redone** (`client/transport/downloader.js` at `51664e7c3`, run against the branch's test file):

  | Mutant | Killed by the branch's tests |
  |---|---|
  | M1 the old trigger back (`frame.frameIndex === to`) | yes: *frame 9 before 8 issues no run* (`[[0,9],[8,8]]`) |
  | M2 `owed &&` dropped | **no** |
  | M3 `owes` excludes `to` (`i < to`) | yes, four checks |
  | M4 `owes` excludes `from` (`i > from`) | **no** |
  | M5 `owes` always false | yes, four checks |

* **Pre-registration**: the page's protocol at `faba648f8` (committed 19:43:40 UTC) before the first counted row
  (`t` 19:49:35.975Z); the smoke round's commit `260fbf253` says not counted. Arms interleaved R F F R …, 24 visits, none void.
* **Rows recomputed** independently from `lab/next-run/rows/count-1223.jsonl` (not with `summary.py`): REL 10 of 12
  visits wrote frame 14 twice, FIX 0 of 12; link bytes over 9 669 305 B, medians 1.0502× and 1.0016×; refill end medians
  175.5 ms and 17.5 ms; FIX − REL paired by round, median −151.5 ms, bootstrap 95 % [−177.5, −129.0] (seed 7, 10 000
  resamples): the page's numbers hold. The two REL visits that wrote nothing twice end their refill at 9 and 10 ms, within
  FIX's spread (−9 to 49 ms): derived, the refill difference is the re-sent frame's.
* **CI**: no check run on `51664e7c3` (CI's gate runs on `claude/release-*` pushes only; §Merges).

## B1 (blocker): the FIX arm is not REL plus the fix

`lab/next-run/README.md` builds the FIX tree as `2f051f131` (the trial's tip) with
`git show 19cec357c:client/transport/downloader.js > client/transport/downloader.js`. That file is `claude/release-v0`'s
whole downloader with the fix, and `claude/release-v0` is 645 commits past the trial's merge base `524e57ed0`: against the
trial's file it differs by 184 insertions and 94 deletions (`git diff --stat 2f051f131 19cec357c -- client/transport/downloader.js`),
among them the re-dial count (`tries` 5 → 6), the stall clock (`issuedAt` → `owedSince`), `regrouped`, `fail` waking and
watching, and the trial's lab keys gone. REL ran the trial's own file. So the measured difference (twice 10/12 → 0/12,
−152 ms, 1.050× → 1.002×) is release-v0's downloader-with-fix against the trial's downloader, not the fix alone, while the
page (*the only difference … is `19cec357c`'s `client/transport/downloader.js`*), its verdict, `docs/client/design.md`'s
Decided row and the Result give it to the fix. The fix's own hunk (`git diff 19cec357c~1 19cec357c --
client/transport/downloader.js`) applies cleanly to the trial's file (`git apply --check`, this review), so the clean arm was
at hand. The unit test shows the mechanism in the release's code; the rig's numbers do not yet show its effect.

## m1 (minor, folded into the fix row): two of the fix's own conditions untested

M2 and M4 survive. Each is a reachable case: a run's first frame landing last (M4 issues `[0,0]` and the server writes
frame 0 twice), and a second copy of a run's frame landing after the next run was issued (M2 issues that run again, which
ends it on the server and re-sends its head). Two probes, added after `theNextRunWaitsForTheRunsFrames` in a scratch copy
of the test file, pass on the fix and fail on M4 and M2 respectively (and both on M1):

```js
async function probeFromLast() {
  const w = await wantWorld("probe-from", { decode: false, decoders: 0 });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 10 }, (_, i) => i) } });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 20 }, (_, i) => i) } });
  for (const i of [1, 2, 3, 4, 5, 6, 7, 8, 9]) w.onFill(frame(i));
  await settle();
  check(JSON.stringify(w.fills) === "[[0,9]]", `frame 0 last issues no run (${JSON.stringify(w.fills)})`);
}
async function probeUnowed() {
  const w = await wantWorld("probe-unowed", { decode: false, decoders: 0 });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 10 }, (_, i) => i) } });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 20 }, (_, i) => i) } });
  const run = w.onFill;
  for (let i = 0; i < 10; i++) run(frame(i));
  await settle();
  run(frame(9));
  await settle();
  check(JSON.stringify(w.fills) === "[[0,9],[10,19]]", `a frame not owed issues no run (${JSON.stringify(w.fills)})`);
}
```

Results: fix as pushed, both pass; M2 `[[0,9],[10,19],[10,19]]`; M4 `[[0,9],[0,0]]`; M1 both fail.

## m2 (minor, wording)

`docs/ARCHITECTURE.md` §The downloader: the edit leaves "Arriving at that frame may" alone on a line before "already
have issued it"; the sentence reads, the wrap does not.
