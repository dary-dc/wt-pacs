# EXACT-DECODER-HANG-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/exact-decoder-hang` `cd98efd2e` (PR 1037, draft into `claude/release-gather-13`), against its base
`claude/exact-decoder-kept` `3b1d81a37` and the brief EXACT-DECODER-HANG in `docs/queue-measure-2026-12-22.md`.

Fixtures (all results): Node 22.24.0 in a cloud container, the suite's stand-in transport and stand-in decoders. No browser, no real
decoder, no network, no phone. No time is quoted.

## Rerun (measured)
* `node client/transport/downloader.test.mjs` at `cd98efd2e`: exit 0, the three new tests included.
* The branch merged `--no-ff` onto `claude/release-gather-13` (`a scratch merge, not pushed`): all 30 tracked client Node suites exit 0;
  `scripts/comment_budget.sh` ok. The merge also brings in `claude/exact-decoder-kept`, which is not yet on `claude/release-gather-13`.

## Mutants (measured), each applied alone to `downloader.js` at `cd98efd2e`
| mutant | the test that fails | others |
|---|---|---|
| `askExact` does not arm (`d.outstanding += 1;`) | a hung exact decoder is answered | none |
| no `if (d.lost) …` line after `await d.up` | an exact decoder that never came up: frame 10 answered | none |
| `const d = exact.decoder` read before the wire wait | the frame reaches a live decoder (`dead:10,live:`) | none |

## Scope
Code: only `askExact` changed (two lines). Tests: three new; two older exact tests now answer the frame they left owed, after their
checks (the armed deadline reports an owed frame; the checks themselves are unchanged). `docs/lines/client.md`: one line.
Simpler form: none found; both fixes are the brief's one-line forms, the arm the view dispatch's own (`downloader.js:208-209`).

## Read, no action
* An exact decoder that crashes before it is up goes to `lose` (`replace` with `!d.live`) and is not respawned, so each later exact
  frame is failed by name. This is the view pool's policy for a decoder that never came up (`lose`), and respawning one that cannot
  start would loop; the reader sees a named failure, not a wait. Nothing to do.

## Minor (gathered at the end, no fix row: §Rules of this file)
* m1: `docs/lines/client.md` is 12 400 bytes on the branch and on the merged tree, over the gate's 12 288 (it was 12 259 at the base,
  12 153 on `claude/release-gather-13`). The gate's line-doc step would fail; a trim of about 120 bytes is owed.

## Gate and CI
`scripts/gate.sh --quick --brief` on the merged tree stops at its prerequisites (`transport_wasm_bg.wasm` missing, no `wasm-pack`
here; nothing installed): `gate.log`. No check-run or workflow run exists on `cd98efd2e`: CI did not run.

ready to merge: claude/exact-decoder-hang, cd98efd2e
