# Coordination

Last verified 2026-11-11 23:10 UTC (branches and PRs read from `origin`); Open 8 added 2026-11-15, its reviews and PR triage 2026-11-16, AUDIT-MECHANICAL and its review 2026-11-17. Decision pages opened 2026-11-19; `lab/`'s list 2026-11-20; the final state's name 2026-11-22, its review, fix and re-review 2026-11-23; the repository page 2026-11-22; the `unified-to-main` page 2026-11-23; the pages' review, its fix and re-review 2026-11-23 (the pass's fix 2026-11-25); the order to decide in 2026-11-23; phase 2's queue (`claude/work-ledger:docs/queue-2026-11-24.md`, PHASE2-PLAN) 2026-11-24, its review (three blockers, the fix loop opened) 2026-11-24. The carry to ultrasound and DBT (`docs/decisions/us-dbt-carry.md`, US-DBT-CARRY) 2026-11-24. The one PCS note (`docs/decisions/pcs-note.md`, PCS-NOTE) 2026-11-24. The phone's reading carried (PHONE-CARRY) 2026-11-24, its review (one blocker, the fix loop opened) 2026-11-24, its fix 2026-11-24, its re-review (no blocker open) 2026-11-24. Every page passed (PAGES-PASS) 2026-11-25, its review (four blockers, the fix loop opened), its fix and re-review (no blocker open) 2026-11-25. The carry's review, fix and re-review (US-DBT-CARRY-REVIEW, -FIX, -FIX-REVIEW) 2026-11-25. The pages read against the runs (PAGES-AFTER-RUNS) 2026-11-26, `reports` (PAGES-AFTER-RUNS-REPORTS) 2026-11-26.

## Goal

Get finished, reviewed work from the lines into `main`, keep `main` deployment-ready, and keep the branch and PR set
small enough that every open item has an owner and a next step.

## State now (2026-11-10)

* `main` is at #319 (`patch_crate.sh` with `git apply`); before it, #184 (rustls 0.23.46, rustls-webpki 0.103.16,
  tokio 1.53.3 for RustSec advisories, 2026-10-26).
* About 230 remote branches and about 190 open PRs, nearly all drafts. The full table, with a proposed action per
  branch, is `docs/inventory-2026-11-09.md` on `claude/repo-inventory` (temporary, no PR; it is removed once the
  owner has decided).
* `claude/av1-unified-mainbase` is the de-facto integration branch: 62 commits ahead of `main`, 3 behind; 65 open PRs
  target it. Its product change is small (`client/decode/av1*.js`: one-pass merge on by default, a signed 8-bit range
  fix; two `ingest/` fixes); the rest is `lab/av1` and `docs/`.
