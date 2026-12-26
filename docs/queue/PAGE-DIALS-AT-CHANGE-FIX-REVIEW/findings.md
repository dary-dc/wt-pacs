# PAGE-DIALS-AT-CHANGE-FIX-REVIEW: findings (2026-12-26)

Reviewed blind: `claude/page-dials-at-change` at `8698bdb58` (PR 921, draft into `claude/release-v0`), the fix written by
session `RcBWsGSB`; this review wrote none of it. Against the brief, the fix row's plan, the findings of
PAGE-DIALS-AT-CHANGE-REVIEW and §Reviews of `docs/queue-measure-2026-12-22.md`.

## What holds

* **B1 closed.** No lab cell, script, workflow or page passes `change=` to the page: `git grep` over `lab/`, `client/`,
  `server/`, `scripts/`, `.github/` finds it only in committed rows (data) and in two Python tests' fixture strings (m1).
  `switches_dry.sh`'s arms are `built=` and `failure=follow=failure`; `handover.py`'s help names `built&follow=failure`;
  the README says the key is gone, in place, with the 12-21 rows marked "with the options as they were then".
* **B2 closed.** No `recycle(`, `startRecycle`, `recycling`, `recycledAt`, `recycleAtBytes`, `networkChange` or
  `aRecycleAsksOnlyWhatIsOwed` in any code file. `reaskOwed` kept, called by the resume. `consumer.js` refuses an
  unknown key by name (line 240), so a caller still passing `networkChange` fails loudly, not silently.
* **The merge `31351e5ff`** (`git show --remerge-diff`): four conflicts, consumer.js `PRODUCT_KEYS`/`LAB_KEYS`,
  downloader.test.mjs (the recycle tests and the summary line), page.js (`RECYCLE`/`CHANGE`), settings-owners.txt; each
  resolved to both sides' removals. The downloader's diff against the tip `2c2fc1849` is the change and the recycle path
  only (read whole); the test summary line drops "recycled" and "asking only what is owed", nothing else.
* **The tip is an ancestor of the branch**, so the scratch merge is the branch itself; PR 921 `mergeable_state: clean`.
* **Tests rerun** on `8698bdb58`, node 22.24.0 (*measured*, unit tests, fake transport): cache, consumer, downloader and
  viewer telemetry tests exit 0; `lab/session-survival` 104 Python tests pass.
* **Mutants** (`mutants-2026-12-26.txt`): the fix's three redone, killed; three of this review's, killed: the dial at a
  change dropped, `reaskOwed()` dropped from the resume, the unknown-key refusal disabled.
* **Nothing else changed.** The fix's four commits touch only the brief's files; author and committer as CLAUDE.md
  names; no trailer.
* **Gate.** In this container the gate stops at its WASM prerequisite (`gate.log`); comment budget, unset settings,
  personal paths and line-doc size pass, the link check's 3 unresolved are the tip's same 3 (`steps.log`). CI on
  `8698bdb58`, run 51934069107: gate product, native, lab, deploy, parts, gate-passed all success.

## Minors (none blocks; for the gathering row)

* m1. `lab/session-survival/switches_test.py` 23-24, 53-54, 333 and `emulator_networks_test.py` 119, 187 use
  `change=redial` / `built&change=recycle` as arm strings. They test the arm parser and URL builder, not the page, but a
  reader may take them for live options; `follow=failure` would read true.
* m2. Present-tense lines left: `docs/client/evidence/native-client-parity.md` 69 ("The browser's recycle is the lab's
  network-change arm there"); `docs/client/evidence/fill-stops-after-ask.md` 18 and 86 (`recycledAt`, "or recycle"),
  the check now reading `resumedAt` alone.
* m3. `retire()` now has one caller (`resume`); inlining it is the simpler form, optional.

Ready to merge: claude/page-dials-at-change, 8698bdb58.
