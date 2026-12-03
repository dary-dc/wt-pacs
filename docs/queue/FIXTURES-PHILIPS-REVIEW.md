state: done
started: 2026-12-03 09:47 UTC
heartbeat: 2026-12-03 10:06 UTC
by: 1FZJH9yB
outputs: the review in docs/queue/FIXTURES-PHILIPS/pr-body.md §Review (this branch); raw rows, hand.py, mutants in docs/queue/FIXTURES-PHILIPS-REVIEW/; no PR (opening it was refused to this session too); not merged (Amendment 8)
## Resume
Done. Owed: a session or the owner opens the draft PR from claude/fixtures-philips (f09a13685) into claude/eval-release with
docs/queue/FIXTURES-PHILIPS/pr-body.md as its body (it now carries §Review); the coordinator merges it --no-ff after PR 450
(Amendment 8), or into main's successor branch as the queue then says, never main. The line doc docs/lines/metadata.md lives
on the author's branch (push only your own branch): its "Its review ... is due" becomes "reviewed, no blocker" at the merge.
## Result
1. No blocker. Ran on claude/fixtures-philips f09a13685 (contains the eval-release tip bd36b2be1, 0 behind).
2. Pins re-fetched: each HEAD equals its pin, trees clean; licences BSD 2-clause (both image sets), dcm2niix its own.
3. check.py reproduced exactly (measured, 1 min 40 s): 8 sets exact, 0 of 5 351 frames differ, enh_xa10 refused by name.
4. Three frames a set by hand (measured): 24 of 24 bit-exact from the bundle's codestream against the file's bytes, and
   rescale and window equal to the file's, both rescales of enh_t1 and enh_fmap included.
5. Per-frame window mutants W1-W4 each fail the check; an identifier scan of 4 911 file values finds none in any output
   but the set name Magdeburg_2014 (the source's folder name, a city also in InstitutionAddress): judged acceptable.
6. Gate --quick --no-browser on f09a13685: GATE OK in 501 s (skips named in §Review).
7. Non-blockers: N1 a refused set passes the check (mutant R1, exit 0); N2 the build order (tools.sh, with meson, before
   cargo) in the Resume and §Conformance sets; N3 age, sex, weight and times not in the identifier list.
Fixtures and limits: nine public brain MR series, 64 to 256 px, uncompressed explicit VR little endian, 12/16 bits, HTJ2K
only; no colour, compressed syntax, ultrasound or DBT; nothing about speed or size.
In plain words: the new test files from two public collections were fetched again exactly as pinned, and I checked by
hand, frame by frame, that what our server would send is bit for bit the picture in the original file with the right
brightness settings. It is. When I deliberately broke how brightness settings are read, the check caught every break.
One weakness: if the reader started refusing a set it handles today, the check would still say OK; that is a small
follow-up, not a reason to hold the merge. Owner decisions: none.
