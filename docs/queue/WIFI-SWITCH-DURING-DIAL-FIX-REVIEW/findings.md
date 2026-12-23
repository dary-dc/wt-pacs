# WIFI-SWITCH-DURING-DIAL-FIX-REVIEW: findings (2026-12-23)

Blind review of PR 766, `claude/wifi-switch-during-dial-fix` at `40a9057be` (parent `claude/wifi-loss-websocket-fix`),
against its brief in `docs/queue-measure-2026-12-22.md` and §Reviews.

**Verdict: ready to merge: `claude/wifi-switch-during-dial-fix`, `40a9057be`.** No blocker. One minor test gap (M1) with
its fix row appended (WIFI-SWITCH-DURING-DIAL-FIX-2, a test case and a doc clause; it does not hold the merge); one doc
minor (m1) folded into it.

## Fixtures and their limits

This container, node 22.24.0, `client/transport/downloader.test.mjs`'s fakes only (`carriersWorld`: fake carriers, a fake
`navigator.connection`, events dispatched by the test). Behaviour and order of dials only: no time, no browser, no phone,
no emulator, no Safari. CI's `wifi-loss-fallback-check` read, not rerun.

## Claims rerun (*measured*, these fakes)

| check | result |
| --- | --- |
| `downloader`, `consumer`, `cache` tests at `40a9057be` | all green |
| the new test on the parent's `downloader.js` | 2 failed: `change` and `offline` during the dial give `quic,tcp` |
| mutant: the line back in `adopt` (the brief's), and the line in both `resume` and `adopt` | 2 failed each (the during-dial cases) |
| mutant: the line removed from `resume` (never cleared) | 4 failed (`quic,quic,quic,quic`) |
| mutant: cleared at each attempt of `resume`'s loop, before `connect` | survives (see M1's note) |
| mutant: cleared after `resume`'s `connect` returns (the re-dial's half reverted) | **survives** (M1) |
| the probe `redial-probe.mjs` (a switch during the session, then a second during the re-dial; both silent; `tries: 4`) | fix `quic,quic,quic,tcp`; parent and the mutant above `quic,quic,tcp`, for `change` and `offline` |
| `scripts/comment_budget.sh` at the tip | ok |
| scratch merge onto `claude/release-v0` (`625b2a596`, no conflict): line docs ≤ 12 288 bytes; `check_links.py` | within; 3 unresolved, the same 3 as `claude/release-v0` alone |
| CI run 51385834037 (`wifi-loss-fallback-check`) at `dcf45e0b4` | `check (release)` and `check (fix)` success; `40a9057be` changes only `docs/lines/release.md` (paths-ignored) |

`gate.sh` not run here (the fix row's log shows it stops at prerequisites in a cloud container: no WASM package).

## Read against every path into a session (*derived*, from the code)

* First dial (`firstDial` → `connect` → `adopt`): the record is no longer cleared; a switch before or during it counts. Right.
* Re-dial (`lost` → `resume`): cleared at `resume`'s start, synchronously, before any dial; a switch during the loop's
  dials counts. Right; *measured* by the probe, not by the suite (M1).
* Recycle (`recycle` → `adopt`, off by default): a switch seen before it is carried into the session it swaps in. The
  fix names this: at most one extra stall wait before a move.
* A command after a closure (`live` → `connect` → `adopt`, survival on, no resume running): the record is carried too.
  Same bound, one extra stall wait; not named in the docs (m1).
* `networkChange: "redial"` (lab, off by default): `networkChanged` sets the record and `lost(…, { idle: true })` runs
  `resume`, which clears it in the same turn: as before the fix (then `adopt` cleared it). No change.

Simpler form: none found. The line moved is the brief's option (a); clearing in `retire()` would erase a switch during a
recycle's dial, the case the brief's (a) leaves out. Nothing outside the brief changed: the workflow's trigger gains this
branch (the workflow is the parent branch's own, not in `claude/release-v0`), which the brief's CI check needs.

## M1 (minor): the re-dial half is untested

The brief and `websocket-fallback.md` §Built's correction name "the page's first dial, a re-dial"; the test's "dial"
cases are the first dial only. A mutant that clears the record after `resume`'s `connect` returns, which puts back the
old behaviour for every re-dial, passes the whole suite. The code is right (the probe above, *measured*), so no blocker.
Action: WIFI-SWITCH-DURING-DIAL-FIX-2 adds the re-dial case to `aSwitchsSilenceKeepsWebTransport` (the probe's shape),
killing that mutant. The per-attempt mutant (cleared before each `connect`) differs only for a switch during a *failed*
dial followed by a working one, dialled on the new network: whether that session's silence is the switch's is a design
call (*theory*, either is defensible), not a defect; the fix row states which the code does, in the test's doc comment.

## m1 (minor, doc): the carried record has a second path

`websocket-fallback.md`'s correction names the recycle as the one path that carries a switch from before into a new
session; a dial after a closure (`live`) does too, with the same bound. One clause, in the fix row above.

## In plain words

The fix does what it says: if Wi-Fi changes while the viewer is connecting, the viewer now treats a silent connection
as the switch's fault and reconnects the fast way, instead of dropping to the slower fallback for the rest of the page.
It is ready to merge. The test proves this for the first connection only; the reconnect case works (checked here by
hand) but nothing would catch it breaking, so one small follow-up adds that test.
