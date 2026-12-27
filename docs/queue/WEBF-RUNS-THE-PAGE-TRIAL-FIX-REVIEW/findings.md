# WEBF-RUNS-THE-PAGE-TRIAL-FIX-REVIEW: findings

Blind review (session CggU9cYU, wrote none of the page, the trial, its review or its fix) of `claude/webf-runs-the-page`
`2a74475502..242a520a72` (PR 1013), against `docs/queue/WEBF-RUNS-THE-PAGE-TRIAL-REVIEW/findings.md` B1, B2, m1, m2 and the fix's plan.

## Nothing else changed

`git diff 2a74475502 242a520a72` touches `docs/app/evidence/webf-runs-the-page.md` (§6 only), `docs/lines/app.md` (one clause) and
adds `lab/shells/webf-page/runs/52051755533/`. No app, probe, workflow or other page changed; no verdict or rank changed; the
verdict's scope now says four runs, the fourth a repeat of the third's code.

## B1 closed

*Measured*, recomputed from the committed `log.jsonl`, Android, `probe-http`, ms from its `open` (console lines logged twice, the
level-1 copy dropped):

| run | `CASE location` | `CASE 2d` (last line before the listeners) | drags | `onLoad` | `CASE pad events` |
| --- | --- | --- | --- | --- | --- |
| 2 (52049234462) | 1417 | 1463 | 4022, 5287 | 12848 | `{}` |
| 3 (52050445792) | 1185 | 1223 | 4025, 5509, 6916 | 10328 | `{}` |
| 4 (52051755533) | 1689 | 1697 | 4001, 5331, 6574 | 12349 | `{}` |

`probe/probe.js` attaches every listener synchronously at module top level (lines 40-44, no `await` before line 63). §6 *Misses* now
says exactly this, names "no touch before `onLoad`" as untested, and narrows "agree in every case" and the touch-area row and
finding to the page-runs where the drag followed `onLoad` (iPhone: every drag after `onLoad`, runs 2-4; Android from files likewise).

## B2 closed

Run 52051755533: `webf-page.yml`, success, head `fa549bc6c47408f40d69a0e13106e6a47cb5dd58`. Both artifacts (17952644518 android,
17952533761 ios) downloaded by `gh api`: every committed file equals its artifact byte for byte (`cmp`); left out `done`,
`emulator.log`, `flutter-build.log`, `logcat.txt`, `console.txt`, as for run 3. Every non-time line diffed against run 3: iOS
identical; Android differs only in the counts from files (2 / 47 / 2 against 2 / 48 / 2) and, over HTTP, all rects 0 with the
layout line at 12295 ms, 54 ms before `onLoad` (run 1's layout lines also came before `onLoad`). The page's run-4 row says this.

## m1, m2 closed

§6 cites `7efcfd091b` (02:21) before `6d153b71d8` (02:57); slider and inset cells say "form missed, not reversed".

## Checks

`scripts/check_links.py`: 4 unresolved before and after, none new. Merged `--no-ff` onto `claude/app-docs-gather` in a scratch tree:
no conflict, every line doc within 12 288 bytes (`docs/lines/app.md` 12 283 after this review's one-clause update, `1c078cfa3f`).
Gate not run: text and rows only; CI did not run on these commits.

## Minor (wording, gathered)

* m1. The plain-element row's scope still reads "runs 2 and 3"; run 4 agrees, so it could say 2 to 4. Not a blocker.

## Verdict

No blocker. Ready to merge: claude/webf-runs-the-page, 1c078cfa3f (into `claude/app-docs-gather`; not merged by this row).
