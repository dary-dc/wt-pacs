# LIST-BOUNDED-TRIAL-FIX-REVIEW, 2026-12-26: findings

Blind (the fix's status file names `by: 9R7UZUMT`, the trial's `pvQt9vJx`; this review is neither). Read: `claude/list-bounded`
`359e7e706..c140423ad` (7 commits, 8 files; PR 891, draft into `claude/messages-by-metrics`), against
`docs/queue/LIST-BOUNDED-TRIAL-REVIEW/findings.md` and the fix's brief. Not merged (the row's table: not merged).
Fixtures as the fix's: one 4-core cloud container, headless Chromium, one userspace relay at 20 Mbit/s each way (r40, r150),
no loss, `dbts_b1` padded; no time here is a phone's.

## B1 · closed

* **Code.** `run.mjs` now gives `&opts=` to every arm (`{}` for B); `client/viewer/head.js` imports
  `/lab/viewer/levers.js` whenever `opts` is in the query, so every arm pays the same load. Read, held.
* **The check rerun from its rows** (`lab/want-message/rows/bounded-opts-check.jsonl`, 16 visits, all kept as an uncounted
  check, 9 VOID by the relay's rule, as the fix says), twice: by a script of my own and by `bounded.py --all`.
  *Measured*, first picture medians: r40 B 2 012.5 / A4 2 025.5 ms; r150 B 5 280 / A4 5 448 ms (168 ms; one RTT is 150 ms).
  Non-VOID only: r40 2 023 / 2 062, r150 5 177.5 / 5 311. The order is interleaved, the arm first in each pair alternating
  by round. The docs' figures match to the half millisecond. *Derived:* the key's load is the 200–270 ms at r40 and
  about 730 of the 900 ms at r150, as §9 now says; the rest is labelled not explained, which the four visits allow.
* **Docs.** §8's A839 split, §9's B split, the verdict's "what it shows" and the owner's paragraph are corrected in place,
  dated, with the old claim named: as the brief asks. The verdict is unchanged.

## M1 · closed

§9 names B as A4 + the bound and says "B ≈ A + 839" was not tested as written. *Recomputed* from
`rows/bounded-second.jsonl` by `bounded.py`: BURST slowest B ÷ A*-bound r40 4 312 / 5 224 = 0.825, r150 4 236 / 2 668 =
1.588; B ÷ A4 1.004 and 1.000. Matches §9 and the trial review's 1.545–1.689.

## M2 · closed

`frame-session.ts`: `notLanded` is optional; the catch's rescue (removing the frame from `arriving` and from the fill's
`pending`) runs only when it is set. It is set only by `downloader.js` `sendWant` (lab key `wantOnWire`), so today's asks
keep the earlier behaviour. `dist/session.js` rebuilt here to its pin (`manifest.sha256` checks).
* **Red without the fix.** With `359e7e706`'s `frame-session.ts` the new test
  `aFillFrameCutAfterItsHeadIsFailedAtCloseWithNoHandler` fails (`frame 5 failed at close with 6 (6)`); at `c140423ad`, all pass.
* **Mutants.** The handler check dropped (rescue with `?.`): the new test fails. `pending.delete` dropped: the earlier
  lab test (`…ResetAfterItsHeadIsNotLanded`) fails, the new one passes, as it should. Restored: all pass.

## Nothing else changed

The 8 files are the brief's: the rig (B1, and m1's labels, read from `LEVERS`: equal to the old labels for every key but
`rank` and the `…-cwnd-rank` key, the two m1 named), the TS client, its bundle, pin and test (M2), §§8, 9, the transport
line doc (trimmed, within 12 288 bytes on `claude/messages-by-metrics` merged with this branch, no conflict), the check's
rows. Nothing under `server/`, `common/` or `deploy/`. The simpler form: none simpler for either; M2's removes the default
no-op rather than adding a flag.

## Checks run here

TS client tests (all pass), `tsc -p tsconfig.check.json`, the bundle's pin, `comment_budget.sh`, `downloader.test.mjs`
(green here, where the fix's container saw 3 fail on both commits: not this change). `scripts/gate.sh --quick` stops at the
prerequisites (no transport WASM; wasm-pack absent, nothing installed): `gate-product.log`; `--parts lab` stops at the
disk-access arms' patch check (`server/Cargo.toml:18`), and `server/` and those arms are byte-identical between `359e7e706`
and `c140423ad`, so it predates this fix: `gate.log`. CI did not run.

## Minors (none blocks)

* **n1.** The row's line doc was not updated by this review: it is on `claude/list-bounded`, not this review's branch, and
  already reads "B's head start the rig's" (#891).

No blocker. Ready to merge: `claude/list-bounded`, `c140423ad` (not merged here, as the row says).
