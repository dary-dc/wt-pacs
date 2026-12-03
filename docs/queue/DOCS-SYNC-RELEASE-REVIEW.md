state: done
started: 2026-12-02 13:46 UTC
heartbeat: 2026-12-02 14:09 UTC
by: nasNzVT1
outputs: PR 467 merged into claude/eval-release at 8c72c59d5 (merge b0184d24f; minors a19c268fb and the round-2 wording;
eval-release d3a399998 merged in); findings in PR 467's body; merged tree also at claude/docs-sync-release-merged
## Resume
Done. Nothing left.
## Result
* PR 467 (docs only) reviewed blind: no blocker. Every figure it quotes was found at its source (round 2's read,
  the link profiles' crossovers, FIT-SWITCH's cells, the phone view-fill diagnosis, final-state.md sections 2 and 5).
* Merged --no-ff onto the tip holding PRs 458, 453, 459, 460, 463, 464, then 451; conflicts in glossary.md and
  docs/lines/release.md, both sides kept.
* Minors fixed after the merge, as the row asks once PR 458 is in: the "on this tree" / "(PR 458)" clauses now say
  the cache is built and on (client/README.md, CLIENTS.md, design.html, defaults.md frame cache row); two older view
  rows of design.md marked superseded by the one view; round 2's not-decided measures named; the body's
  Generated-by line removed. Noted only: CLIENTS.md's "evictable on WebKit" clause; defaults.md's header tree;
  window v0 "not built" though PR 468 builds it behind ?window=v0.
* Checks on the merged tree: check_links 0 unresolved; comment budget OK; gate --quick OK twice (613 s, then 390 s
  after PR 451 came in; skips by name: ingest build, numpy/pydicom, Firefox, nginx, decoders' rebuild under --quick).
* Fixtures and limits: none run (docs only, nothing timed, no test added); the numbers are their sources', on one
  phone and one laptop over home Wi-Fi, three DBT volumes on one 4-core cloud host, no ultrasound timed, no multi-GB
  series.
For the owner: this change only touched documents, so it cannot slow the product. The documents now say what you
decided for this release, every number checks out against where it came from, and the few lines that still called the cache
"coming" now say it is on, because it was merged while this waited. It is in the release.
