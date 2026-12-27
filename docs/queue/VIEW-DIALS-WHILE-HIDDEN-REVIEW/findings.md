# VIEW-DIALS-WHILE-HIDDEN-REVIEW: findings (2026-12-27)

Reviewed: `claude/view-dials-while-hidden` 21e1e2193 (draft PR 1004 into `claude/under-page-whole-together`), CI 51980770255 at 481ca70c8.
Blind: this session wrote none of the work.

## Checked

* **Page before the run.** e420424a9 (the question, the reading, the prediction) committed 17:12:12 UTC and an ancestor of 481ca70c8; CI 51980770255,
  the workflow's only run, started 17:12:54 on the push of 481ca70c8. Since e420424a9 the page changed only by its Results replacing "None yet."
* **The rows are what the page says.** 12 rows, 3 rounds x {home, home-owed, screen-off, screen-off-owed}, a different order each round; away 181.5-182.0 s
  each; one `.proc` poll file a visit (36 polls); the host's capture covers every visit.
* **Recomputed** with a script of this review's own (not `hidden.py`) from `rows.jsonl`, `host/udp.txt` and `logs/*.proc` (*derived* from the rows):
  datagrams to the server's port after 8 s 0 in 12 of 12 (the last before it at 4.9-6.4 s); session ends; datagrams built while hidden; adj steps
  (701 from 5.1-5.5 s, 910 from 60.8-65.9 s); freezes 70.9-76.0 s; the return's fill 2.6-3.0 s (home-owed) and 1.7-1.8 s (screen-off-owed) after
  `resume`; round 1 screen-off-owed whole at 2.7 s, before leaving. All match the page but m1. `hidden.py` rerun on a copy gives `hidden.json`
  byte-identical.
* **A dial while hidden told apart from the one at the return.** The app notes a dial when it ends (`whole.rs` `serve`), so each dial's start was
  taken as the previous failure + 1 s (`REDIAL_WAIT`). screen-off-owed: 5 dials begun and failed hidden, 31.0 s apart; the next began 0.25 s (round 2)
  and 0.86 s (round 3) after `resume` and landed 24-54 ms later: the return's dial. home-owed: 1 dial failed hidden at 57.3 s; a second begun at
  58.3 s, hidden, was in flight at the freeze and failed 17-49 ms before `resume` was noted (at the thaw); the return's dial began 1 s later and
  landed at 1.0 s. The page's prose says exactly this.
* **Mutants of `hidden.py`.** The hidden window stretched 30 s past `resume`: dialsHidden 3/6 instead of 2/5. Failed dials not counted: 0 everywhere.
  Both move the counts the verdict rests on.
* **Code.** `transport.rs` `datagrams()`, `whole.rs` `Ask::Shown` and the two notes are counting only; the dial condition is unchanged. The workflow
  follows §Rules *CI machines* (push to its own branch, `contents: read`, actions pinned by commit, no secret).
* **On the merge onto `claude/under-page-whole-together`** (scratch, e6b2b56c1): comment budget ok; `docs/lines/native.md` within 12 288 bytes;
  `docs/lines/release.md` (12 676) over and 6 unresolved links in `check_links.py`, both on the base before this change. The full gate did not run
  here (no WASM client in this container); CI's gate did not run (the PR is not into `claude/release-v0`).

## Minors (none blocks; for the row that gathers minors)

* **m1.** Results table, home's "the view session's end 35.9-36.3 s": the view sessions ended 36.9, 36.2, 36.3 s after `pause` (35.9 is round 3's
  exact session). Should read 36.2-36.9 s. Also home-owed's "27-28" datagrams built while hidden were 27 in 3 of 3.
* **m2.** `hidden.py` counts a dial by its end note, so `dialsHidden` is 2 for home-owed, the thaw's failure included; the page's prose is right,
  the tool is not. For VIEW-NO-DIAL-HIDDEN's check ("0 dials while hidden, a dial within 1 s of the return"): count dial *starts* (a note at the
  dial's start, or end minus its wait), or a dial begun hidden and ending at the return is read as the return's.
* **m3.** In screen-off-owed the "dial at 0.3 and 0.9 s" is the hidden loop's next 1 s redial falling after the return by its phase, not a dial
  the return started; a return during a hidden handshake would wait on that handshake (up to 30 s, the prediction's "within 30 s"). The page
  does not claim otherwise; it supports the fix's plan (abort the dial in flight, dial at once on the return).

Line doc: not changed; the output branch is not this row's (CLAUDE.md §Agents: push only your own branch), and the review merges nothing.

ready to merge: claude/view-dials-while-hidden, 21e1e2193
