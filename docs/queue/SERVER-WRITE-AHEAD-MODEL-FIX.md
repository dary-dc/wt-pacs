state: done
started: 2026-12-25 20:31 UTC
heartbeat: 2026-12-25 20:45 UTC
by: oDtSx83D
outputs: claude/server-write-ahead, 835ac5347, PR 904

## Resume

2026-12-25 20:40 UTC: Done: merge 340bc9945, tests 966c2c971, page corrected 6c77ebed0 (write-ahead.md, list-with-a-bound §5, design.md Open, line doc 12269 B); unit test in docs/queue/SERVER-WRITE-AHEAD-MODEL-FIX/. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SERVER-WRITE-AHEAD-MODEL-FIX/gate.log, PR 904 body, done.
2026-12-25 20:36 UTC: Done: release-v0 f238db911 merged into claude/server-write-ahead (340bc9945 + test fixes); requeue patch closes B1 in a quinn-proto unit test (passes; mutant without the patch fails both the header order and a raise). Next: correct the page §§ answer,1,2,3,9,10,11, drawing, design.md Open, list-with-a-bound §5, m1-m5; gate.
2026-12-25 20:31 UTC: claimed. Next: the brief.

## Result

B1 closed by option (0). `claude/release-v0` at `f238db911` is merged into `claude/server-write-ahead` (`340bc9945`, with follow-ups `966c2c971` and `835ac5347`). It carries quinn-proto's requeue on `set_priority`, beside the branch's unsent-bytes patch.
Measured (a quinn-proto 0.11.19 unit test as patched, `docs/queue/SERVER-WRITE-AHEAD-MODEL-FIX/rank_reaches_the_queue.rs`): the new stream's first STREAM frame comes first even with its rank set after its 2 B head (wtransport's order), and so does a begun stream that is raised. Mutant: with the requeue taken out, both send the old stream first. The release's own test passes on the merged tree.
So the answer's claim holds as built, and §1's limit falls: RETURN may raise a paused frame, and *Ruled out* falls with it. Options (1) and (2) were not needed.
`6c77ebed0` corrects in place `write-ahead.md` (§§ answer, 1–4, items 8, 9, 11, 13, §9, the drawing, the plain prose amended), `list-with-a-bound.md` §5 (*Build needed*: the trial merges the same tip; each row set names its commit; arm R) and `design.md`'s Open line. m1–m5 are gathered there.
Found in the merge: the release reverted PR 839's depth by the link, so A is depth 4 again. Only cellular p50 2.15 MB moves (A 1 118 → 1 058 ms, derived), and the verdict stands. *A + 839* now runs as A* (lab `askDepth`). The trial's counted rows on `claude/list-bounded` up to `361a5217d` predate the patch and compare only among themselves.
A merge-only bug was fixed: the lab's read-ahead tally indexed the exact file's frames, so a release test panicked under lab-levers. The failing run before the fix was the mutation.
Gate: it stops at its prerequisites (no WASM build or wasm32 target), and CI did not run. Run by hand: server tests (default, telemetry, lab-levers), the client's transport and view tests, comment budget, line docs (transport 12 269 B) and links all pass. PR 904 conflicts with `claude/list-bounded` at `361a5217d` in one test-file hunk.
Theory, plus one unit test. Scope: quinn's send order only; the order a browser accepts streams in is not read.
For the owner: the plan for serving a new jump first relied on the network library honouring our ranking of a new image. As built, it did not: each new image was filed at the default rank before we could rank it. The release already holds a small library fix, made for a related delay, that moves a stream the moment it is ranked. With it, a test sends the new image first, and also an image we paused and later raised. So the design stands as written, and returning to a paused image costs nothing extra.
Owner decision (unchanged): whether a begun frame may pause.
