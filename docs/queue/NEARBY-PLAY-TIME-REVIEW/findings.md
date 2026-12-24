# NEARBY-PLAY-TIME-REVIEW: findings on PR 809 (`claude/nearby-play-time` `9763f5f2f`)

Blind: this session wrote none of the row's work. Read against NEARBY-PLAY-TIME's brief and its plan, the page
`docs/client/evidence/play-outruns-decode.md`, its rows, `lab/viewer/play-lag/`, and the two docs lines it moves. Not merged.

## What holds (rechecked)

* The protocol section at `5de9c9e34` (04:45 UTC) is unchanged at the tip (`git diff 5de9c9e34 HEAD` on the page: 0 lines
  removed, only Results onward added); the first counted rows land at `a319aa9a8` (04:56). Pushed before the first counted run.
* *Derived, recomputed:* `summary.py` on `rows.jsonl` gives every cell of the page's table (late ticks, skipped, late
  steps in how many runs, slowest step, hand-over medians) exactly. 64 rows, none void.
* The tap (`tap.js`) wraps `MessagePort` `onmessage`/`postMessage` in the view worker and copies stamps; `run.mjs` swaps
  only the view worker's URL for the lab's two-line loader. Nothing of the product's path changed. Comment budget: ok.
* The release's G 8 hand-over wait (144–347 ms, 0 on the branch) matches the code: `wholeGroups` in
  `client/transport/downloader.js` runs each touched group to its end on the release and to its last asked index on the branch.
* On four cores, P1 holds as written: 32 runs, no late tick, skip or late step, either tree.

## Blockers

**B1. "P3 holds" is false against P3 as pre-registered.** P3: "no frame is decoded behind in any run"; outcome C: "In any
run a frame the reader had passed is handed to a decoder (*decoded behind*): a fix row, whatever else holds." Row 3 of
`rows.jsonl` (release, G 8, 100 ms, 1 core) has 2 such frames (`summary.py`'s `decoded_behind`). That run was among the
first 17 pushed at `a319aa9a8` (04:56); the exception (`group_behind`, the whole group passed) was added to `summary.py`
at `3af24714e` (05:06), after it was seen. The page discloses the exception in one clause but its verdict says "P3
holds", and the Result says "No frame was decoded behind the reader with its whole group behind". The reasoning (a later
frame of the group needs it) is plausible and may well be right; the fault is calling a prediction held after redefining
it on seen data. Fix: P3 refuted as written, the two frames named (run, indices, the group's frames still ahead), the
exception stated as a correction made after the data with its commit, and outcome C's fix row either appended or
declined with the check that the chain needed them.

**B2. The release's late play at G 1 on one core at 200 ms is attributed to the G 8 queue and to PR 799; nothing shows
either.** The cell `release g1 200 1` decodes at 9.3–10.2/s against a play of 5/s, so outcome B as written applies: 4
skipped ticks in 2 runs and one run with 4 late key steps (77, 116, 138, 162 ms; the 162 ms is the page's "up to 162
ms"). Its hand-over is 0 ms, and `wholeGroups` returns its input unchanged at `g === 1` on both trees: the downloader is
the same there. *Derived from the rows (this review):* in the skipping run the view worker's clock fired 241–276 ms
apart around each skip (`clock.js` logs the fired time as `tick`, so `late` cannot see it; the skip is the catch-up).
Yet the Result says "Its G 8 queue makes a frame wait…; The branch's fix under review (PR 799) already removes this, so
no new fix row", the verdict "The release's late steps where decode beats the play are gone on the branch, which
carries their fix already", the plain words "some steps waited up to a sixth of a second because the release queues
whole groups", and `docs/client/design.md`'s new line "where the decoders prepare more frames a second than the play
shows, no tick or step was late, release or fix", which the page's own table contradicts. Branch 0 of 4 runs against
release 2 of 4 is not a difference four runs can show. Fix: say the G 1 lateness is unexplained by the queue, correct the
four sentences, and give it its action: an interleaved rerun of the two G 1 one-core 200 ms cells (more runs, the
clock's due against fired time recorded, protocol addendum pushed first) that says whether the branch differs, or a
fix row for what it finds.

## Majors

**M1. The order owed groups are asked is not reported.** The brief's step (2) names it; `tap.js` logs every `want`, and
`summary.py` reads none. Nor does the page say whether any one-core run showed the owner's state (the shown frame not
held, most of the window owed, all in the cache), which is what ties this container to the owner's (b). Report both from
the rows already pushed, or say they are not read.

**M2. The plain words state the owner's cause as fact.** "which is what you saw. So the play that outran your decoded
frames was your machine decoding more slowly than the play" — the page and the Result both say the owner's decode rate
is not measured. It should read as the explanation consistent with these runs, and name the measurement that would
show it (the owner's own `refill_per_s`).

## Minors

* m1. Verdict: "3 of its 8 runs have a late key step (up to 162 ms) and 2 skipped ticks": the table and rows give 4
  skipped ticks in 2 runs.
* m2. *late* is defined against "its tick"; the tick is when the clock fired, not when it was due, so a starved timer
  shows only as skips. Say so in the protocol's terms used.
* m3. The gate stopped at its prerequisites (no wasm-pack); CI does not run on this branch. This review ran the comment
  budget only.
