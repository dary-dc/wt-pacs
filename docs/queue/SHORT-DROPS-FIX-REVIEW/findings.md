# SHORT-DROPS-FIX-REVIEW: PR 715, `claude/short-drops` at `54c595106`

Blind (SHORT-DROPS-FIX was `4PaXXz3D`, SHORT-DROPS-REVIEW `4YnJVXap`, SHORT-DROPS `4nJQXWzB`), 2026-12-23, by §Reviews of
`docs/queue-measure-2026-12-22.md`. Read: `git diff b9f2cc826 54c595106`, then the branch merged `--no-ff` onto
`claude/apple-network-change` (its ancestor, so a clean merge) in a scratch tree.

## B1: closed

* `scripts/check_personal_paths.sh` on the merged tree prints `no personal path`, exit 0. On `b9f2cc826` it prints
  `lab/short-drops/rows/macos-26-safari/caddy.log:11: … "/Users/runner/Library/Application Support/Caddy/autosave.json"` (and
  the other five) then `a personal path above: take it from the environment, or make it relative to the repository`.
* The six `rows/*/caddy.log` are gone; `git check-ignore -v lab/short-drops/rows/macos-26-safari/caddy.log` answers
  `lab/short-drops/.gitignore:2:caddy.log`, so a later copy from the artifacts is not added. `run.sh:65` still writes
  `$RUN/caddy.log`, which the runner's artifact keeps; `git grep caddy.log` finds nothing that cites one.

## m1–m4: as the findings say

* **m1.** Run 51258222926: `created_at` 2026-12-23T05:39:30Z, `updated_at` 06:12:45Z, success, `91658dd4e` (`gh api`); the
  page says 05:39–06:13 with both times.
* **m2.** Safari `h3` removed-20s asking, the retry's `connectMs`: −69, −85, −84 (`macos-15`, `h2`), −61, −6, −19
  (`macos-26`, `h3`): negative 6 of 6, −6 to −85, as the cell now says; §Results' exception added.
* **m3.** §3 now "the bulk of mobile's lost time, §1", the wording of §1 (line 30) and §Protocol (line 100).
* **m4.** `docs/transport/design.md` adds "the address a loopback alias", the page's §2 theory (line 82).

## Nothing else changed

`git diff --stat b9f2cc826 54c595106`: those nine files only (two docs, `.gitignore`, six logs removed); no code, no rows,
no prediction. `docs/lines/transport.md` is byte-identical to `b9f2cc826` (an added line was reverted for size).
On the merged tree: `check_links.py` 3 unresolved, the base's three; `comment_budget.sh` ok; line docs within 12 288 bytes
(`transport.md` 12 284). `scripts/gate.sh --quick` stops at its prerequisites here (`missing
client/transport/wasm/pkg/transport_wasm_bg.wasm`, log `gate.log`): the browser, server and decoder steps are not run in
this container, and no CI gate runs on a PR into `claude/apple-network-change`. Nothing in the change touches them.

## Minor

* **m1.** `docs/lines/transport.md` sits 4 bytes under its ceiling: the next row on this line has no room for a status
  line without trimming first (§Rules of this file, line docs). Not a fix row.

Verdict: no blocker. Ready to merge: `claude/short-drops`, `54c595106` (into `claude/apple-network-change`).
