# MAIN-BY-PR-CHECKS-FIX-REVIEW: findings (2026-12-24)

Blind review of PR 793, `claude/main-by-pr-checks` at `43ffb8118` into `claude/main-by-pr` (`42aa9472b`, an ancestor:
the merged tree is `43ffb8118`'s). Brief: `docs/queue-measure-2026-12-22.md` §MAIN-BY-PR-CHECKS-FIX and §Reviews.

## Claims rerun (read from `actions/runs/<id>` and `/jobs`, the job logs fetched)

| run | commit | legs made | `gate-passed` log line | `gate-passed` |
| --- | --- | --- | --- | --- |
| 51484885518 | `8b2e2e402` | product, lab, native: success | "parts: success, gate: success" | success |
| 51487864040 | `3c5473047` | native failure; product, lab success | "parts: success, gate: failure" | failure |
| 51488012578 | `2c51990a5` | all three success | (not needed) | success |

`3c5473047` differs from `8b2e2e402` by one step (`if: matrix.part == 'native'` / `run: exit 1`); the trees of
`2c51990a5` and `8b2e2e402` are equal (`312a05594`). The fix's claims hold as written.

## Mutants redone and the fix's named limit closed (measured, GitHub `ubuntu-24.04` runners)

Scratch branch `claude/release-main-by-pr-checks-review` from `2c51990a5`, never merged:

| push | run | commit | change | legs made | `gate-passed` log line | `gate-passed` | predicted |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 51496084265 | `bda765e12` | docs only, new branch | product, lab, native: success | "parts: success, gate: success" | success | success |
| B | 51496108113 | `f35efdad2` | docs only after A | **product only**: success | "parts: success, gate: success" | success | success |
| C | 51496124252 | `b1d647bfb` | `parts` first step `exit 1` | none (`gate` skipped) | "parts: failure, gate: skipped" | failure | failure |

B is the fewer-legs case §9 *Limits* names as unshown: with one leg made, `needs.gate.result` is `success` and
`gate-passed` passes, while `gate (lab)` and `gate (native)` are never made (a ruleset naming them would wait). C kills
the mutant "pass unless a leg failed": with every leg skipped, the matrix job is reported once as `gate`, `skipped`, and
`gate-passed` fails. Limit: one run each; the ruleset's own "Pending" stays the source's, untried (the owner's click).

## Nothing outside the brief

The diff to `claude/main-by-pr` is `gate.yml` (+14: the one job, nothing else in the workflow), evidence §4 and a new §9,
one line of `docs/lines/release.md`. PR 784's item 4 names `gate-passed` in place of the legs. Line docs on the merged
tree: `release.md` 12 286 bytes, none over 12 288. `check_links.py` in this container: 3 unresolved, the same 3 at the
parent `42aa9472b` (not this change; CI's product leg is green on it).

## Simpler form looked for

A job-level `if:` (for instance `if: contains(needs.*.result, 'failure')`) would be shorter, but **source** (*Control jobs
with conditions*, docs.github.com, fetched 2026-12-24): "A job that is skipped will report its status as "Success". It will
not prevent a pull request from merging, even if it is a required check."; `if: always()` with a failing step is the form that
cannot pass by not running. Nothing simpler found. External "all green" actions add a dependency for the same 2 lines.

## Findings

No blocker.

* **m1 (doc wording, minor, to the end-of-file gathering row).** `docs/deploy/evidence/main-by-pr.md` §4: after the
  inserted clause the sentence goes on "…unless each succeeded (§9), and, under (b), `image.yml`'s jobs (else …)", which
  now reads as if `gate-passed` needs `image.yml`'s jobs; and "needs every leg made" says more than the job checks
  (it needs `parts` and the matrix job, whose legs are the ones `parts` made). Suggested: end the `gate-passed` clause with
  a full stop and start "Under (b), also require `image.yml`'s jobs (else …)".
* **n1 (nit).** The new comment in `gate.yml` is rationale; CLAUDE.md §Comments prefers a pointer:
  `# The ruleset's one required check for the gate: docs/deploy/evidence/main-by-pr.md §9.`
* **n2 (nit).** §9 *Limits* and PR 793's body say a run with fewer legs was not shown; this review's run B shows it.
  The gathering row may cite it there.

## Verdict

ready to merge: `claude/main-by-pr-checks`, `43ffb8118` (PR 793, into `claude/main-by-pr`). m1, n1, n2 go to the
file's end-of-file gathering of minors; no fix row.

**In plain words.** The fix adds one small check at the end of the gate that passes only when every part of the gate
that ran passed. I re-read its two test runs and they say what the fix says. I then ran three more on a scratch branch:
all parts, only the main part (the case it had not shown), and the very first step broken on purpose. It passed, passed
and failed, as it should. It is ready to merge; the ruleset should require `gate-passed`.
