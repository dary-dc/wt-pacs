# docs/lines/client.md: the map of CLIENT-TRIM's removals

From `claude/release-v0` `6e07bbd00` (20 487 bytes) to `claude/client-trim` `690c4137d` (12 182 bytes, *measured*,
`wc -c`; limit 12 288, LINE-SIZE-CHECK). One line per removed entry: "done at <commit or PR>" or "moved to <section>".
Where an entry held an open item, the item is named and where it now stands. Line numbers are the old file's; the
whole old file is `git show 6e07bbd00:docs/lines/client.md`. Commits named are ancestors of `6e07bbd00`
(`git merge-base --is-ancestor`); PR states read with `gh api` on 2026-12-16 about 13:30 UTC.

## Removed

* l.46–56 Telemetry, one thing in one step (TELEMETRY-V0-3): done at `4fd57d4a0` (PR 544, reviewed, merged). Open items
  moved: M2 (a kept *Don't send* against `?telemetry=1`) to §Waits for the owner, *Telemetry*; the check's empty
  `${ELEMENT}`/`${MEDIA_SRC}` (minor) to §In flight, *Known*. Its readings and fixtures:
  `docs/queue/TELEMETRY-V0-3.md` on this branch and `lab/visit-report/rows/*-1216-v0-3.txt`.
* l.58–62 The device round's state: moved to §Waits for the owner, *The device round* (the PHONE-ROUND-* files and
  `devices.md`, not re-read). PHONE-PROBE-RUN and PHONE-DRY-RUN, local with no status file: already in §Owed runs, *Local*.
* l.80–91 One window for the fill and on demand (MODES-ONE-WINDOW): the page done at `ccaf65e1a`, fixed in place at
  `7c32d8529`; its review narrative is in `docs/queue/MODES-ONE-WINDOW-REVIEW.md` and `MODES-ONE-WINDOW-FIX-REVIEW.md`
  here. Open items moved: the owed runs (the owner's word on data used, then O1, O2, O3, O4) to §Owed runs, *The ask
  model*; the fix review's blocker, which ended the loop's second round, to §Waits for the owner, *MODES-ONE-WINDOW*.
* l.93–107 D and K, the modes as presets (VIEW-DK-DESIGN): done at `feac1e42d`, fixed at `6ddf942b0`, re-reviewed with
  no blocker (VIEW-DK-DESIGN-FIX-REVIEW). Open item moved: owed O1 (today's wire, ranked streams, `bbr`), O2, O4, O5,
  O6, O3 retired, to §Owed runs, *The ask model*. The derived figures (37 of 168 inputs; 0 of 5 472, 215 at one frame)
  stay in `ask-model.md` §14 and `lab/view-dk/`.
* l.109–115 Read-ahead against window and on demand (READ-AHEAD-O1): done at `e0e8107f3` (`claude/read-ahead-o1`),
  in the release through PR 543 (`63d9ad51c`). Verdict (read-ahead not the default; K1 ×1.14–1.27, the lossless press
  ×2.0–2.6, `dbts_b1-q8-g8` only) in `docs/queue/READ-AHEAD-O1.md` here, named by `lab/read-ahead/README.md`. No open
  item. Not in `ask-model.md`: see the result.
* l.117–118 The three entries reach the release through PRESET-DOCS-GATHER: done at `63d9ad51c` (PR 543, merged).
* l.124 PR #494 (the release of 2026-12-07 into `main`): closed unmerged 2026-12-16 02:51 UTC (`gh api`; the ledger's
  coordination file, 12-15: closed with 504, 493, 492, 491, 486).
* l.125 #250 and l.131 #289, #299, #302 (named beside #367 and #303): closed unmerged (`gh api`).
* l.122–137 the §PRs table's state column: every PR left is an open draft (`gh api`), now one line above the table;
  #367, #382 and #303 read "open" and are drafts.

## Shortened, nothing open dropped

* l.3–9 the header: LINE-DOCS-CLIENT's map and review pointers; the review's findings are named in that map's row
  (`docs/queue/LINE-DOCS-CLIENT-REVIEW.md`).
* l.13–15 §Plan, l.19–28 §Goal: the same content in fewer words.
* l.32–38 §One view: SIMPLIFY-BUILD-VIEW's branch and target, the four start settings' detail ("now the code: the page
  dials, ...") and the tag's content ("with the cache and PR 462's clock helper"): done at PR 466 (merged into
  `claude/eval-release`); the tag `view/page-last` at `23367a270` holds them.
* l.42–44 §In flight's opening; l.64–78 *Known*: the same items, fewer words.
* l.139–172 §Owed runs, l.174–203 §Waits for the owner: every item kept; links show the file name only.
* l.205–223 §Pointers: every file kept; dropped the glosses "§Optimal quality, exact on request; §The viewer", "which
  results hold in which engine", "sources only, checked 2026-11-10" and the ledger's `docs/queue/` (named in the header).
