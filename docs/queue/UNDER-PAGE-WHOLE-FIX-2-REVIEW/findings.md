# UNDER-PAGE-WHOLE-FIX-2-REVIEW: findings (2026-12-26)

Blind (this session wrote none of the work). Reviewed: `claude/under-page-whole-fix-2` `e94159f0c` (draft PR 947) against
`claude/under-page-whole-fix` `ba2b8b87c`; the code measured, `88fe143dc`, is the same as the tip's in `lab/` and `.github/`.
Brief: as §Reviews; rerun both mutants; check UNDER-PAGE-WHOLE-FIX-REVIEW's B1 closed on every `ask` and `fill` of `serve`.

## What was checked

* **The protocol before the run.** `a9fccb026` (docs only, the protocol) is the parent of `88fe143dc`, both committed
  00:22:14 UTC and pushed together; CI 51870236459 was created 00:22:24 UTC. The protocol's text is unchanged at the tip. Met.
* **The numbers recomputed** (*measured*, from the committed `rows.jsonl`): `ended` server end at 2 009 / 2 107 / 2 088 ms,
  fill whole at 4 590 / 4 904 / 5 162 ms, nothing failed, the view kept, no `view ended: write FoD` note in any round;
  `dead-ask` end 1 296 ms, fill 5 239 ms, view kept (survived). As the page's table says.
* **The mutants rerun**: RERUN
* **Nothing outside the brief.** The diff is `whole.rs`'s `serve` and a helper `ask_all`, the Android visit script,
  `drive.js`, `verdict.py`, the mutant's patch, one new workflow and the docs. Option (1), the simplest, is the form built;
  no flag; the exact decoder moved from the session to the series, which removes `exact_decoder` and its three hand-backs.
* **B1 on every `ask` and `fill` of `serve`** (*theory*, from the code at `e94159f0c`, `whole.rs` 319–445): no `?` is left
  on any of the six. `Decoder::new` and `digests` keep theirs on a new exact series (not a write, out of B1's scope).
  Four sites are closed: the two asks in the `select!` (`Ask::View`, `Ask::Exact`) drop their session and return to the
  loop's head, which dials again. **Two are not**: see B1 below.

## Blocker

**B1. A session that fails its first asks right after its dial is dropped, but nothing dials again until the next ask
arrives** (*theory*, from the code; not run). At the loop's head, a dial that succeeds and whose `fill` or `ask_all` then
fails only notes `view ended: …` (`whole.rs` 330–333), and the exact series' the same (`exact ended: …`, 346–349). The loop
then goes on into `tokio::select!` with `vs` (or `es`) `None`, so that session's branch is off and the select waits on
`asks.recv()` and the other session alone. In a fill (not on demand) the page sends no ask of its own, so the view's
missing frames are owed and nothing is dialled: the fill stalls until the reader steps, a network change, or the exact
session's next event. A lossless press whose first ask fails waits for the next ask the same way. Before the fix both
sites ended the view; now they stall it, so B1's "instead of dialling again" holds at four of six sites. Reachable when
the connection is lost between the handshake and the first write (the `ended` visit's restarted server closing again,
or a path lost there): narrow, as narrow as the window the run could not reach.
*Simplest form* (for the fix row): treat a failed first ask as a failed dial: one function that dials and asks, so the
existing `Err` arm (note, 1 s pause, `continue`) covers both and the second `match` goes (for the exact series, its `Err`
arm then fails the frames asked, as a failed dial does today, or the loop pauses and retries: the fix row says which).
A bare `continue` without the pause would spin against a server that accepts and closes.

## Minors (for the gathering row; no fix row of their own)

* m1. `serve`'s doc comment ("fails an ask … is dialled again at once") and the evidence's *The way* ("a fresh session
  that fails its first asks is dropped the same way") overstate what the loop does at the dial sites until B1 is fixed.
* m2. UNDER-PAGE-WHOLE-FIX-REVIEW's m1 (the driver's start race) stays open, as the row's result says.

## Not a finding

The run could not tell the fix from `dead-ask` (no ask met the ended session); the row says so in its result and asks the
owner. A deterministic check of the `select!` sites needs a code-level test with a session whose connection is closed
before the write; that is the owner's decision the row already raised.
