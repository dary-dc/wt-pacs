state: done
started: 2026-12-26 21:31 UTC
heartbeat: 2026-12-26 21:39 UTC
by: rBqdr4cC
outputs: docs/queue/DIAL-ONE-SESSION-REVIEW/findings.md (ledger d8c815506); reviewed claude/dial-one-session 48fbc4c1e, PR 1034

## Resume

2026-12-26 21:39 UTC: Findings and gate log pushed d8c815506 (ledger), fix rows appended; next: ledger.py done
2026-12-26 21:32 UTC: Read brief, F1, diff 48fbc4c1e; next: rerun suite, mutants in scratch, findings in docs/queue/DIAL-ONE-SESSION-REVIEW/
2026-12-26 21:31 UTC: claimed. Next: the brief.

## Result

Done: ready to merge: `claude/dial-one-session`, `48fbc4c1e` (draft PR 1034 into `claude/release-gather-13`; not merged). Findings: `docs/queue/DIAL-ONE-SESSION-REVIEW/findings.md`.
Rerun (Node suites, stand-in transport; behaviour only, no browser, network, phone or time): the T1, T2 and hanging-dial tests pass without `DEFECTS`; on `ec0c3786c`'s code 4 checks fail. Consumer and cache suites green; comment budget ok; merges clean onto `f85ee6319`, suite green there, line doc 12 286 B.
Mutants, 7, each fails a test: T2 guard, epoch check, close of the overtaken session, the waiters' join, `retire`'s epoch end, the overtaken waiter's re-join, (a) on (b).
(a) against (b) read against F1: (b) is right for a command's dial, the case the new test decides; no flag added, the existing `epoch` is the generation.
F1 (should, pre-existing, measured on the stand-in): a change while a resume's own dial hangs dials nothing new (2 dials after 300 ms, branch and base alike), up to `dialMs` of wait (derived). Not worse here, so no blocker. Appended CHANGE-DURING-RESUME-DIAL and its review (12-27 00:15), with a scratch form that fixes the probe but turns one test red. m1, m2 minor (an overtaken dial's `dialMs` doubling; one ARCHITECTURE sentence), folded into that row.
`scripts/gate.sh` stopped at prerequisites (no WASM `pkg/`); log beside the findings. CI did not run (not a PR into `claude/release-v0`).
For the owner, in plain words: the fix is right and its tests catch every break I tried. A related older case remains: if the page is already reconnecting after a silence when the network switches, it still waits up to about five seconds for the old attempt. A small fix is queued. Nothing is asked of you.
