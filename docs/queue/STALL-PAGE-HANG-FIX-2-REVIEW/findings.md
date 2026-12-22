# STALL-PAGE-HANG-FIX-2-REVIEW: findings

Blind review, 2026-12-22, of `claude/stall-from-oldest-ask` `a34f6de0f..944864579` (PR 668, draft, into
`claude/release-v0`), against `docs/queue/STALL-PAGE-HANG-FIX-REVIEW/findings.md` B1, m1, m2. No blocker.
Ready to merge: `claude/stall-from-oldest-ask`, `944864579`.

## Checked and right

* **B1 closed, measured on the merged tree.** `wc -c docs/lines/transport.md`: 12 279 on `claude/release-v0`, 12 256 at
  `944864579`, 12 256 in `git merge-tree --write-tree origin/claude/release-v0 944864579` (`05e42f917`, clean). Limit
  12 288 (`scripts/gate.sh:88-89`). The gate's step itself, run over every `docs/lines/*.md` of the branch and of the
  merged tree: none over.
* **No open PR or owed run dropped against the release's copy.** Every `#NNN` / `PR NNN` on `claude/release-v0`'s
  `transport.md` is on the merged tree's. The §Owed runs section is untouched; T7's and T8's owed items are kept word for
  word in substance (T7 reworded, same range). The clauses cut are finished ones (PR 527 and the dial deadline, now one
  line; T8's #599/#600 asides, both still listed in the gather entry; T10's "since PR 494's branch was merged"; T5's
  queue-row names, which CLAUDE.md §Names keeps out of `docs/` anyway).
* **m1 as worded.** The Verdict line and the plain-words paragraph now say *measured*: 5 of 13 `release` pages unfinished
  at 600 s, no error; *inferred, not shown*: still loading, from #681's run (56 and 72 of 80). The correction notes say
  "three times" and keep the history in place.
* **m2 as worded.** The doubling wait is labelled *theory* "from `downloader.js` at `524e57ed0`", as #681's page
  (`start-under-a-blackout.md:21` at `b8436ca0f`) labels it, in both places.
* **Nothing else changed:** `git diff --stat a34f6de0f..944864579` two files, the page and the line doc.
  `scripts/check_links.py`: 3 unresolved at `a34f6de0f`, at `944864579` and on the merged tree, the same 3, none on
  these pages. `scripts/comment_budget.sh` ok on the merged tree.

## Minor (none blocks)

* **m1. #681 no longer named in the line doc.** `a34f6de0f`'s stall entry ended "the start without a retry is #681's";
  the shortened entry drops it. #681 is open (draft, into the release) and is listed in its own branch's
  `docs/lines/transport.md:81`, so it returns when #681 merges; `claude/release-v0`'s copy never named it. No change.
* **m2. #681's merge after this one.** `claude/start-under-blackout`'s own `transport.md` is 12 771 bytes, and merging it
  onto release + #668 conflicts in that file (13 411 bytes with conflict markers). START-UNDER-BLACKOUT-REVIEW already
  reports the conflict (its findings line 47); whoever resolves it at #681's merge must bring the file within 12 288, as
  this fix did. No fix row here: the size is settled only by that hand resolution, which the merge rule's green gate
  already checks.

## Not run

The whole gate (documents only; its two doc steps and the comment budget run by hand). No CI run on `944864579`:
CI's gate runs only on `claude/release-*`. The line doc's "its fix's review next" is now stale; not touched, the branch
is not this row's and it is reviewed as is.
