state: done
started: 2026-12-26 10:17 UTC
heartbeat: 2026-12-26 10:43 UTC
by: RcBWsGSB
outputs: claude/page-dials-at-change 8698bdb58, PR 921

## Resume

2026-12-26 10:33 UTC: 11:22 waiting on CI's gate for PR 921 at 8698bdb58 (background poll); then ledger.py done.
2026-12-26 10:23 UTC: 11:10 steps 1-4 pushed, tip 8698bdb58 (merge 31351e5ff, recycle removed a15fcee0a, dry arms 7cfb5bf2f, docs 2243d647a, line doc). Container gate stops at WASM prerequisite; comment budget, settings, links (same 3 as tip), unit tests pass. Next: read CI gate on PR 921 at 8698bdb58, then ledger.py done.
2026-12-26 10:20 UTC: 10:55 step 3 done at 7cfb5bf2f (dry arms built=, failure=follow=failure; README). Next: step 4 docs in place (redial-after-a-drop §6 sentence, ARCHITECTURE §Recycling + telemetry table + l.728, decision.md rows 82/361/367/377-383, lab-only row 69, glossary resume/recycle, transport design T9), then gate, line doc, done.
2026-12-26 10:20 UTC: 10:45 step 2 code done at a15fcee0a (recycle path and recycledAt removed, tests pass, 3 mutants killed). Next: step 3 switches_dry.sh arms + README; step 4 docs (redial-after-a-drop §6, ARCHITECTURE §Recycling, decision.md m1, lab-only, glossary).
2026-12-26 10:18 UTC: 10:30 step 1 done: release-v0 merged into claude/page-dials-at-change at 31351e5ff (4 conflicts, both sides' removals). Next: step 2, remove recycle()/startRecycle()/recycling/recycledAt and readers (downloader.js, consumer.js, client/contract/ask-during-fill.html, dispatch-rig.ts, lab/session-survival/page.js, fetch.js, client/README.md).
2026-12-26 10:17 UTC: claimed. Next: the brief.

## Result

Done: `claude/page-dials-at-change` at `8698bdb58` (PR 921, draft into `claude/release-v0`); B1 and B2 closed, m1 corrected.
(1) `claude/release-v0` merged in at `31351e5ff` (`--no-ff`, no rebase). The 4 conflicts, in consumer.js, downloader.test.mjs, page.js and settings-owners.txt, each resolved to both sides' removals.
(2) `a15fcee0a`: `recycle()`, `startRecycle()`, `recycling` and `recycledAt` removed, with every reader of `recycledAt` (telemetry reply, consumer's ended answer, dispatch-rig type, ask-during-fill.html, lab page.js, fetch.js, run.mjs). `reaskOwed` kept. client/README.md corrected in place.
(3) `7cfb5bf2f`: switches_dry.sh's arms are now `built=` and `failure=follow=failure`. The README drops `change=` and says the page ignores the key.
(4) `2243d647a`: corrected in place: redial-after-a-drop §6's "stays for `recycleAtBytes`", ARCHITECTURE §Recycling before the stall and its telemetry row, decision.md's rows (m1), lab-only's line range (m1), glossary, transport design T9.
Checked (*measured*, unit tests only, fake transport): the 3 client unit tests pass. 3 mutants on the telemetry readers that remain each fail a test (`docs/queue/PAGE-DIALS-AT-CHANGE-FIX/mutants-2026-12-26.txt`). The removed recycle readers had their tests removed with them. Session-survival's 55 Python tests pass.
Gate: in this container the gate stops at its WASM prerequisite (`gate.log`). Comment budget, settings owners and unit tests pass, and the link check shows the same 3 unresolved as the tip alone (`steps.log`). CI's gate on PR 921 at `8698bdb58` passed in full: product, native, lab, deploy.
Not run: switches_dry.sh itself (needs release builds and Chromium). The client's type-check (no node_modules here; CI's gate ran it).
Limits: nothing at a network change moved, so no rerun. The fix's own path, a session kept open at a change, rests on the unit test (review m2).
Plain words: the branch now sits on top of the release, and the old swap code is gone. Nothing could call that code any more. The lab script no longer asks for a switch that was removed.
Owner decision (carried, review m3): keep dialling when Wi-Fi returns, or dial only at a loss. Only a phone run can decide it.
