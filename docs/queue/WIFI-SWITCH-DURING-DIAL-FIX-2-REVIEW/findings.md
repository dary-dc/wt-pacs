# WIFI-SWITCH-DURING-DIAL-FIX-2-REVIEW: findings (2026-12-23)

Blind review of `claude/wifi-switch-during-dial-fix` at `0ce7d16f4` (PR 766, draft into `claude/release-v0`) against
WIFI-SWITCH-DURING-DIAL-FIX-2's brief in `docs/queue-measure-2026-12-22.md` and §Reviews, from `40a9057be` (the commit
WIFI-SWITCH-DURING-DIAL-FIX-REVIEW passed).

**Verdict: ready to merge: `claude/wifi-switch-during-dial-fix`, `0ce7d16f4`.** No blocker, no minor, no fix row.

## Fixtures and their limits

This container, node 22.24.0, `client/transport/downloader.test.mjs`'s fakes (`carriersWorld`: fake carriers, a fake
`navigator.connection`, events dispatched by the test). Behaviour and order of dials only: no time, no browser, no phone,
no emulator, no Safari. CI read, not rerun. `gate.sh` not run (it stops at prerequisites here: no WASM package, as the
fix row's log shows).

## Nothing else changed (read)

`40a9057be..0ce7d16f4` is two commits, three files: the test (one case pair, its doc comment, the summary line),
`websocket-fallback.md` §Built's 2026-12-23 correction (one clause), `docs/lines/release.md` (one line).
`client/transport/downloader.js` is byte-identical to `40a9057be`'s, as the brief rules.

## Claims rerun (*measured*, these fakes; the mutants by `mutants.py` here, each on the tip's test)

| check | result |
| --- | --- |
| `downloader`, `consumer`, `cache`, `screen` tests at `0ce7d16f4` | exit 0 each |
| mutant: cleared after `resume`'s `connect` returns (the brief's) | 2 failed: `change` and `offline` during the re-dial give `quic,quic,tcp` |
| the same mutant on `40a9057be`'s test file | passes (exit 0): the new cases are what kills it |
| mutant: the line back in `adopt` | 4 failed (dial and re-dial cases) |
| mutant: never cleared | 6 failed (`quic,quic,quic,quic`) |
| mutant: cleared at each attempt of `resume`'s loop | survives, as the doc comment states |
| the parent's `downloader.js` (`claude/wifi-loss-websocket-fix`, `69ebb10fe`) under the tip's test | 4 failed (dial and re-dial) |
| probe `failed-redial-probe.py`: a switch in session 1, a second during a re-dial attempt that fails, the next attempt opens silent (`tries: 4`) | tip `quic,quic,quic,quic,tcp`; per-attempt mutant `quic,quic,quic,tcp`, for `change` and `offline` |
| `scripts/comment_budget.sh` | ok |
| scratch merge onto `claude/release-v0` (`f893d7743`) | no conflict; line docs within 12 288 bytes; merged `downloader` test exit 0 |
| CI run 51395570548 (`wifi-loss-fallback-check`) at `dcc5b0fb2` | `check (fix)` and `check (release)` success; `0ce7d16f4` changes only `docs/lines/release.md` |

## Read against the code (*derived*)

* The doc comment's sentence "a switch during a re-dial's failed attempt counts for the session a later attempt opens"
  is what the code does: `networkMoved` is cleared once, at `resume`'s start, not per attempt; the probe above measures
  it. The suite does not pin it (the per-attempt mutant survives), which the brief accepts: a design call, not a defect.
* §Built's clause "a dial after a closure" (`live` → `connect` → `adopt`) carrying the record, one extra stall wait at
  most: true of the code; m1 closed.

Simpler form: none; the case reuses the test's loop and fakes, two branches in `switched`.

In plain words: the second fix added a test that proves the page stays on the fast connection when the network changes
again while it reconnects, and it fails if that half of the fix is undone; nothing else moved. Nothing for the owner to
decide.
