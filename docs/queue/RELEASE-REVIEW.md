state: done
started: 2026-12-03 09:27 UTC
heartbeat: 2026-12-03 10:03 UTC
by: FnTva15f
outputs: PR 450's body rewritten for claude/eval-release c5b811b9b; claude/release-review (59fd11fb1, 7a350ffd4, db03361ab, f4658307e) in claude/eval-release with the line doc c5b811b9b
## Resume
Done. Claimed 09:27, three minutes before the 09:30 cutoff (Amendment 8). Nothing owed by this row; PR 450 waits for
the owner's merge, by its number.
## Result
1. No blocker. The 31 merges into claude/eval-release since 12-01 each have a review row by another session, done,
   no blocker open; the 24 direct commits are those reviews' minors and line docs (one code line, a comment removed).
2. Gate (measured): CI runs 47061585127 and 47061599222 on bd36b2be1 green, GATE OK in 619 s, the one allowed skip.
   Here, full gate on 7a350ffd4 green up to the decoders' rebuild, whose Docker Hub pull was refused; rebuilt by hand
   from mirror.gcr.io at the pinned digest to the committed bytes, then the three absence checks OK.
3. Docs made true at the tip: docs/design/ (the page view removed, the level delivery merged, PR 473 left out, the
   cache timed on a phone); docs/defaults.md (45 moved pointers, six missing client rows); README's status line.
4. A process slip: the four doc commits reached claude/eval-release as a fast-forward, not a --no-ff merge: a
   git pull --rebase before the push flattened the merge (1b5a34346, never pushed). Same tree; not rewritten (no
   force-push). Said at the top of PR 450.
5. Conditions: 1-6 met (2 as a function check, 3 reworded); 7 not swept. Out: PR 473, docs/studies.md (PR never
   opened), FIXTURES-PHILIPS, the week's runs on their branches.
6. Fixtures and limits: the gate's smoke and synthetic series, the fetched usb_cine, usb_cine_rgb (lossy-sourced,
   64 frames) and dbts_a1 (56); headless Chromium on SwiftShader; one hosted runner, one 4-core container.
In plain words: the release branch is ready for your merge into main; every piece of it was reviewed by a session
that did not write it, and the full tests pass. This review only corrected documents that had fallen behind the code.
Owner decision: merge PR 450, by its number.
