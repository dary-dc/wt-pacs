state: done
started: 2026-12-09 17:16 UTC
heartbeat: 2026-12-09 17:40 UTC
by: qSHrvTTV
outputs: claude/api-v0-d3 at 8e56854ea (25f93a352 merge of claude/release-v0 5e818c787 --no-ff; 8e56854ea client/viewer/viewer-names.test.mjs in scripts/gate.sh); no PR (the brief names none; API-V0-GATHER takes the branch); API-V0-D3-LEVERS/gate-8e56854ea.txt, absence.txt
## Resume
Done 2026-12-09 17:40 UTC. Next: API-V0-GATHER takes claude/api-v0-d3 at 8e56854ea.
## Result
1. **Merge** (*read*): `claude/release-v0` at `5e818c787` merged `--no-ff` into `claude/api-v0-d3` (`25f93a352`). Conflicts: `view.js` (the
   release's doc pointer kept, D3's `configOf` import kept); `viewer.js` (the release's data-flow file taken whole, D3's one change re-applied
   in `startOf`: `const { refuseWebCodecs, ...forDownloader } = options;`, `...forDownloader` spread in place of `...options`, so
   `levers.transport` reads the lab's pinned pair again); `docs/lines/client.md` (the release's text, D3 and this row added). `copyBuffer` and
   `pack` were already gone from the release (V0-SIMPLIFY-CLIENT); no use of either left in `client/` or `lab/`.
2. **Test** (*measured*): `client/viewer/viewer-names.test.mjs`, in the gate: `levers`, `options`, `headTransport` each bound once in
   `viewer.js` (const/let/var, destructuring, parameters, arrows, catch). `hooks` left out: `refuse(why, hooks)` takes it as a parameter on
   purpose, being called before `hooks` exists. Mutants, each killed: the shadow put back (`...levers`), `startOf` given an `options`
   parameter, `const headTransport` inside `startOf`. Limit: a source scan, not a parser; a binding built some other way (e.g. `with`, `eval`) is unseen.
3. **Gate** (*measured*, `PYTHON=<venv of ingest/requirements.txt> scripts/gate.sh`, this container, worktree at `8e56854ea`): every step green up
   to the decoders' docker rebuild, which failed on Docker Hub's rate limit (HTTP 429 pulling the pinned base image), not on the code;
   `client/decode` is byte-identical to `claude/release-v0` `5e818c787`, whose rebuild earlier reviews matched. The three absence checks
   after it run by hand, OK. Skipped by name, as the gate logs: dependency audit, ingest builds and stacks end to end, cross-codec arm and Firefox,
   web host check (no nginx), link profile namespace test, native painter.

For the owner, in plain words: the typed-configuration branch had a hidden name clash with the release: inside one function a local
variable called `levers` would have hidden the page's own `levers` (the lab's settings), so after merging, a lab run that pins a server would
have quietly followed a restarted one instead. The branch now carries the release, the local is named `forDownloader` (what it is: the options
handed to the downloader), and a new test fails if any inner part of the page re-declares one of the page's lab names. Nothing changes for a
normal visit. The branch is ready for the gather; nothing asked of you.
