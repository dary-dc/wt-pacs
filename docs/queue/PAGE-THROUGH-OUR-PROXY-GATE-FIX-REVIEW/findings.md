# PAGE-THROUGH-OUR-PROXY-GATE-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/page-through-our-proxy` at `7e92ddf57` (PR 909, draft, open,
into `claude/app-docs-gather`), the fix of `docs/queue/PAGE-THROUGH-OUR-PROXY-FIX-REVIEW/findings.md` B1, n1, n2. 2026-12-26.

## What changed (`git diff aeda60ee2 7e92ddf57`)

Five files: three raw logs, the evidence page (three places), `docs/lines/app.md` (its date and one entry). Nothing else.

* **B1, personal paths.** Each of the three logs equals its parent with `/Users/runner/` and `/home/runner/` replaced by
  `~/` (sha1 of the substituted parent = sha1 of the fix, all three); no other byte moved. `git grep` finds neither home
  at `7e92ddf57`. The two logs beyond the findings' one (`ios-51820499212/series-server.log`,
  `android-51819730736/emulator.log`) are the same step's, so in scope.
* **B1, the backticked frame.** Line 130 now names "the contract's frame grey-16, which `ios.sh` copies into the series at
  run time": matches `lab/page-through-our-proxy/ios.sh:20-21` (`cp "$FRAME.j2c" ...`).
* **n1.** Run 51818354763 (head `40331ea8b`, Actions API), job 160202167436's log: `unit 1: proxied, open` at 17:12:35,
  its row with `NSURLErrorDomain Code=-1001` at 17:14:28, `unit 2` at 17:14:35, then `ios.sh: line 95: proxy[@]: unbound
  variable`. No rows directory for it on the branch. The corrected sentence matches; the old one is quoted, dated.
* **n2.** §2 now says one origin on Android, two on iOS, the old wording quoted, dated; matches the index line below it.

## On the branch merged onto `claude/app-docs-gather` (`aa62b4f8d`), a scratch tree (`--no-ff`, no conflict)

* `scripts/check_personal_paths.sh`: "no personal path" (base: the same).
* `scripts/check_links.py`: 3 unresolved, the same three as the base (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`,
  `:230`); `check_links_test.py` ok.
* Comment budget ok; every line doc within 12 288 bytes (`docs/lines/app.md` 6 459).
* Only these repository steps were run, not the full gate; CI did not run (the PR is not into `claude/release-v0`).

No blocker, no minor. Ready to merge: claude/page-through-our-proxy, 7e92ddf57.
