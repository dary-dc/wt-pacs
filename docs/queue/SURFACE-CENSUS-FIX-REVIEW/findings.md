# SURFACE-CENSUS-FIX-REVIEW: findings

*2026-12-23, blind (this session wrote none of the census or its fix). `claude/surface-census` `f84f707bb` (the tip
SURFACE-CENSUS-REVIEW read) to `668c02b25` (SURFACE-CENSUS-FIX: `a758e951e`, `668c02b25`), PR 677. Everything below
is **read** (`git diff`, `git show <tip>:<file> | sed -n`); nothing was run but `scripts/comment_budget.sh` and the gate's
line-doc size check on the tip.*

## Scope of the diff

Six files, all under `docs/`: `surface-census.md`, `surface-census/{page,client,server,wire}.md`, `lines/client.md`
(50 insertions, 46 deletions). No code, no lab file, no rows changed.

## Each finding the fix names

* **B1 closed.** `surface-census.md` P4, `page.md` C5, M2 and the paragraph under its §5 keep the old claim quoted and
  marked *Corrected 2026-12-23 (review)*, and now say `check-view.js:97` reads `controller.client.stats().exact`
  (re-read at the tip: `return { readbacks: out, stats: controller.client.stats().exact };`), that `seen` holds
  `exact`/`inexact`/`unchecked` and a count per route (`controller.js:205-209`, re-read), not exactness per route
  (`consumer.js:146-149`, re-read). The lab readers named are each at the line cited: `levers.js:66` (`checked:
  stats.exact`), `top-first/run.mjs:382,483`, `top-first/page.js:61`, `total-time/page.js:53`, `dispatch-rig.ts:730`.
  P4 is "stays unless the lab counts the split itself"; `page.md` C5's fix sketch is marked conditional.
* **M2 closed.** P2's "a reader loses" cell and `client.md` C7 keep `View.connect(url, certHash, opts, issuedAt)`
  (`docs/design/client.md:21`, `viewer.js:350`, both re-read) and scope the shed fields to the dialled path; the old
  plan quoted beside its correction.
* **M1 closed.** U1 and `client.md` C4 say an old alias is refused by name, not ignored, with the reason; C4's README
  lines now include `:396` (re-read: it teaches `?fill=0`).
* **m2 closed.** P6's "never run" scoped to the viewer checks; the gate's paint check named (`gate.sh:213`, re-read).
* **m4 closed.** The plain-words paragraph says an exact frame and a dropped server were not run (matches `run.md:68,74`)
  and adds a dated two-line note of what the review corrected.
* **m5 closed.** Every row and arm name in the census pages replaced by what it is (`lab-out-of-product`,
  `unused-code-out`, `av1-lossless-to-lab`, `R3`); `git grep` of the five census files at the tip finds none left.
  `docs/lines/client.md` says "on phones and desktops".

## Beyond the findings

* **m1 (no action).** `668c02b25` shortens two other sentences of `docs/lines/client.md` (the Plan line drops "from the
  items below"; "the page view's last commit is" becomes "the page view ended at") and the census pointer. No finding
  asked for them; they keep the file at 12 284 bytes, under the gate's 12 288 (`gate.sh:88-89`), and lose no fact the
  file's other sections do not hold. Accepted as the cost of the size rule.
* `lab/proposals/r3_arm.sh` is still cited as a path: the file's name, not a name the page chose; nothing to do.
* `scripts/comment_budget.sh`: ok. Line docs: all within 12 288 bytes. The gate was not run (docs only; the census's own
  log stops at its prerequisites in a cloud container).

**Verdict:** each finding the fix names is closed in place, nothing else changed but m1's size trims. No blocker, no
fix row. Ready to merge: `claude/surface-census`, `668c02b25` — by no row (the brief: the census is not merged).
