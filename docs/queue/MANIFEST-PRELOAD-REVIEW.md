state: started
started: 2026-12-06 15:10 UTC
heartbeat: 2026-12-06 15:11 UTC
by: Mk1YmD3u
outputs: (pending) findings here and in PR 504's body; nothing merged
## Resume
2026-12-06 15:11 UTC: code read (index.html line, wasm-glue.js manifest(), viewer.js startOf/dialEarly/delivered, head.js); rows of all three runs re-derived (match the summary); three mutants of the new assertion killed (crossorigin dropped, line deleted, as=script). Finding so far: §2's "any other link" row holds only for delivery view (a ?delivery=exact|level link fetches its delivery's metadata at 2->3, beside today's manifest: a tie by theory). Next: the gate --quick on 8494f57e6 in /tmp worktree; then the aged-seconds mutant rerun if time allows (lab/page-open/manifest-preload.mjs with the touch -d '-2 hours' changed to seconds, MUTANT=1, 8 rounds).