* On 2026-10-30 the drafts were folded into one branch per line: `claude/core` (#250, client and native),
  `claude/line-server` (#254), `claude/line-hygiene` (#256), `claude/line-pacs` (#258, not for merge yet),
  `claude/line-viewer` (#255, parked). Most older drafts are carried by one of these and need closing, not review.
* **The path into `main` is one branch**, `claude/core-next` (draft PR into `claude/core`), each step its own `--no-ff`
  merge with its conflicts recorded in the PR body: `gate.yml` gives PRs into `claude/core` CI (the plan's O1); then
  `core-ci-deploy` (the image copies `client/native`), `core-int8` and its fixes, the demo branches (`oq-ingest`,
  `oq-client-fixes`, `oq-depth-cut`, `demo-e2e`, `phone-setup`, `phone-pair`, with their fixes), #289, #299, #302,
  `claude/av1-unified-mainbase` (in place of #303) and `main`. The order is `claude/plan:docs/lines/plan.md`'s (the
  demo first, the fold's merges after it), which differs from §Open 2's.
* The glossary has one row each for *optimal quality*, *exact series*, *depth cut* and *pairing*; *lossy series* is
  gone as a second name, in code comments and docs too.
* **CI `deploy` fails on `claude/core`**: the root `Cargo.toml` lists `claude/core:client/native`, which
  `deploy/Containerfile` does not copy. `main` would stop being deployment-ready if `core` merged as it is. *Fixed on `claude/core-next`* by
  `core-ci-deploy` (the image copies `client/native`).
* **The gate in a fresh cloud session** (2026-11-10, `claude/gate-cloud`): the "exact … undefined" failures were the
  HTJ2K frame check run without `client/decode/wasm/built/xxh3`, which needs `build.sh`'s Docker, and the daemon is
  not started there. That check now skips by name like the AV1 one; with the README's cloud lines the full gate is
  OK on `main` and on `claude/oq-depth-cut`, skipping only nginx and the GL-display arms. `ingest/.build` is not
  checked for staleness: one built from another branch fails `lossy_test.py`.
* 89 open PR bodies carry a "Generated with/by" line and a session link, and many commits a Co-Authored-By trailer
  (listed in the inventory). New work must not add either (`CLAUDE.md` §Agents).

* **CLEAN-PRODUCT (2026-11-11)**, `claude/clean-product` into `claude/demo-fixes-2`: the gate's absence check
  `scripts/check_lab_absent.sh` (the deploy images' stages copy nothing from `lab/`, the default build compiles no
  lab source, the web image ships no check or lab module, only `head.js` names a `lab/` module), and items 11–15 of
  `docs/reviews/experiments-off.md` (on `claude/demo-clean`): the page hooks in `lab/viewer/hooks.js`, the check's
  modules out of the web image, the server's three lab flags behind `lab-levers`, `onePass` and `reuseCopyBuffer`
  retired. Not done: item 16 (below); item 11's removal waits for the owner.
  CLEAN-REVIEW (2026-11-11, after FREEZE-E2E's merge `157b7109`): no blocker; each change reverted is caught, the
  absence check fails on the old tree; F1–F5 for the owner in [`docs/reviews/clean-product.md`](../reviews/clean-product.md)
  (F1: the device kit's `asksfirst` arm needs a `lab-levers` image).

* **The two merge words** (2026-11-11): #367 (`claude/demo-fixes-2` into `claude/core`), then #250 (`claude/core`
  into `main`), merge commits, after FREEZE-E2E. `main` is an ancestor of the tip and `claude/core` is too, so neither
  word resolves anything and `main` ends with the demo commit's tree. The order, the checks before each word, what
  the two carry in full (76 branches, 63 open PRs) and what not (221, 176) with why: [`../reviews/merge-plan.md`](../reviews/merge-plan.md).
* **Decision pages** (2026-11-19): every open question of the two weeks' program ends in a page the owner answers yes or
  no, `docs/decisions/` on `claude/reviews-2026-11-28` (draft PR into `claude/unified`, "do not merge: decision
  pages"); its [`README.md`](../decisions/README.md) holds the form and each page's state. Reviewed 2026-11-23
  (DECISION-PAGES-REVIEW, its §Review): three blockers, two pages stale against the owner's 02:00 word on the
  unchecked view, PR 417 offered as reviewed, the final state's condition 2 met by a status line. Fixed 2026-11-23
  (DECISION-PAGES-FIX, the README's §Fix): B1–B3 and m1–m12 in place, m13 left as the review said. Re-reviewed
  2026-11-23 (DECISION-PAGES-FIX-REVIEW, §Re-review): no blocker open; r-m1 (`repository.md`'s US fixture) and two nits. Closed
  2026-11-23 (PROGRAM-CLOSE, the README's first six sections): the order to decide in, six contradictions between
  pages, nine premises no page tested, what each open answer needs, the held and late rows, phase 2's first rows.
  Carried to ultrasound clips and DBT stacks 2026-11-24 (US-DBT-CARRY, [`us-dbt-carry.md`](../decisions/us-dbt-carry.md)):
  premise 2 retired for ultrasound, eight yes or no lines. Reviewed 2026-11-25 (US-DBT-CARRY-REVIEW, its §Review):
  sources and arithmetic hold; one blocker (the fine band's property misread from `preview-noise.md`), m1–m4; the fix loop opened.
  Fixed 2026-11-25 (US-DBT-CARRY-FIX, its §Fix): the property restated as the source gives it, B–G not shown to hold;
  m1–m4 and the nits in place. Re-reviewed 2026-11-25 (US-DBT-CARRY-FIX-REVIEW, its §Re-review): no blocker
  open; r-m1 (corrections marked in §Fix only) and three nits; the yes is the owner's.
  One note to the PCS team 2026-11-24 (PCS-NOTE, [`pcs-note.md`](../decisions/pcs-note.md)): five drafts folded, one
  yes ("send it"); reviewed 2026-11-24 (PCS-NOTE-REVIEW): every question traced, one blocker (part B says the PCS
  delivers HTJ2K; its code writes raw frames), PCS-NOTE-FIX queued; fixed 2026-11-24 (PCS-NOTE-FIX): B1 and m1–m6
  in place, `exact-frame-layout` §9's lead corrected; re-reviewed 2026-11-24 (PCS-NOTE-FIX-REVIEW): no blocker open, r-m1 and
  r-n1; the yes waits on US-DBT-CARRY-REVIEW.
  The phone's reading carried 2026-11-24 (PHONE-CARRY): `phone-decode-route` §8.1 and `view-target` §6 name each
  open item's PHONE-ROUND-2 cell; the round's memory bound breaks the 11-22 fill (theory). Reviewed 2026-11-24
  (PHONE-CARRY-REVIEW): B1, M17 and M5 are not in PHONE-ROUND-2 (`round-2.md` §5); fixed 2026-11-24
  (PHONE-CARRY-FIX): both pages say what the round carries and lifts; the two builds and the exact frame's cell go to
  BRIEF-WEEKEND's list. Re-reviewed 2026-11-24 (PHONE-CARRY-FIX-REVIEW): no blocker open; r-m1, item 7's yes asked as the two builds in the next queue.
  `lab/`'s list re-read 2026-11-24 (LAB-REMOVAL-LIST, [`lab-list.md`](../decisions/lab-list.md) §Re-read): against
  every owed run, 11 of the 47 kept (six an owed run names, five read by kept code), 36 for LAB-REMOVAL.
  Every page passed 2026-11-25 (PAGES-PASS): each §4 lists each limitation with what found it and says where the
  link, not the decode, binds; `ingest-optimal-quality` gives the quality check's pass at 10/25/50/75 % budgets; six
  pages' §1–§3 detail moved to appendices (m13); r-m1, r-n1, r-n2 and the nits closed; no recommendation changed.
  The engines verdict (ENGINE-CELLS, unverdicted) named for the owner in `engines` §6. Reviewed 2026-11-25 (PAGES-PASS-REVIEW, [README](../decisions/README.md) §Pass
  review): four limitations or link lines contradicted by their own sources (B1–B4), m1–m8; fixed 2026-11-25 (PAGES-PASS-FIX, README §Pass fix): B1–B4, m1–m8
  and the nits fixed in place or argued, no yes or no changed; re-reviewed 2026-11-25 (PAGES-PASS-FIX-REVIEW, README
  §Pass re-review): no blocker open; r-m1 (transport-stack's WT-AF clause), r-n1, r-n2 left to PAGES-AFTER-RUNS.
  Five pages read against the runs' verdicts 2026-11-26 (PAGES-AFTER-RUNS), in place, dated: `delivery-per-link`
  (a view needed on every lossy and long link and below *G*★, FIT first where frames exceed the viewport, C1's excess
  after the last byte, the session's lowest arm; the recommendation stands), `transport-stack` (item 2 done, item 1
  kept with both of §1's rules, #39 yes as a build row, #96 held, CR not the credit's cap), `engines` (item 2 replaced
  by the client's layout fix, items 3 and 4 done, contradiction 6 closed), `asking` (P1 holds, behind first a build
  row, provisional; the controls refute the model's mechanism), `cache` (Chromium only, provisional; the cache off);
  r-m1, r-n1, r-n2 closed. `reports` waits on PAGE-RUNS-VERDICT-FIX-REVIEW. *Done 2026-11-26*
  (PAGES-AFTER-RUNS-REPORTS): `reports` read against `page-runs.md` §2 Results and its verdict, in place, dated: both
  reruns `VOID` by their A/A, so BEACON-Y by §6's rule, provisional; item 3 asks a D5a busy rerun with a race A/A
  (yes, recommended), C not rerun; §6's rule names no carrier if only (b) holds (the page's reading).
  The weekend brief 2026-11-27 (BRIEF-WEEKEND): [`reviews-2026-11-27.md`](../reviews-2026-11-27.md), every page's yes or
  no in one table with its edge of the order, the rows since BRIEF-MON, what did not fit; CACHE-DESIGN-1124 never ran.
  The release audited 2026-12-01 (SIMPLIFY-AUDIT): [`simplify-fable.md`](../proposals/simplify-fable.md) §6, at
  `claude/eval-release` `1fdb51eb`: P1–P11 on the tip, 20 items, six PRs by gain over risk, twelve yes-or-no lines.

## Open (ordered)

1. The owner decides the inventory's proposed actions (merge, keep, archive, delete, close).
2. The demo path into `main` by 2026-11-13: the demo tip is `claude/demo-fixes-2` (PR 367 into `claude/core`), built
   on `claude/core-next` (PR 351), `claude/demo-fixes-0` (PR 355) and `claude/demo-fixes-1` (PR 363), each carried by
   the next. After FREEZE-E2E the owner gives two merge words, PR 367 then PR 250, as merge commits; the PRs and
   branches they carry in full are listed by MERGE-PLAN (`claude/merge-plan:docs/reviews/merge-plan.md`) and closed
   or deleted after. Nothing reaches `main` uncleaned ([`optimal-quality.md`](optimal-quality.md) §Open 2).
   Pre-main review of `main...claude/demo-fixes-0` (2026-11-11, for MAIN-REVIEW): no blocker, 11 should-fix, the
   gate green; [`../reviews/pre-main.md`](../reviews/pre-main.md).
3. The proposed order into `main` after that: `av1-unified-mainbase` ← `line-hygiene` ← `line-server` ← `core` ←
   `line-pacs`; `line-viewer` stays parked. LINES-READY (2026-11-12, `claude/lines-ready:docs/reviews/lines-ready.md`):
   none of the four line branches merges onto the demo tip without conflicts (hygiene 29 files, server 3, pacs 6,
   viewer 6), and none is carried by it, by patch; its §7 maps each line doc to its `claude/unified-<line>` branch.
4. Where the archive index lives (33 `archive/*` tags exist, no index file on `main`; `docs/archive.md` is a candidate).
   2026-11-22: 34 tags, 29 annotated; [`../decisions/repository.md`](../decisions/repository.md) recommends the tags as
   the index, one `README.md` line naming the five unannotated ones (the owner's yes or no, with the page's other five calls).
5. After word 2, re-run the merge plan's §5 ancestry against `main`, then close and delete what it shows carried,
   keeping every branch that is still the base of an open PR (the plan's §4.1).
6. Strip "Generated by" lines from the PR bodies listed in the inventory; trailers stay in history unless the owner
   approves a rewrite.
6. **The lab crates out of the root workspace** (experiments-off item 16), a structural proposal for the owner: the
   image's build stage copies the six `lab/` crates because they are workspace members, and cargo must load
   `lab/cc-classify` and `lab/server-telemetry`, sources included, to resolve `series-server` even with their features
   off (tried 2026-11-11: without them `cargo build --locked -p series-server` fails to read their manifests). The
   change: a workspace manifest of its own under `lab/` (proposed, not written) for the four crates no product feature names, its own lock file,
   the gate's `cargo test` steps for them run there; the two crates `series-server`'s lab features name stay
   members, or those features move behind a path the image does not copy. Decides: whether one lock file across
   product and lab is worth the copy. No deploy image carries a lab crate today (the absence check).
7. **Item 11, the frame clock** (the owner's yes): `dd2c3902` on `claude/clean-product` removes its arms, page and
   driver (a protocol built and smoke-run on 2026-10-30, never run, run by no line); `24b80bcd` restores them.
   On a yes, `git revert 24b80bcd`. `dd2c3902`'s message reads as a revert by mistake; it is the removal.

8. **Stage B of the unification** (row MERGE-B, 2026-11-15): `claude/unified` holds `claude/merge-a-client` with
   `merge-a-codecs`, `merge-a-server`, `unified-pacs` and `line-hygiene` merged `--no-ff`, each message naming every
   conflicted file and its reason; `server.rs`'s written resolution is B3's message. The gate passes, `demo-check.mjs`
   passes in both views on `dbts_a1`, the web image builds. Draft PR into `main`, "do not merge: review"; owed
   MERGE-B-REVIEW by a session that merged nothing in it, then COMPLEXITY-AUDIT. Reviewed 2026-11-16 (PR 402
   §Review): one blocker, B2's `scripts/gate.sh` dropped two of `merge-a-server`'s gate checks (row 258's verdict
   rule; the lab levers' `with_fill_resumes with_an_ask_stream` tests). MERGE-B-FIX (2026-11-16, `acea7a10`)
   restored both; each fails with its code broken; the gate passes, 58 steps. Reviewed (MERGE-B-FIX-REVIEW,
   2026-11-16, PR 402 §Fix review): the blocker closed, no blocker left; owed PR-TRIAGE. The audit
   (`claude/work-ledger:docs/queue/COMPLEXITY-AUDIT-report.md`, 2026-11-16) ranked nine items; UNIFIED-CLEAN
   (2026-11-16) did its mechanical ones, each one commit: the empty gate step, the owner's name in two docs, one name
   for optimal quality in the glossary, the line index. Waiting: the two study-DB schemas (a fix, the PACS line's
   schema choice), the two group-file readers and the lab-lever field pairs (proposals), `handoff/` and `lab/`'s
   growth (the owner's yes), and turning `codecs.md`, `metadata.md` and `viewer.md` into work state as PR 384 did
   for the client's three. UNIFIED-CLEAN also found two more of line-hygiene's gate checks that B4 dropped, and put
   both back (the notices check; every `series-server` test under `lab-levers`, unfiltered). Gate OK, 58 steps.
   Reviewed (UNIFIED-CLEAN-REVIEW, 2026-11-16, PR 402 §Clean review): no blocker; one docs line to correct in
   `README.md` (§Simplify and R1). PR-TRIAGE (2026-11-16, `claude/work-ledger:docs/queue/PR-TRIAGE-report.md`): of
   269 open PRs, 241 carried (237 to close, the 4 staging PRs with M8's swap), 5 owed a later pass (docs), 4 needing
   a fix first, 12 proposals waiting on M3, M5 or M6, 7 superseded; closing is the owner's.
   AUDIT-MECHANICAL (2026-11-17, `2b0064cb`): the owner's name out of `handoff/` as well (the owner's yes), the last
   of audit item 2's three files; items 3 and 4 found done by UNIFIED-CLEAN. `handoff/`'s removal still waits.
   AUDIT-MECHANICAL-REVIEW (2026-11-17, PR 402's body): no blocker; one minor, a product use of *lossy stream*.
   UNIFIED-LAB-LIST (2026-11-20, [`../decisions/lab-list.md`](../decisions/lab-list.md)): audit item 7's list, read
   not run, at `4a2b4277f`: 19 `lab/` directories read by a gate step, 47 (26 391 code lines) by none; the removal
   is the owner's yes, on the `unified-to-main` page.
   FINAL-STATE (2026-11-22, [`../decisions/final-state.md`](../decisions/final-state.md)): sources and reasoning,
   nothing run. The state `claude/unified` reaches before `main` is proposed as *bench-verified*, with its scope and
   a line saying what it is not; seven conditions, each with its check, are UNIFIED-PAGE's checklist. A yes replaces
   §Goal's "deployment-ready"; the owner's, after FINAL-STATE-REVIEW.
   FINAL-STATE-REVIEW (2026-11-23, the page's §Review): sources re-fetched, quotations verbatim; two blockers, the
   owner's provisional *evaluation release* not tested and the README status line printed before §5 holds; FINAL-STATE-FIX next.
   FINAL-STATE-FIX (2026-11-23, the page's §Fix): both blockers and m1–m6 in place. *Evaluation release* has no
   official definition; it is kept as the release's name, *bench-verified* as its state, "for technical evaluation"
   in the status line, which README prints only once UNIFIED-PAGE finds §5's seven conditions met; FINAL-STATE-FIX-REVIEW next.
   FINAL-STATE-FIX-REVIEW (2026-11-23, the page's §Re-review): B1, B2 and m1–m6 closed, S15's PS3.8, S17 and S18
   re-fetched and verbatim; no blocker open, three nits (n1–n3); UNIFIED-PAGE's need met; the owner's yes or no on both names due.
   UNIFIED-PAGE (2026-11-23, [`../decisions/unified-to-main.md`](../decisions/unified-to-main.md)): read, plus one test
   merge of 20 branches onto `4a2b4277f` (conflicts only in line docs, and 419 against 418 in `demo-check.mjs`); the
   seven conditions checked at the tip: 1, 2, 3 and 5 not met, 4 partly, 6 met for the track, 7 not checked; six
   yes-or-no calls for the owner, four phase-2 rows before the evaluation release's PR into `main`.

## Unification (the owner, 2026-11-09)

Every build adds code paths, tests and terms; before the owner steps back from steering, the repository is unified so
that unsupervised work starts from one clear state. For the sessions that take it on, in order:

1. Decide the inventory line by line (§Open 1), then archive or delete what it settles (`archive/<name>` tag plus one
   index line).
2. One path into `main` (§Open 2–3), each merge reviewed by a session that did not write it; nothing else merges.
3. One name per concept: reconcile `docs/glossary.md` across the merged branches (e.g. *exact series*, *optimal
   quality*, *pairing*, *lossy series*; done for these on `claude/core-next`), and rename in code where two names mean one thing.
4. One implementation per job: where two branches or two clients do the same work, keep one and record the other's
   removal; experiment flags that no line still uses leave `main`; lab code stays on its line branch.
5. Every line file in `docs/lines/` reflects the unified state; stale lines say so.

*2026-11-11 (the owner):* this is done as part of the demo, limited to the demo path, before 2026-11-13; the rest
after it ([`optimal-quality.md`](optimal-quality.md) §Decisions, 2026-11-11). Understanding comes with it: the
findings-only rows of the night of 11-11 (OPT-SIMPLIFY, CLEAN-FIND, NAMES-FIND, DEFAULTS-FIND, ESSENTIALS) feed
steps 3 and 4.

## Decisions (the owner's)

* 2026-10-03: push any branch but `main`; never force-push or rewrite pushed history.
* 2026-10-07: an independent product, fully MIT; author `dary-dc <crespoydelgado@gmail.com>`, no trailers.
* 2026-10-14: a work branch takes finished work only. 2026-10-17: every merge needs the owner's explicit word per PR.
* 2026-10-18: direction, not destination: designs show what decides each choice and stay switchable; test-only code
  stays out of product functions.
* 2026-10-28: wt-pacs's choices are the owner's; the PCS's are its team's, so the two may differ by design (XXH3
  here, BLAKE3 at the PCS).
* 2026-11-04, corrected 2026-11-11: nothing reaches `main` uncleaned. An experiment still in use stays on its line's
  unified branch, which reaches `main` only once clean; one no longer in use is removed with a commit and recovered
  from history if needed again (`git log --diff-filter=D -- <path>`), not from a kept branch or tag (the 11-04 text
  said an `archive/<name>` tag and an index line). `lab/` on `main` is the measurement harness only: product code
  never imports `lab/`, no lab code sits inside product modules, nothing from `lab/` enters the deploy image or the
  default build; `scripts/check_lab_absent.sh` enforces it in the gate. `lab/` off `main` entirely is a proposal
  (row LAB-OFF-MAIN, `docs/reviews/lab-off-main.md`: options A–E, E recommended first).
* 2026-11-09: nothing reaches `main` without review; the demo is built on `claude/core`.
* 2026-11-11: wt-pacs stays self-contained: line state lives in `docs/lines/`, the private notes keep only rules such
  as forbidden topics and strings. The work queue's rows run in parallel while the usage window is free.
* 2026-11-11 evening: the demo is suspended; the product goes on, and the core design is closed with what it has.
  Before the owner's return (2026-11-13, about 21:00 UTC) agents build one unified proposal branch per line
  (`claude/unified-<line>`), each reviewed by another session; the owner reviews them, asks for minimal fixes and
  schedules the merges into each line's unified branch; the merge into `main` (PR 367, then PR 250) follows the next
  week or the weekend. Then about two weeks with almost no steering: **no merges anywhere**, except those the owner
  names; each question is one branch and one draft PR with a review row; building the proposal branches is the one
  merge agents do. The work queue (`claude/work-ledger:docs/queue-2026-11-10.md`, the owner's decisions of 21:15 and
  21:30 UTC) holds the rows and the defaults until the owner decides them.

## Pointers

`CLAUDE.md`, `README.md`, `scripts/gate.sh`; `claude/repo-inventory:docs/inventory-2026-11-09.md`; the line branches
above; `docs/merge-readiness.md`; `docs/reviews/merge-plan.md`.
