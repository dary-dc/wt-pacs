state: done
started: 2026-12-01 20:46 UTC
heartbeat: 2026-12-01 21:10 UTC
by: dRBZoEns
outputs: claude/simplify-build-raw f45e91d9a, draft PR 459 into claude/eval-release; SIMPLIFY-BUILD-RAW-REVIEW appended
## Resume
Done. Nothing left; the review row SIMPLIFY-BUILD-RAW-REVIEW merges PR 459 by the rule.
## Result
* R3 built: `docs/phone-rows/raw/` (19 files, 54 005 lines, 7.8 MB, measured) removed from claude/eval-release in
  f45e91d9a; byte-identical at 4e492c92, an ancestor of the release, so history keeps them.
* `docs/phone-rows/README.md` Reproduce now extracts them with `git archive 4e492c92`; run as written, all four
  `lab/phone` scripts print their tables (exit 0). `hidden-page-decode.md` cites `4e492c92:`; six other documents
  already cited a ref and are unchanged; `lab/phone` usage lines say RAW_DIR.
* check_links: 0 unresolved; mutated (the old `raw/` link back) it fails. Limit found here: a bare removed path on a
  line holding any hex id (a load id) passes the checker's history rule unguarded.
* Gate: full, OK in 463 s on one 4-core cloud container, docker started; 12 steps skipped by name in PR 459's body
  (ingest build, numpy, lavapipe, stacks fixtures, Firefox, nginx); none reads `docs/phone-rows/`. Nothing timed:
  no product file changed. Fixtures: none read.
* In plain words: the first phone run's raw logs sat in `docs/`; nothing in the product or tests reads them. Git
  keeps them at the commit that added them, so they leave the tree and the instructions fetch them from that commit;
  re-deriving the README's numbers that way gives the same tables. The release is 7.8 MB lighter, nothing lost.
* CI on PR 459: `deploy` green; `gate` red only at the allow-list step (GATE OK in 1130 s, then the unlisted skip
  "the pair's invariants: no writer"), red the same on the base at 709c30963; PR 455 fixes it there. Not this PR's.
