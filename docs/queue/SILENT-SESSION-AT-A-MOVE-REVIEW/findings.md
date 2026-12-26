# SILENT-SESSION-AT-A-MOVE-REVIEW: findings (2026-12-26)

Blind: this session wrote none of SILENT-SESSION-AT-A-MOVE, PAGE-DIALS-AT-CHANGE or its fix. Reviewed: the row's Result
(`docs/queue/SILENT-SESSION-AT-A-MOVE.md`, done 12-26 13:20, no branch, no PR) against its brief and plan, and the fix it
names, PR 921 (`claude/page-dials-at-change` at `8698bdb58`, open draft into `claude/release-v0`, base `2c2fc1849`).

## What the row claimed, rechecked

| claim | rechecked how | holds |
| --- | --- | --- |
| PR 921's `networkChanged()` dials on every move to a new type that is not `none`: the plan's option (2), break before make | `git diff 2c2fc1849...8698bdb58 -- client/transport/downloader.js`: `moved = type !== linkType && type !== "none"`; `if (moved) lost(true, { idle: true })` | yes |
| PR 921 removes `cfg.networkChange`, `recycle()` and `startRecycle()` | same diff; `grep -rn "networkChange\|change=\|recycle"` over `client/transport/*.js` and `lab/session-survival/` at `8698bdb58`: nothing but the handler's name | yes; the lab page's `change=` is gone too, `follow=` stays |
| PAGE-DIALS-AT-CHANGE, its FIX and FIX-REVIEW done, "ready to merge" | their status files on the ledger | yes |
| `aChangeToANetworkDialsWhileTheSessionIsOpen` is the brief's check | read at `client/transport/downloader.test.mjs:2481–2493` on `8698bdb58`: first session neither closes nor delivers (`alive(n > 1)`), frame 0 owed, `change` to `cellular`, the dial within 50 ms, frame 0 on the new session, `stallMs` 60 000 | yes |
| it passes on the PR's tip | `node client/transport/downloader.test.mjs` and `consumer.test.mjs` at `8698bdb58`: both `ok` (the whole downloader suite, `redial-after-a-drop.md` §5's tests in it) | yes |
| it fails on `claude/release-v0` | release's `downloader.js` (`2c2fc1849`) put under the PR's tests: the test's two checks fail ("dials NaN ms … (1 dials)", "the owed ask lands on the new session … ([])"), and eight more of the change tests | yes |
| the brief's mutants fail it | redone here on `8698bdb58`, one at a time, file restored after each: (a) the move ignored (`if (moved) lost(…)` removed): 12 checks fail, the test's two among them; (b) `none` counted as a move (`moved = type !== linkType`): 4 fail ("a change to none … dial nothing", "dials once, its online nothing more", two "next dial follows the change"); (c) a dial only when nothing is owed (`moved && owedSince === 0`): 2 fail, exactly the test's; (d) a dial only when work is owed (`moved && owedSince !== 0`): 7 fail (the idle-change tests) | yes |
| the silent case is n = 1 of 24 opens, 1 of 28 losses | `docs/queue/SITTING-B1-READING/page.md` lines 32, 108, 111, 121: "`silent` at 2941 in 1", "1 of 28 losses"; the brief's 276 ms for that open's `type cellular` is not on the page (its line 34 gives 281 (204–331) for all) and was not read from the raw rows here | yes, but for the 276 ms |

*Measured* here: behaviour only, this container's Node and the fake transport; no time from it is a phone's. Nothing ran on
a phone, an emulator or the lab host. No code changed, so `scripts/gate.sh` was not run; CI did not run for this row.

## The brief's question: does option (1) change what the network-change protocol was to decide?

**Yes.** `docs/transport/evidence/network-change.md` §6 item 3 (at `8698bdb58`, unchanged by PR 921), quoted:
"**Mobile to Wi-Fi with a make-before-break dial on `change`** (the decision: build it)", and §7: "3 reads Wi-Fi back in `O`
against `C`", the arms "`O` off (no option); `R` `change=redial`; … `C` `change=recycle`". Option (1), `recycle()` on every
move, is arm `C` made the product's default: it would take measurement 3's decision ("build it") before its run, and, since it
also dials at Wi-Fi lost, measurement 1's ("whether a dial on `change` is worth building") as well. The row was right not to
build it (its brief: "if its pre-registered protocol has the arms decided by a run not yet made, end `done` saying so and name
the cell").

Option (2), as PR 921 builds it, also answers measurement 1's decision before the cell runs, but on evidence §6 names as its
refutation ("Refuted if `change` precedes `closed` by more than 0.3 s (then dialling at once pays)"): the phone's silent open
(n = 1) and the emulator's 3 of 16 kept losses (`redial-after-a-drop.md`, *measured*, behaviour). It leaves measurement 3's
question open but changes it (*derived*, from the code): after PR 921 the page dials at Wi-Fi's return too (that file's P3), so
the baseline at the return is no longer `O` (wait for the cellular session to die, 5.4–5.5 s after Wi-Fi back in §5's rows) but
`R` (break before make: the live cellular session closed at the `change`). Measurement 3 now asks `R` against `C`, a smaller
gap than §6 predicts against `O`.

## Findings

No blocker. The row's verdict, nothing to build because PR 921 is the fix, holds; nothing outside its brief changed (it changed
nothing); the simplest form, building nothing, was taken.

* **m1 (minor, a doc's truth; for the row that gathers minors).** `network-change.md` §7 names arms `O` and `C` whose code PR
  921 removes (the lab page's `change=` and the client's `cfg.networkChange`, `recycle()`), and the file does not say so: on any
  tree after PR 921 the reading cell cannot run as written (only `R`, `F`, `A` remain, and `R` is now the default, not a query),
  and measurement 3's contrast is `R` against `C`, not `O` against `C`. A dated line in §7 saying so, and that `C` needs the
  recycle back as a lab arm before the cell runs, is the action. §7 is pre-registered and is not rewritten here (§Rules of this
  file: "An existing protocol is run as written, not rewritten"); the next session to run it re-reads it.

ready to merge: nothing of this row (no branch); the fix it names is `claude/page-dials-at-change`, `8698bdb58` (PR 921), as
PAGE-DIALS-AT-CHANGE-FIX-REVIEW found, its check and mutants redone here.
