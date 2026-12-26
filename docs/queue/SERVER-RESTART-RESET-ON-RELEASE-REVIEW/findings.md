# SERVER-RESTART-RESET-ON-RELEASE-REVIEW: findings on PR 991 (`claude/server-restart-reset`, `04b52f4dd`)

Blind review, 2026-12-26. Base `claude/release-v0` `2c2fc1849` (the branch sits on its tip).

## Blockers

* **B1, CI `gate (lab)` red** (run 51949815080, job 160619196281): `cd lab && cargo test --locked ...` stops with
  "cannot update the lock file .../lab/Cargo.lock because --locked was passed". `server/Cargo.toml` gained `ring`;
  the root `Cargo.lock` has the edge, `lab/Cargo.lock` does not. Reproduced here: `cargo metadata --locked` fails on the
  branch's `lab/`, passes on the base's; unlocked, it adds the single line `"ring",` under `series-server`.
* **B2, CI `gate (product)` red** (job 160619196378): `scripts/check_links.py`: "LINK
  docs/transport/evidence/server-restart.md:18: ConnectionIdGenerator::validate -> missing". The verbatim rustdoc
  quote's `[`validate`](ConnectionIdGenerator::validate)` is read as a relative link.

The PR's report that CI did not run is wrong: CI ran on the draft PR and its `gate-passed` is a failure.

## Minor

* **m1.** The page says the restarted server was "up 5–10 ms after it in every visit"; the rows' `upMs` are 6–10.

## Checked and found as claimed

* Nothing of the app branch came along: `endpoint_config_from` is byte-identical to `adeaf2ea9`'s; the only other code
  change is the native client's test module (`certify`, `config`, the restart test); `ring` was already in the tree
  (via rustls), the lock gains an edge only.
* The restart test passes here (`cargo test -p native-client a_restarted_server_resets`). Mutant 1, `build_endpoint`
  back to `EndpointConfig::default()`: fails, "the held session outlived the restart by 5.0015s". Mutant 2, the reset
  key alone per process (CID key still derived): fails the same way, 5.0018 s. `cargo test -p series-server -p
  native-client` green (194 + 18 + smaller suites); comment budget ok; fmt clean.
* Protocol commit `7e4d6690f` at 12:34:48 UTC; the first counted kill at 12:35:54 UTC (from `rows.jsonl`'s `killed`).
* The visit order is `shuffled(..., 26)` of `page.mjs` with arms `keyed, per-process` and states `fill, rest`,
  reproduced exactly.
* Every end recomputed from `rows.jsonl`, matching the page: rest step keyed 423/428/525, per-process 3473/3475/3486;
  fill whole keyed 2546/2972/5826 (median 2972), per-process 5920/6032/10479 (median 6032), medians 3060 ms apart;
  closes keyed rest 1012–1013, fill 27/55/3006 (`Received stateless reset.`), per-process 6015 and 5022–5036; resets
  1 each keyed, 0 per-process; invalid CID 8–9 rest, 44–73 fill; 24 of 24 in all 12 visits. A spot check of
  `12-fill-keyed-r2`: `status.jsonl` "received 24" at 5824 ms, `closes.json` reset at 3006 ms.
* The claim stays in its fixtures (headless Chromium, loopback, one container, behaviour and order); the per-process
  arm is the release as it is. The simpler form: none found; the fix is one function and adds no setting.

Not run here: `scripts/gate.sh` stops at its prerequisites (no `wasm32` target in this container, nothing installed).
