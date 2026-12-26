state: done
started: 2026-12-26 10:08 UTC
heartbeat: 2026-12-26 10:15 UTC
by: gUJNkQtE
outputs: docs/queue/PAGE-DIALS-AT-CHANGE-REVIEW/findings.md at 6c9bd5c5f; reviewed claude/page-dials-at-change a115ef76b, PR 921; fix row appended

## Plan

Decides: whether `claude/page-dials-at-change` (PR 921) is ready to merge into `claude/release-v0`, or which fix rows it needs.
Checks, in order: (1) the removed `networkChange` option and the lab page's `change=` have no caller left on the branch or on
`claude/release-v0`'s tip (lab cells, workflows, scripts, docs); (2) the unit tests rerun and the three named mutants redone;
(3) §6 of `redial-after-a-drop.md` pushed before the counted run (commit times against run 51847474797's head and start);
(4) the rerun's waits and P1 recomputed from its committed rows with the pinned `native_gain.py read` and `on_dial.py`;
(5) nothing outside the brief (the lab page's new `jump=`), the simpler form looked for; (6) a scratch merge onto
`claude/release-v0`'s tip, the gate there (line-doc size included). Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 10:14 UTC: Findings pushed at 6c9bd5c5f (B1, B2, m1-m3), fix row and its review appended. Next: ledger done --state done with the result.
2026-12-26 10:12 UTC: Checks 1-5 done (callers left in switches_dry.sh/README; mutants fail; §6 pushed 20:52 before run 21:01; rows recompute exactly; jump= is native-gain-android's). Scratch merge onto release-v0 2c2fc1849: 4 conflicts; recycle()/startRecycle left with no caller. Next: gate on the merged tree, findings, done.
2026-12-26 10:10 UTC: Checks 1-2 done: switches_dry.sh default arms and session-survival/README.md still pass change=redial (now silently ignored); unit tests pass, mutants M1-M4 fail. Next: pre-registration times, recompute rows, scratch merge + gate.
2026-12-26 10:08 UTC: claimed. Next: the brief.

## Result

Reviewed blind: `claude/page-dials-at-change` `a115ef76b` (PR 921). Not ready to merge: two blockers, PAGE-DIALS-AT-CHANGE-FIX and its review appended. Findings: `docs/queue/PAGE-DIALS-AT-CHANGE-REVIEW/findings.md`.
Holds: the change is the brief's simplest option and removes a flag. The unit tests pass, and four mutants redone each fail them. §6 was committed at 20:52 UTC, before the counted run started at 21:01. Every number in §6 recomputes exactly from the committed rows with the pinned tools: 16 of 16 losses re-dialled at once, back 18–229 ms, over 100 ms in 5 of 8 reads (*measured*, emulator, behaviour only).
B1: `lab/session-survival/switches_dry.sh` still passes `change=redial`, and its README documents it. The page now ignores that key, so two of the dry run's arms would carry labels for a client that no longer exists.
B2: `claude/release-v0`'s tip has already retired `recycleAtBytes`. With this branch's `recycle` arm gone too, `recycle()`, `startRecycle()` and the `recycledAt` stamps have no caller on the merged tree. §6's "stays for recycleAtBytes" is false there, and the branch conflicts with the tip in 4 files.
Gate: on a scratch merge (conflicts resolved by hand) the unit tests, comment budget, settings owners and line-doc size pass. The link check has 3 unresolved, the same 3 as on the tip alone. The whole gate stops at its WASM prerequisite in this container. CI's gate on PR 921 was green on 12-25, before the tip moved.
Plain words: the fix does what it says, and the rerun's numbers are right, but the run never saw the case the fix is for. Two loose ends must go before it merges: a lab script that still asks for the removed switch, and the old swap code, which no longer has anything that triggers it.
Owner decision (carried, m3): keep dialling when Wi-Fi returns, or dial only at a loss. Only a phone run can decide it, and nothing in this queue runs on a phone.
