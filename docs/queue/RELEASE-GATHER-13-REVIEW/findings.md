# RELEASE-GATHER-13-REVIEW: findings (2026-12-26)

Blind review of PR 999, `claude/release-gather-13` at `af62f4ee5`, draft into `claude/release-v0`, on PR 994's `e26bc7383`.
Fixture: one 4-core cloud container, Node and cargo; no browser, no WASM build, no phone, no lab host. No new run of any protocol.

## What was checked

* **History.** The first-parent chain from `e26bc7383`: the revert's revert `b432d74fc`, six `--no-ff` merges, the minors
  `38f7dee51`, the trims `af62f4ee5`. Each merge's second parent is the commit the brief names (979 `10d57a15f`, 992 `db9ba4fe2`,
  991 `89ff64769`, 986 `1a96ec486`, 987 `1e09c1d15`, 917 `dc9d70a05`), and each PR's head on GitHub is that commit.
* **The revert's revert.** `b432d74fc` touches the same 76 files as `9cd068210` with the same counts but one:
  `a-frame-lost-in-an-outage.md`, which `e26bc7383` had already put back to its 125-line state before 979; after `b432d74fc` it is
  979's 224 lines.
* **979 wholly back** (diff of the tip against `10d57a15f` on the 79 files 979 changes from its base `2c2fc1849`). Eight differ.
  Every line 979 adds is in the tip but these, each traced: `downloader.js`'s `resume` comment, shortened in `af62f4ee5` for the
  comment budget, same meaning; in `downloader.test.mjs` the `networkChange: "redial"` option, which #921 (`969e91bcf`) removed with
  the key, the test kept; the joined summary line; one dated line of `a-frame-lost-in-an-outage.md` and two of `docs/lines/client.md`,
  the minors and the line doc. `dispatch-rig.ts`'s test renamed by the minors (979 m1). The other differences come from #921 and #924
  (`recycledAt`, the recycle lines, `flip-glue-*.js`), and from the release's own `cert-compression` removal. Nothing of 979 is lost.
* **Conflicts.** `git merge-tree` of each merge's parents names the conflicting files; outside them every merge equals the automatic
  result. In `client/README.md`, `docs/client/design.md` and `client/native/src/transport.rs` the result holds every line either side
  added and no new line. In `downloader.test.mjs`, 992's G = 8 checks are kept whole and 994's `answerAll` follows them; the only new
  line is the summary joining both. The rest are dated lists in line docs. No default and no result changed.
* **Minors.** `38f7dee51` read whole. Its two number changes are SERVER-CPUS-BY-LOAD-REVIEW's m3 (1.06–1.14 → 1.06–1.13) and m5
  (0.06–1.5 s → 0.034–1.544 s), each as its findings give it. `network-change.md` §7's dated line is there.
* **Left out.** None of PR 959's 8 commits, none of `claude/clean-ups-of-three`'s 7.
* **Reruns (measured, this container).** `cargo test -p native-client`, `-p series-server` with and without `telemetry`: pass. The
  30 client `*.test.mjs`: pass, twice, run one at a time. Comment budget ok; every line doc under 12 288 bytes. Mutants redone: the
  `tries` bound put back on owed work fails 2 downloader checks ("every owed frame arrives once, after 7 dials", "the dials go on past
  the six tries"); `again()` not asking the bytes again fails 2 ("both frames it held are asked again", "the new decoder takes them").
  CI run 51972206087 on `af62f4ee5`: gate product, lab and native, deploy, parts, gate-passed all success.

## Blockers

* **B1. A downloader check fails at random since 979.** `downloader.test.mjs`'s "a refused re-dial reads once and dials the new
  pair" (`theTransportFileIsReadAfterAFailedDial`) fails with 1 read and three dials of the old pair `https://x.invalid/`.
  *Measured* (this container, whole suite, N copies at once):

  | tree | fails |
  |---|---|
  | `af62f4ee5` (the tip) | 14 of 124 under load (4/32, 2/20, 4/24, 4/48); 1 of the first 7 run one at a time |
  | `4b6117f10` (979 merged, nothing after) | 2 of 24 |
  | `10d57a15f` (979's own branch) | 1 of 24 |
  | `e26bc7383` (994) | 0 of 44 |
  | `claude/release-v0` | 0 of 20 |
  | the tip, the `if (wait > 0)` guard taken off `resume`'s sleep | 0 of 48, interleaved with the tip's 4 of 48 |

  *Cause (theory, fits the last row):* 979's `resume` skips the sleep when `redialMs` has already passed since the last dial
  (`if (wait > 0) await sleepUnlessNetwork(wait)`); 994's version always awaited it. The test sets `redialMs: 1`, so on a loaded
  machine the refused dial takes longer than that, the next dial starts in the same turn, and the transport file read that the
  refusal started (`void followTransportFile()`, not awaited by design) has not yet landed: the new pair is not in hand. The product's behaviour is not
  changed by it (*theory*): before 979 a dial slower than `redialMs` was followed after a 0 ms timer, in which no real network
  read lands either; only the test's mocked read lands inside that one turn. So the defect is the check's: it depends on the
  machine's speed. CI passed on `af62f4ee5`;
  the gate can turn red on this alone. Fix row RELEASE-GATHER-13-FIX.

## Minors (none moves the verdict)

* **m1.** `resume`'s comment lost "nothing that arrived is asked twice" when it was shortened for the budget (`af62f4ee5`); the
  property is still `reaskOwed`'s, so the line can go as it is.
* **m2.** No check here ran the TypeScript contract suites (`client/contract/*.ts`: no `npm install` in this container); CI's run
  covers them.

## Verdict

Not ready: B1. Everything else stands as the brief asks: six PRs at their reviewed commits, 979 wholly back, no default or result
changed in a conflict, nothing left out in the tree.
