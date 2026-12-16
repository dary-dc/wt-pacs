state: done
started: 2026-12-16T01:49Z
heartbeat: 2026-12-16T01:53Z
by: 8YmsSgXS
outputs: findings here; blocker fix on claude/line-docs-client-review abab67a3d (from claude/line-docs-client
  532016359; no PR, not merged); map.md l.615 and l.824 corrected in place
## Resume
Done. Nothing left. The fix branch waits for the owner or the coordinator to take it into PR 530.
## Result
* Blind, against the old file at 600b96832 (= release-v0's tip, client.md unchanged since). *Measured:* 108 old
  top-level entries, each found as a map line or kept in place (PR table, four owed runs); all 58 map commits are
  ancestors of 600b96832; removed PRs 425, 426, 429, 439 merged and in the release, 250, 285, 289, 298, 299, 302
  closed unmerged (gh api); every "moved to" item found in the new file; devices.md's two moved blocks verbatim;
  check_links 0 unresolved.
* **B1 (blocker, open items lost):** old l.615 names the rows carrying the owner's 11-14..16 decisions, PRs 389, 394,
  395, 397, 400. All five are open drafts whose branches (depth8, cache-arms, report-arms, mobile-decode,
  phone-round) are not in 600b96832; the map said "done", the new file named none but #389 (as a question). Fixed:
  one §PRs row on claude/line-docs-client-review; map corrected in place.
* m1: In flight said every named branch is in the release "but for three"; also outside: those five, device-round-3,
  phone-run. Corrected in the same commit. m2: the revalidate flag's condition (no round until claude/phone-run
  carries it) dropped; restored.
* Limits (the fixtures): one commit, 600b96832; PR states as of 2026-12-16 about 01:50 UTC; open items read by name and
  keyword, not every clause; other line docs not read; gate.sh --quick --no-browser stops at its prerequisites here
  (WASM client unbuilt); docs only, nothing timed. New size 14 781 bytes (*measured*, wc -c).
* For the owner, in plain words: the shortened client file (112 KB to 14 KB) keeps almost everything that is still
  open. One slip: five draft pull requests that were never merged (the 8-bit depth cut, the cache and report test
  rigs, the mobile decode options, the phone runner) were marked finished and disappeared from the file's list of
  PRs. They are still open on GitHub and still need your merge-or-close call, so a fix puts them back in one table
  row. With it, nothing open is lost. Owner decisions: none new; taking the fix into PR 530, and merging, is yours.
