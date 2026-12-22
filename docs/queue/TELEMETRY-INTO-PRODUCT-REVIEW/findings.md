# TELEMETRY-INTO-PRODUCT-REVIEW: findings

Blind review of `claude/telemetry-into-product` `401704b4d` (draft PR 604 into `claude/release-v0`) against
TELEMETRY-INTO-PRODUCT's brief (`docs/queue-measure-2026-12-22.md`) and §Reviews. The reviewer wrote none of the work.
2026-12-22, a cloud container (4 cores; no WASM toolchain, no container daemon). Not merged, as the row says.

**Verdict: no blocker. ready to merge: claude/telemetry-into-product, 401704b4d.** Three minors, two nits, none owed before the merge.

## Checked (measured, here)

* **Base**: the release's tip `aa8e4958e` is an ancestor; `5dc5d85cc` merges `claude/migration-docs-review` `45954012a` as the brief says.
  Merges into the current `claude/release-v0` with no conflict (`git merge-tree`); into `claude/lab-tools` and
  `claude/product-lab-boundary` with line-doc conflicts only, and no merged tree has a lab tool naming the old paths or reading `remote`.
* **(1)(2) Moves**: both crates/dirs by rename (`git diff -M`: `path.rs` 74% similar, the rest 98-100%); workspace member,
  `lab/Cargo.toml` exclude, Containerfile (`COPY server` now carries it), both ignore files (still equal), `.gitignore`, gate.sh.
  The web image serves `deploy/web-files.sh`'s explicit list only, so `client/telemetry/` enters the bundles stage but is never served.
* **Off by default**: `cargo test -p series-server` 180 passed; `--features telemetry` 186 passed; `cargo test -p server-telemetry`
  33 passed; server absence check `OK` (release build); `cargo check --locked` of the dev image's feature set
  (`telemetry lab-levers lab-classify lab-frame-cache`) green, its one warning (`uring_reader.rs`, deprecated `with_interest`) also at `5dc5d85cc`.
* **Client**: `client/telemetry/build.sh`, `test/run.mjs`, `test/session.mjs` pass; both `tsc` projects type-check. The absence check's
  bundle half rerun by hand: the three product bundles clean; a bundle importing `client/telemetry/attribution.ts` hits the pattern
  (`client/telemetry/`, `StreamAttributor`). Its WASM half not run (no toolchain here); CI's gate ran it.
* **(3) No client address**: mutants on `path.rs`, each killed by `cargo test -p server-telemetry`: a `remote` field written raw;
  no `to_canonical`; every address number 0; numbers from 1; family read from the socket address (mapped counted as 6).
  `handover.py`: comparing the number only, killed. `handover_test.py` 18 passed.
* **Old rows**: `handover.py summary` on `rows/dry-2026-12-07` and `rows/dry-2026-12-07-fix` is byte-identical at `5dc5d85cc` and `401704b4d`.
* **(4) Paths**: `git grep 'lab/(server|client)-telemetry'` outside `docs/` finds nothing; in `docs/`, only dated history, each annotated.
* **(5)** `docs/adr/telemetry-server-pipeline.md` §Read as product code lists each output, its users and a proposal; nothing removed.
* `scripts/comment_budget.sh`: ok. CI on `401704b4d`: gate and deploy success. The dev image's build is owed at the merge (`image.yml` runs on the release only), as the row said.

## Minors

* **m1 — the address table grows for the life of the process** (`server/telemetry/src/path.rs`, `ADDRESSES`). One entry per distinct
  client address, never evicted, and it holds the addresses in memory. *Theory:* a few tens of bytes an entry, so it matters only
  for a long-lived process with path telemetry on and very many distinct clients. Now that the crate is product code, say so in the
  ADR's §Turning it on, or cap it; not measured.
* **m2 — the old-row branch of `handover.py`'s `client()` has no test.** Deleting the `"remote"` branch leaves `handover_test.py`
  green (mutant survives). The behaviour holds by the rerun above; a test with one `remote`-shaped row would pin it.
* **m3 — `client/telemetry/` climbs out of `client/` and back in**: `../../client/transport/ts/...` (and `../../../client/...` in
  `test/`, `build.sh`, gate.sh's `../../../client/telemetry`) where `../transport/ts/...` resolves the same; ten sites, left from the move.

## Nits

* n1 — `client_family` is a function of `client_address` (a number is one canonical address); the mutant dropping it from
  `handover.py`'s comparison is equivalent. Kept because the brief asks for it.
* n2 — `lab/host/h3.py` on `claude/lab-tools` numbers addresses as `remote-N` from 1; the path rows number from 0 as `client_address`.
  Two names for one idea once both are in the release (`CLAUDE.md` §Names); worth one glossary line.

## Fixtures and limits

Unit fixtures only: documentation-range addresses (198.51.100.0/24, 192.0.2.0/24, 2001:db8::/32) and loopback; the two dry-run row
sets in the repository. No device, no network, no image built. Times not measured.
