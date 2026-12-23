# PHONE-ROWS-READER-FIX-2-REVIEW: findings (2026-12-23)

Blind review of PR 745's second fix. The PR is `claude/phone-rows-reader` 840c6951b..dbc208b45 (two commits), into
`claude/switch-wait-first-ask` `cfcae20f6`, which is an ancestor. The reviewer wrote none of it. It is read against
`docs/queue/PHONE-ROWS-READER-FIX-REVIEW/findings.md` (B1, m1 to m5), the fix's brief and `native-migration.md` §5.3, verbatim:
"A fill round counts only when its rows show at least one frame with its first byte before the switch and its last after;
one that does not is reported and run again once."

**Verdict: no blocker. Ready to merge: `claude/phone-rows-reader`, `dbc208b45`, into `claude/switch-wait-first-ask`.**
Not merged here (`queue-network-change-2026-12-20.md` §Merges).

## What was checked (measured, this container)

* **Nothing else changed.** Five files: `phone_rows.py`, `phone_rows_test.py`, `lab/switch-client/README.md`,
  `docs/lines/native.md`, and one character in `emulated_rows.py` (the fill's in-flight test `<=` → `<`). The brief says
  both "`emulated_rows.py` unchanged" and "m3 by making the reader's in-flight test and `phone.py`'s `straddled()` agree";
  the in-flight test lives in `emulated_rows.py`, so the second needs it. `emulated_rows_test.py` is unchanged and green.
* **B1 is closed.** `lines()` reads the cycle's `straddles` (logged by `phone.py` for fills only; `None` for pace, so pace
  is untouched); a fill whose cycle logged `false` gives the note `no frame in flight at the switch` and no wait. Table 1
  leaves it out of cycles, done, waits, medians and settings and counts it as `reported`; table 2 leaves its round out of
  D1 − E-os and counts it as `reported`, under `mixed` when the two arms' presence differs.
  Rerun on the previous review's `demo/`: the line carries the note and no wait, table 1 `reported 1` (`demo.txt` of the fix,
  reproduced byte for byte); on 840c6951b the same directory gives frame 8 a 500 ms wait, counted.
  A second demo (`demo/` here: D1 straddles, cellular 1; E-os attempt 2 does not, cellular 0) gives table 2's row
  `fill mixed lost … rounds 0 … reported 1` and D1's own wait of 200 ms counted (`demo.txt` here).
  Simplest form: the check sits where the line is built; no new file; nothing simpler found.
* **Tests.** On a scratch merge onto `claude/switch-wait-first-ask` (ef92b2e8d, clean): `phone_rows_test.py`,
  `emulated_rows_test.py` and `phone_test.py` exit 0; comment budget ok; line docs within 12 288 bytes.
  `scripts/gate.sh --quick --no-browser --brief` stops at its prerequisite (no built WASM client), as for every earlier row
  (`gate.log`). No CI runs on these branches.
* **320 emulated runs** (the four `lost-0` cells of `rows/2026-12-22-emulated/runner-cells`, unpacked, through the first
  fix's `to_phone.py` and `compare.py`): 320 of 320 equal on frame, a_ms, wait_ms and land_ms. `to_phone.py` writes no
  `straddles`, so that check does not touch B1; with `phone.py`'s own `straddled()` added to each fill (`add_straddles.py`),
  still 320 of 320 equal, 38 fills logged false (all C0), none of them `reported` (see m3) (`emulated-320.txt`).
* **Mutants** (`mutants-rerun.txt`, the scripts beside it). See m1 first: the scripts as committed cannot show a live mutant.
  Rerun with `lab/devices/phone_net.py` beside the copy, a clean baseline first (both tests exit 0): the fix's 11 killed;
  the first fix's 20 killed (its one NOMATCH carried adapted in the fix's script); the previous review's 6 that apply
  killed (its 4 NOMATCH carried adapted in the fix's script, m1 to m5 among them). Nine of my own on the new lines: five
  killed, two equivalent on `phone.py`'s output, **four live** (m2).

## Blocker

None.

## Minor

* **m1. The fix's mutation evidence could not fail.** The fix adds `import phone` to `phone_rows_test.py`; `phone.py` imports
  `phone_net` from `../devices`. Every mutation script here (the fix's `mutate.py`, the first fix's, the previous review's
  `mutate-mine.py`) copies `lab/switch-client` alone into a temporary directory, so in the copy `phone_rows_test.py` exits 1 on
  `ModuleNotFoundError: No module named 'phone_net'` whatever the mutant: "11, 20 and 10 all killed" in the fix's Result
  was not evidence. Rerun with `phone_net.py` beside the copy, every one of those mutants is still killed, so the claim stands.
  For later rows: a mutation runner runs its baseline first and stops unless both tests pass.
* **m2. Four live mutants, all test gaps; the code is right on `demo/` (here).** E-os's note ignored in pairing; the
  reported round keyed on D1's presence instead of `mixed`; a key with only reported rounds not printed in table 2; table 1's
  settings taken from reported lines too. The first three change only table 2's `reported` count; the fourth only a
  settings column. A fixture line each (the second demo holds the first three's case).
* **m3. A dying arm.** A C0 that dies mid-frame has no last byte, so `phone.py` logs `straddles` false and runs it again;
  the reader checks "no frame landed after the switch" first, so the line is a cycle that never landed, not `reported`.
  That keeps C0's death in its cycles (and the order is tested: my mutant swapping the two checks is killed), which reads
  as §5.3 intends, but §5.3's sentence does not say it. The writer disclosed it. For the protocol's owner: a clause in §5.3
  ("an arm that ends with no frame landed is a cycle, not a non-straddling round").
* Seen, as the fix says: `phone_test.py` is unchanged from the base; it passed here on the merge tree.

## Fixtures and limits

Hand-made rows (the test, the previous review's `demo/`, this review's `demo/`) and GitHub-runner emulated rows (2026-12-22,
`dbts_a1` frames, `lost-0` cells, Wi-Fi lost only, the switch row at the netlink time, the two fill cells' blocks sharing
numbers in `to_phone.py`'s layout). The emulated rows hold no `back` switch and no non-straddling fill of a landing arm.
Behaviour only: no time here is a phone's, and no phone's rows exist yet.

## For the owner

The reader of the phone's rows now does what the protocol asks: a fill round in which no frame was actually crossing the
moment Wi-Fi went off is shown with a note and kept out of every average and comparison, and each table says how many were
set aside. Nothing else changed. The branch is ready to merge into the switch-wait branch. One thing to know: the fixing
session's mutation tests could not have failed (a missing helper file made every test run crash); rerun properly they all
pass, so the code is sound, but the earlier numbers proved nothing on their own.
