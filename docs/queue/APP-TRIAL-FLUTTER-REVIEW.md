state: started
started: 2026-12-23 11:31 UTC
heartbeat: 2026-12-23 11:35 UTC
by: 1Yc5BaD9
outputs: (none yet)

## Plan

Decided: whether PR 738 (`claude/app-trial-flutter` at `52a8e62e1`) is ready to merge, read blind against APP-TRIAL-FLUTTER's brief and plan (§Reviews).
Checks, simplest first: (1) the protocol `844e3ce8c` precedes counted run 51316723093 and its text is unchanged after, beyond Results; (2) the committed rows byte-equal the run's artifacts; (3) the digests and the paint recomputed from the run's bytes with the product's decoder and `client/paint/reference.js` where the artifacts carry them; (4) `verdict.mjs` mutated (each pass condition broken once, the verdict must fail); (5) nothing in `client/`, `server/`, an existing workflow or `Cargo.lock` changed, the new workflow obeys §CI machines; (6) on the branch merged onto `claude/release-v0` in a scratch tree: the dependency drift check (`lab_lock_follows_root`), comment budget, line-doc size, links, absence checks; (7) the page's counts (lines, copies, threads) against the code; claims inside the fixtures; any arm below its best; the simpler form looked for.
Rules out "ready to merge": a check that fails and is not a wording. Blockers append a fix row and its review; minors gathered.
Output: `docs/queue/APP-TRIAL-FLUTTER-REVIEW/findings.md` with any scripts beside it; no branch of its own.

## Resume

2026-12-23 11:35 UTC: 12:10 UTC: verdict.mjs reruns to the committed rows; mutants.sh 8 of 11 killed (screen, missing, errors not in pass); Flutter SHA-256s and the FlutterDartProject.mm quote hold; merged tree (release-v0 d38be878b + 52a8e62e1): drift 0, comment budget, line docs, links (3 pre-existing), personal paths ok. Next: gate --quick on /tmp/wt-merged (running), then findings.md.
2026-12-23 11:32 UTC: 11:55 UTC: protocol 844e3ce8c before run 51316723093, unchanged above Results; 13 rows byte-equal to artifacts, sums hold; all 18 kept paints recomputed with the product's WASM decoder (digest, samples, display rule, paint 0 bytes differ) by docs/queue/APP-TRIAL-FLUTTER-REVIEW/recompute.mjs. Next: verdict.mjs run and mutated, code read, merged-tree checks.
2026-12-23 11:31 UTC: claimed. Next: the brief.

## Result
