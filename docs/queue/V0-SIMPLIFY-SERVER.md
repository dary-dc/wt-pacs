state: done
started: 2026-12-09 08:16 UTC
heartbeat: 2026-12-09 08:43 UTC
by: dUx8BUJM
outputs: claude/v0-simplify-server at edb069901 (from claude/release-v0 621caeaa5); no PR, not merged (the row's output)

## Resume

Done. Commits: S2 aacc0f1be, S3 bbc9f0071, line doc edb069901 (docs/lines/transport.md).

## Result

Done 2026-12-09 08:43 UTC. Two commits on `claude/v0-simplify-server`, one per item of `V0-SIMPLIFY-SEARCH-SERVER.md`:
* S2 `aacc0f1be`: the WebSocket's `refused` flag and its `Err(_) if refused` arm gone (websocket.rs, -7 +2). Capability
  check `a_page_from_another_origin_is_refused_on_both_wires` passes (403 and 101 unchanged). **Measured** (debug build, curl
  with a refused Origin on loopback, the smoke series, one dial at the parent and one at the child): the parent logs one WARN
  (the refusal), the child two (the refusal, then "WebSocket session ended ... HTTP error: 403 Forbidden"). `docs/WIRE.md`'s
  line "the server logs one WARN for each" (measured 12-06) corrected in place with this.
* S3 `bbc9f0071`: `server/dev-server.py` keeps visit reports of schema 2 only; its test renamed
  (`test_visit_reports_of_schema_2_kept_and_no_other`), the other visit test's bodies moved to schema 2. Mutants `[12]` and
  `\d` in the filter each fail the test. The deploy's nginx filter still keeps 1 and 2 (outside this row; the deploy's call):
  the dev server no longer matches it there, said in the test's doc line.
Gate: `scripts/gate.sh` whole on `edb069901` with `PYTHON=.venv/bin/python`: 62 steps green up to the decoders' rebuild,
which failed only for no docker daemon in this container (the binary present, no socket); S2 and S3 touch no decoder, and the
committed builds were checked against their manifests in the gate's first step. The three absence checks after it run by hand:
all OK. Skipped by name: the dependency audit, ingest-build steps (no `ingest/tools.sh` build), stacks end to end (fixtures not
fetched), the cross-codec arm and Firefox, the namespace test (no root netem), the native painter and window checks (no
lavapipe), the web host's check (no nginx). A first gate run failed on no `xxhash` (the venv not made): environment, re-run.
Fixtures: the gate's own; the smoke series for the log check; one cloud container. Nothing timed: neither change is on a
served path's work (*theory*: S2 changes only what a refused upgrade returns; S3 only the dev server's filter).

For the owner, in plain words: two small deletions on the server side. First, when a page from a site that is not allowed
tries the WebSocket, the server already refuses it with 403; a flag existed only so the log would say so once instead of twice.
The flag is gone, so the log now has two warning lines for each such page (the refusal, and the session ending with the 403);
the page sees exactly what it saw before. I measured both lines before and after and corrected the one place in the docs that
said "one". Second, the development web server (not the deployed one) accepted visit reports in an older format (schema 1) for
pages loaded before the format changed; on a developer's machine a reload ends that, so it now keeps only the current format.
The deployed nginx still accepts both, which is the deploy's choice to make. Nothing for you to decide; its review is next.
