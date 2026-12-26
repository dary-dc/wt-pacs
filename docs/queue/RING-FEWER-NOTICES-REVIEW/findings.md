# RING-FEWER-NOTICES-REVIEW: findings

Blind review, 2026-12-26, of `claude/ring-fewer-notices` at `ee48c6c97` (PR 940): the row's commits `ed95de972..ee48c6c97`
against its brief and the protocol page `docs/native/evidence/ring-fewer-notices.md`. Later commits on the branch
(CARRIER-ASK-WAIT's, from `c2ef7218a`) are not reviewed here.

## What holds

* **Pre-registered.** The page's protocol is commit `f3acf9fd5` (2026-12-25 22:10:28 UTC); the setup run 51855478130 started
  22:10:43 at `9d20306ad` (a child of it), the counted run 51858124745 at 22:33:45 at `93d36e816`. Between `f3acf9fd5` and
  `ee48c6c97` the page gained only §Setup run, §Results, §Verdict and §In plain words: decision, rule, arms and predictions
  unchanged.
* **The rows are what the page says.** 50 visits (5 arms × decode off/on × 5 rounds), no miss. Every figure of both
  §Results tables recomputed from `wakes.jsonl` (median over rounds; ratios round by round): processor a GiB and × `ws`
  with their ranges, the renderer main thread, texts a GiB, asked frame, peak PSS: all agree. `journal`/`shared` texts
  0.16–0.25 (off) and 0.23–0.31 (on), the UI thread 0.41–0.73 and 0.86–1.00: agree. Each visit's 20 asks and its posted
  texts in `visits.tar.gz` (`visit.json`) agree with `wakes.jsonl` (0 mismatches of 50).
* **The verdict follows the rule.** Processor 0.42 and 0.78 × `ws` (≤ 1.10); asked frame decode off 66.6 ms against the
  bound max(23.55 × 1.10, 23.55 + 1) = 25.9: later, so the second outcome. *Provisional* is the page's word for "until
  CARRIER-ASK-WAIT", stated.
* **Tests rerun here** (cloud container): contract `transport-app-journal` 74/74, `-shared` 72/72, `-port` 75/75 (with
  the same scratch bypass of the WASM check as the row used: no WASM client here); `viewer-shell-carrier` 14/14;
  `wakes_test.py`, `read_test.py` OK; type-check (product and contract) and comment budget green. CI's gate did not run
  (a PR not into the release).
* **Mutants redone:** the page's reader without its second look fails its clause as "hung"; Rust's `swap` made a `load`
  fails two journal tests. Both as the page says.
* Nothing outside the brief changed (the carrier, the shell's link, the client's reader, the fake, the cost harness, the
  workflow, the page, one design line, the line doc).

## B1 (blocker): a wake is lost when a reader is stopped between its swap and its post; the page then never reads again

`Journal::try_tell` swaps `asleep` to 0 and returns "wake"; `Ring::tell` then awaits `to_page.send(WAKE)`. A session's end
runs `readers.shutdown().await`, which aborts every reader at its next await, and the branch already treats a reader
stopped while its send waits as a real case (`a_reader_stopped_before_telling_the_envelope_whole_gives_its_place_back`,
the page's channel full). If that reader's pending send is the wake, `asleep` is 0 with no wake posted: the page
believes it is woken later, the app believes the page awake, so no later record of any dial on this gift posts a wake.
The journal fills (4095 records), every writer polls its 1 ms sleep for ever, the ring's places are never given back:
every later session of the page hangs. *Shown* (Rust, `lost-wake-probe.patch` here, passes on `ee48c6c97`): `asleep`
1, the channel full, the reader stopped after the head's record: no wake reaches the page, and the next record returns
"no wake". The page's §Why no wake is lost reasons about memory order only; cancellation is outside it.

Same root, *derived, not shown*: the wake rides the writing dial's port, so with two dials alive (a re-dial while the
old session's readers finish) a record of dial B may wait for a wake queued on dial A's port, posted by another
carrier thread; the page's claim "order with the port's other messages is kept" holds per dial only, and B's `close`
or FoD text can be handled before B's records are read (a whole frame then cut as truncated).

Simplest fix (*theory*, for the fix row): the page reads the journal (`journal.wake()`) when a dial's `open` and
`close` arrive, before acting on them. The app shuts its readers down before posting `close`, so every record of that
dial is read in order, and a lost wake is recovered at the next dial's boundary. Alternative, Rust: post the wake
inside the same non-cancellable step as the swap (e.g. reserve the channel's permit before `try_tell`). Either is
tested by the probe's scenario through the contract (a wake swallowed, then the next dial's fill completes) and mutated.

## Minors (none blocks; for the gathering row)

* m1: §Verdict's "the journal replaces [the per-write ring]" is a choice outside the pre-registered rule; say it is
  not pre-registered (its evidence: processor 0.57–1.00 of `shared`, a fifth of the texts, the asked frame not later).
* m2: P1's reason ("the reader keeps up with the network, so most records find it asleep") is *theory*, unlabelled.
* m3: P4's "`port` and `shared` are as late": `port` is 55 ms against `journal`'s 67; "also later than the socket".
* m4: decode-on UI thread a GiB for `journal`: 0.50 recomputed (median of the visits), 0.51 on the page.
* m5: §Where the host saturates counts 0.47–1.04 processors without the series server, which shares the emulator
  (6.3 s beside the counted 8.4 s in round 1's `journal` visit, decode off); say the emulator's total is not known either.
