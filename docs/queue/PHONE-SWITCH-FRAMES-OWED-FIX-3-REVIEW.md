state: done
started: 2026-12-25 01:18 UTC
heartbeat: 2026-12-25 01:29 UTC
by: hac7peQe
outputs: docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW/findings.md on claude/work-ledger; reviewed claude/phone-switch-frames-owed 670823ab1, PR 827, not merged

## Resume

2026-12-25 01:24 UTC: 01:50 UTC: 22 mutants redone (21 killed; the end-of-open failedMs stamp survives), runs 4/5 reads reproduced, rule 5 margin >=20 ms; finding: the 4-in-a-row stop + 'fewer than 10 counted: no verdict' leaves the worst outcome out (B1). Next: gate --parts lab, findings file, fix rows appended to the queue file.
2026-12-25 01:21 UTC: 01:35 UTC: claimed; read brief, FIX-2-REVIEW findings, the diff 0f89aa534..670823ab1; tests 73 pass. Next: mutants, run 4/5 rows margin of rule 5, findings in docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW/findings.md.
2026-12-25 01:18 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/phone-switch-frames-owed` `670823ab1` (PR 827): one blocker, not merged; findings in `docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW/findings.md`.
* Attack 1: every open whose failure is seen after the disable now counts (*derived*, same clock both sides), but B1: the run stops after 4 failed opens in a row across both arms and `owed_rule` gives no verdict under 10 counted, so a loss that breaks both arms reads "no verdict" though 2 counted opens not riding out already decide *pays* (*measured* on hand-made rows: "3 of 5: fewer than 10 counted: no verdict"); the rule also reads `9n/10` over up to 14 counted where the page says 9 of 10.
* Attack 2: the freshness check cannot void a fresh read (*derived*: `view.at` and `openMs` both fall inside the poll on one epoch clock); a stale view needs `view.telemetry()` to reject, which happens only on a dead view, whose open fails and is counted. Runs 4 and 5: `openMs − view.at` ≤ 8 ms, ≥ 20.3 ms inside every one of 1 556 polls' spans (*measured* from the rows).
* m1: the end-of-open `failedMs` stamp has no test (deleting it survives; in a run it raises `KeyError`). m2: driver failures after the disable count as the loss's outcome; the page should say so.
* Rerun: 73 tests pass; 22 mutants, 21 killed (m1 survives); runs 4 and 5 re-reads reproduce byte for byte; nothing outside the brief changed; gate `--quick --no-browser --parts lab` green (two lab tests skipped, log beside the findings), CI did not run here. Fixtures: the emulator's runs 4 and 5 rows and hand-made rows; nothing run on a phone or emulator; no time quoted as a phone's.
* Appended: PHONE-SWITCH-FRAMES-OWED-FIX-4 (verdict on the first 10 counted, *pays* early at 2 not riding out; m1, m2) and its review. Line doc not touched (the branch is the fix row's; it already says "rule in review").
For the owner: the fix counts a viewer that broke after Wi-Fi went, and its check on stale counts is sound. But if the loss breaks the viewer every time, the run's safety stop ends it after four failures and the read says "no verdict" instead of "pays the loss", the answer the failures already gave. One more small fix closes that before the phone's sitting.
