# PAGE-WHOLE-PHONE-KIT-FIX-REVIEW: findings

Reviewed `claude/page-whole-phone-kit` `eebbe38fc` (PR 1000) against `35379e6c1`, the commit PAGE-WHOLE-PHONE-KIT-REVIEW read. Blind:
this session wrote none of the kit or its fix. By the brief and §Reviews.

## The five mutants redone (measured, this container, unit tests only)

`mutants.sh` (here) applies each of B1's five mutants as a one-line `sed` to a copy of `visits.py` and runs `visits_test.py`.

| mutant | at `35379e6c1` (10 tests) | at `eebbe38fc` (16 tests) |
| --- | --- | --- |
| control, unmutated | OK | OK |
| (i) line 1's `if WANTS[arm] not in kinds:` made `if False:` | survives | fails `test_a_relay_visit_with_no_native_session_fails_line_1` |
| (ii) `or carried != native` dropped | survives | fails `test_the_relay_carrying_more_than_the_server_saw_voids_the_visit` |
| (iii) `not relay_port or` dropped | survives | fails `test_a_relay_visit_with_no_relay_listener_voids_the_visit` |
| (iv) `+ ([] if exact else ["not exact"])` dropped | survives | fails `test_an_inexact_page_voids_a_proven_visit` |
| (v) `void = [] if killed else proof(` made `void = proof(` | survives | fails `test_a_killed_visit_is_never_void` |

Each mutant fails exactly its own new test and no other. `visits.py` is byte-identical at both commits.

## Nothing else changed

`git diff --stat 35379e6c1 eebbe38fc`: the workflow (+14, the mutants' assertion), the evidence page (one word: `proof.py` to
`visits.py`, m1), `docs/lines/app.md` (the line's state), `visits_test.py` (+51, −5). Nothing in the server, the shell or the kit's scripts.
m4's assertion checked here on faked `rows.jsonl`: exits 0 when both mutants are void, 1 when one row is counted or one file is missing.
CI: `page-whole-phone-cost` run 51980199866 at `eebbe38fc` is green, and its step "Every mutant's visit void" printed relay-on-host void
by lines 2, 3, 4 and other-network void by line 2 (the emulator; behaviour only).
Gate: `scripts/gate.sh --parts lab --no-browser` OK in 216 s (`gate.log`); two lab tests skipped for missing tools, as named there.
The product part was not run here.

## Minors (none blocks)

* m1. The fix's result says the workflow's assertion "has not run on CI"; run 51980199866 ran it green at 17:35 UTC, after that result was written.
* m2. `visits_test.py`: the first new `Proof` test sits right after `setUp` without a blank line; `class Rows` has one blank line
  above it where the file uses two. Style only.
* m3. The other-network mutant in the workflow still runs on (c) only (the earlier review's m5, redone there on (a) by hand). Not in this brief.

## Verdict

ready to merge: claude/page-whole-phone-kit, eebbe38fc. B1 closed; m1 and m4 closed; m2 and m3 of the earlier review answered. Not merged
(no row of this file merges, §Merges). The line doc on that branch still says "Owed: that fix's review": left for the merge, since a push
there would move the reviewed commit.
