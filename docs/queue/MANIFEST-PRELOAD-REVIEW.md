state: started
started: 2026-12-06 15:10 UTC
heartbeat: 2026-12-06 15:30 UTC
by: Mk1YmD3u
outputs: (pending) findings here and in PR 504's body; nothing merged
## Resume
2026-12-06 15:11 UTC: code read (index.html line, wasm-glue.js manifest(), viewer.js startOf/dialEarly/delivered, head.js); rows of all three runs re-derived (match the summary); three mutants of the new assertion killed (crossorigin dropped, line deleted, as=script). Finding so far: §2's "any other link" row holds only for delivery view (a ?delivery=exact|level link fetches its delivery's metadata at 2->3, beside today's manifest: a tie by theory). Next: the gate --quick on 8494f57e6 in /tmp worktree; then the aged-seconds mutant rerun if time allows (lab/page-open/manifest-preload.mjs with the touch -d '-2 hours' changed to seconds, MUTANT=1, 8 rounds).
2026-12-06 15:13 UTC: building the container (wasm-pack, nginx, ingest/tools.sh into /tmp/claude-0/build). The stale-manifest mutant: lab/page-open/manifest-preload.mjs with one line after the two-hour touch, `if (process.env.STALE) execFileSync("touch", ["-d", "+1 day", path.join(site, "client/decode/wasm/build/manifest.sha256")]);` (a Last-Modified after the Date gives no heuristic freshness), run STALE=1 MUTANT=1 and STALE=1, 8 rounds each.
2026-12-06 15:26 UTC: the gate --quick running on 8494f57e6 (log /tmp/claude-0/gate.log in this container); ingest/tools.sh building (meson installed with pip).
2026-12-06 15:30 UTC: gate --quick GREEN on 8494f57e6 (57 steps, 803 s; skipped: the ingest-build-bound steps, lavapipe, the stacks' fixtures, Firefox, and --quick's decoders' rebuild and absence checks). Running now: STALE=1 MUTANT=1 then STALE=1, 8 rounds each, rows to /tmp/claude-0/rows/ then docs/queue/MANIFEST-PRELOAD-REVIEW/.
