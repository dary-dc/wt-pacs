# ONE-SERVER-PAIR-REVIEW: findings (2026-12-24)

Blind review (§Reviews) of PR 811, `claude/one-server-pair` `e9e576fbf` (merge base and `claude/release-v0` tip `8d8f81d40`),
against ONE-SERVER-PAIR's brief and `claude/simplify-search-1224:docs/proposals/next-simplifications.md` §3 item 3 form (a)
with `SIMPLIFY-SEARCH-12-24-FIX-REVIEW/findings.md` n1–n3. The reviewer wrote none of the work.

**Verdict: no blocker. Ready to merge: `claude/one-server-pair`, `e9e576fbf`** once M1's trim lands (the gate's line-doc step).

## What was checked, and how

* **The diff, 30 files, +142/−256 (read).** Every removal the page lists is there: the `exact` service, `exact-transport`
  volume, `pair` profile, web's `EXACT_*` and `exact-wt` mount, the `compose.host.yml` block, the entrypoint's check and
  defaults, the template's two exact locations, `deploy.sh`'s `pair` mode with `--remove-orphans` on its `up`. Nothing is
  added to the product. `server-start.sh` is untouched (the brief's "left out"). The files beyond the page's list
  (`compose.stats.yml`, `arms.py`, `path-stats.sh`, `server_start_test.sh`, `ceiling.sh`, `h3.py`) are each a reader of the
  removed service, so inside the brief. `git grep` for `EXACT_SERIES`, `EXACT_WT`, `exact-wt`, `profile pair`,
  `service=exact`, `exact.jsonl` outside history and dev-server's `--exact-*`: empty (run). The page's `deploy/BY-HAND.md`,
  `deploy/NEW-MACHINE.md` and `docs/design/deploy-from-zero*` do not exist on this tree (read), so nothing was owed there.
* **The claims rerun here (run):** `compose_test.py` (2 OK, `docker compose config` needs no daemon), `runner_test.py`,
  `arms_test.py`, `ceiling_test.py`, `h3_test.py`, `server_start_test.sh`, `entrypoint_test.sh`, `comment_budget.sh` ok.
  `series-root.sh` on the check's own `SEVERAL` tree writes `us_cine_smoke/` and `us_cine_smoke-oq/` with their
  `metadata.json` and `dev-transport.json`; `dev-server.py` as the check starts it answers 200 on both ids' two paths and
  404 on `/series/nope/metadata` (run).
* **CI (run, GitHub's runner):** `e9e576fbf` pushed as `claude/release-one-server-pair` (gate.yml runs on `claude/release-*`),
  run 51521301953: `deploy` green, its `check_equivalence.sh` against the built web image "equivalent on 21 paths, 26
  hidden", `/series/us_cine_smoke-oq/metadata` and `/wt/us_cine_smoke-oq/dev-transport.json` ok, "CSP, connecting to the one
  server" on `/` and the downloader; `gate (lab)` and `gate (native)` green; `gate (product)` red at the line-doc step (M1),
  so its later steps did not run on CI. Locally the gate stops at prerequisites (no WASM client build in this container).
* **Mutants redone, each seen failing:** `exact` back in `compose.yml` (compose_test: 2 failures); `compose.host.yml`'s
  `exact` block back (compose_test: error); `deploy.sh`'s `--remove-orphans` dropped, and more than one word after a mode
  (runner_test); `path-stats.sh` exiting 1 when no server runs, or filtering `service=exact` (runner_test); the
  template's `/wt/<id>/` location removed: commit `5cc5339b4` on `claude/release-one-server-pair-mutant`, run
  51522992186's `deploy` job: three `DIFF` on `/wt/<id>/dev-transport.json`, "NOT equivalent", exit 1 (run on CI).
* **The simpler form looked for:** none simpler than (a) that keeps a pair served; dropping `server-start.sh`'s single-series
  branch is a separate question the page lists.

## Findings

* **M1. `docs/lines/release.md` is 12 905 bytes, over the gate's 12 288** (run: CI run 51521301953, `gate (product)`; and
  `wc -c` here). `claude/release-v0`'s own copy is 12 280, so this branch's §In flight entry (+625 bytes) pushes it over.
  By this file's rule a line doc over its size is a minor for the gathering row, not a fix row; but the merged tree's gate
  is red until the line doc is trimmed by about 620 bytes, and CI did not run the product part's later steps.
* **m1. One surviving mutant in `runner_test.py`.** The refusal is tested only as `deploy.sh <commit> pair a b`, which
  fails on its word count; putting `pair` back into the mode regex alone (`deploy.sh <commit> pair` then runs a `host`
  deploy) passes every test (run). Adding `["pair"]` to the refused word lists (line 396) kills it.
* **m2. R5's nginx arm not run.** n1's change to `lab/proposals/r5_cells.mjs` (the exact's two files into
  `${T}/wt/<exact id>/`, found by the template's `EVERY_SERIES` locations) is right by reading (derived): `exactId` comes from
  the metadata, the `/srv/wt-pacs/wt/` replacement runs before the general one, `WT_ORIGINS` keeps 5434. Not run: no nginx
  and no R5 fixtures in this container. Against an older `TIP` whose template still has the exact locations, `${EXACT_SERIES}`
  stays literal; nginx reads `${…}` inside a token, so that location matches nothing and the regex ones serve (derived).
  Owed: the next R5 run's nginx arm, behaviour only.
* **n1. `deploy/README.md` "viewer loads (21 …)"** counts the two expected-404 entries of `PATHS` (`/nope-404`,
  `/series/nope/metadata-404`); the viewer loads 19 (read). The old "13 … 22" was already stale against 19 and 28.
* **n2. `arms_test.py:99` checks the `up`'s services as a subset,** so an extra service in it survives (run); real compose
  would refuse an unknown service, so this is a nit.

No fix row appended: M1 is the line-doc-size minor this file gathers, m1 and m2 are a one-line test and an owed run.
