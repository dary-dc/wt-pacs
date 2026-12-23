state: done
started: 2026-12-23 13:54 UTC
heartbeat: 2026-12-23 14:00 UTC
by: SBFFv9dh
outputs: claude/deploy-from-zero, 14ca74815, PR 740 (draft, updated)

## Resume

2026-12-23 13:59 UTC: 14:25 pushed 14ca74815 (§Decided, §3 table, §6-§8, server-alone.md, line doc); next: gate in a scratch merge onto claude/release-v0, PR 740 body, done
2026-12-23 13:57 UTC: 14:12 read done (deploy/, client dial-link/list, server flags, available_parallelism under affinity measured); next: write §Decided, §6-§8 in docs/design/deploy-from-zero.md + deploy-from-zero/server-alone.md, push to claude/deploy-from-zero
2026-12-23 13:54 UTC: claimed 13:56; reading deploy/ for the brief's four parts; output docs/design/deploy-from-zero.md §6 or a sibling page on claude/deploy-from-zero (PR 740)
2026-12-23 13:54 UTC: claimed. Next: the brief.

## Result

Done: documents only, on PR 740 (`claude/deploy-from-zero` at `14ca74815`, into `claude/release-v0`, draft, body updated). `docs/design/deploy-from-zero.md` gains §Decided (the owner's two programs; A and C set aside with what brings them back), a D-against-B-with-nginx table, §6–§8 and `deploy-from-zero/server-alone.md`.
(1) Proposed, provisional: §4's removals and §6's files now, then D; B with nginx if Docker is to go (it needs CI to publish a binary and the page's files, which nothing does today).
(2) A host reads 6 files, 27.7 kB, of the whole clone `deploy.sh` needs (*counted*). Proposed (*theory*): they travel in the server's image, `docker cp` into `releases/<commit>/`, version = commit, back = a link; H6 by one compare-API request.
(3) Several servers are named per series, not proxied. Found (*counted*): the CSP allows one transport origin and the list gives every row one dialling port, so a series on another port would get a refused link and one on another host loses the early dial's 0.97 rt (*measured*, open-dial-first's fixtures). Nothing to do now: no host runs several servers, and the page lists the three changes for when one does.
(4) The server's image beside a host's nginx: nine steps by hand, written from the files, not run on a host. Cores: tokio's threads follow a quota (*measured* 12-16) and an affinity mask (*measured* here, rustc 1.97, `taskset`, one 4-core container; Docker's `--cpuset-cpus` not run); neither under load.
Gate: not run whole (the container lacks the WASM client build); on the merge onto `claude/release-v0`, line-doc sizes pass, personal paths pass, links show 3 unresolved in files this PR does not touch.
For the owner, plainly: you keep nginx for the page and the Rust server for frames. The simplest next step keeps today's two containers, drops the unused pieces, and stops copying the whole repository to the host: the six files it really uses ride inside the image. Several transport servers work by each series' file naming its server; three small page changes are owed when that day comes. A host with its own nginx can run our server image alone in nine steps.
