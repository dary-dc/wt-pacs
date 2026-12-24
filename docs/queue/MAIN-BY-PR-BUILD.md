state: done
started: 2026-12-24 00:23 UTC
heartbeat: 2026-12-24 00:30 UTC
by: 5sgngt9E
outputs: claude/main-by-pr, 42aa9472b, PR 784

## Resume

2026-12-24 00:29 UTC: show run 51473050680 green, rows and evidence §8 at 7ff0dc100; next: gate --quick --brief, line-doc size on merged tree, draft PR
2026-12-24 00:27 UTC: script, test (5 mutants killed), main-images.yml, show workflow pushed at aabf74df3; next: read the show run's rows, write evidence §8, docs, gate, PR
2026-12-24 00:25 UTC: design merged in (PR 578) at ec25b2df7; next: deploy/main-images.sh + stub test + main-images.yml + registry show workflow
2026-12-24 00:23 UTC: claimed. Next: the brief.

## Result

Done: option (b) of docs/deploy/evidence/main-by-pr.md (PR 578) built as written on claude/main-by-pr, draft PR 784 into claude/release-v0.
deploy/name-main-images.sh finds the release commit with main's tree whose five images exist and names them again under main's commit (buildx imagetools create); none: exit 1, the missing images named, nothing named. .github/workflows/main-images.yml runs it on push to main. No image rebuilt.
Checked (stub registry, in the gate): equal trees copied, unequal refused, a missing image refused, the older same-tree commit lends; 5 mutants, each killed.
Shown (real registry:2, throwaway names, run 51473050680): main's five names' index digest equals the release's; both refusals name nothing; docker pull of main's name works. Limits: busybox stand-in images, ghcr.io not exercised, not timed.
Gate: --quick stops at prerequisites here (no WASM build, no docker daemon); changed tests, comment budget, line-doc size run directly, pass; CI's gate does not run on this branch: the merged tree's gate is owed to the review.
Evidence §8, docs/deploy/design.md (Decided, Open), deploy/README.md, docs/lines/release.md updated.
In plain words: when main moves, its commit gets the very images the release ran, in a copy, never a rebuild; if main holds anything the release does not, it refuses and deploy.sh refuses as today.
Owner: the ruleset change (seven settings, one line each, in PR 784's body) and §4's probe on a throwaway branch are yours; merge main into the release before each release PR.
