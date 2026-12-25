# LEFTOVERS-CENSUS-FIX-REVIEW: findings

Blind review (`by: 1Bt82xw2`; the census `YbS8hxh8`, its review `EjgYCXqV`, the fix `JoGZJnA7`), 2026-12-25 02:45–03:15 UTC,
of `claude/leftovers-census` `f012a120e..a21eba31c` (draft PR 851: `docs/lab-only-in-the-product.md`, `docs/lines/native.md`)
and the queue file's SIMPLIFY-NOW steps 4–5 at `abbbaaaec`, against `docs/queue/LEFTOVERS-CENSUS-REVIEW/findings.md`, the code
at `2b7610d05` (still `claude/release-v0`'s tip) and the branches as fetched 02:58 UTC. Nothing run but searches.

**No blocker.** Every finding closed as asked; nothing else in the two files changed (each hunk is one of B1, B2, M1, m1–m3).

## Each finding

* **B1 closed.** §1's new row: `decode.rs:24,42–44` (`av1_threads(0)` in a `Once`), `decode.cpp:24,29,36`, `main.rs:209`,
  `window.rs:402` (`min(3, cores)` decoders), `scripts/gate.sh:449–451`, `lab/compose-app/core/decoders.sh:72`: each line read
  at `2b7610d05` and says what the row says. The compose app never calls `av1_threads` (no hit under `lab/compose-app`). "Nothing
  measured natively" holds: `dav1d_threads` appears only in `main.rs` in the whole tree; no dav1d thread timing in `docs/native`
  or `docs/client/evidence/native-*` (the hits are the pipeline's decoder threads and the WebAssembly `simd-mt` probes, as the
  page says). The quote holds at `include/dav1d/dav1d.h` line 79, tag 1.5.1, read 2026-12-25: "int n_threads; ///< number of
  threads (0 = number of logical cores in host system, default 0)". §1's opener, §3 and the plain words are corrected in place
  and dated. The verdict (set 1 when the crate is taken up, or a native measurement first) is labelled theory where it is.
* **B2 closed.** `--advise-tile-names` is **keep while PR 648's run is owed**; SIMPLIFY-NOW step 4 no longer lists it nor
  `tile_advice_ab.py`. PR 648 open, draft, into `claude/release-v0`; PRs 678 and 705 stacked on it; `run.sh:40` (52 on the two)
  reread. The plain words say "two switches can go; a third stays".
* **M1 closed.** Form (a), two one-line glues over one module by `import()`, is a valid shape: the glue is a `new Function` body
  (`wasm-glue.js:9`), where a dynamic `import()` is allowed, and an absolute path resolves against the worker's base (theory, not
  run, as the page says); (b) the fallback and (c) `d.dir` not recommended are stated. The removal runs `dispatch-rig.ts:775,778`.
* **m1–m3 closed.** The lever lists match `git grep` at `2b7610d05` (below, m3, for two ranges); the fill's "three decoder
  workers on 3 cores"; the branch counts dated.

## Searches rerun (02:58 UTC, 232 branches not in `claude/release-v0` with a non-merge commit since 2026-12-10)

`advise-tile-names` under `lab scripts .github`: `tile_advice_ab.py` on 217, its README and `rows-tileadvice.jsonl` (the closed
bench, no runner), `lab/disk-readers/run.sh` on 3 (`claude/disk-readers`, `claude/disk-fills-first`, `claude/fill-one-buffer`),
`scripts/settings-owners.txt` on 1. `av1_threads|n_threads` under `client ingest lab`: only `dav1d_wrap.c`, `decode.rs`, `decode.cpp`,
`dav1d_wrap_op.c`, no new caller. The fix's 235 and 220 are 3 more than now: branches merged or pruned since 02:22.

## Minors (none blocks; one gathering row at the end per §Rules of this file)

* **m1. `docs/lines/native.md` is over its size.** 12 436 bytes at `a21eba31c` (12 130 at `f012a120e`, 11 830 on
  `claude/release-v0`), the gate's limit 12 288 (`scripts/gate.sh:94–95`); the branch holds `claude/release-v0`, so the merged
  tree is the branch and the step fails on it. The fix's rule (§Rules: the scratch-merge size step before a row ends) was not run.
  Trim ≥ 148 bytes before PR 851 merges; no CI ran on PR 851 (no check runs on `a21eba31c`).
* **m2. The header's tag.** The page cites dav1d.h at 1.5.1; the build pins 1.5.4 (`ingest/tools.sh:13`). The same line 79 reads
  the same at 1.5.4 (read 2026-12-25): cite the pinned tag.
* **m3. Two test ranges give their first lines.** The `fill_resumes` tests run `planner.rs:419–480`, not 419–469; the server's
  test `server.rs:3091–~3125`. A removal reads each test whole.
* **m4. A found owner line with no action.** `claude/code-the-product-runs:scripts/settings-owners.txt:8` names SIMPLIFY-NOW as
  `--advise-tile-names`'s owner; it is now the disk readers' owed run. Action: one clause added to CODE-THE-PRODUCT-RUNS-REVIEW's
  brief (not yet taken) in this commit.

## Fixtures and limits

No fixture, no run, nothing built. Code at `2b7610d05`; branches as fetched 2026-12-25 02:58 UTC; dav1d.h from
code.videolan.org at tags 1.5.1 and 1.5.4. `scripts/check_links.py` on `a21eba31c`: 3 unresolved, all predating.

Not merged (the brief). Ready to merge after m1's trim: `claude/leftovers-census`, `a21eba31c` plus that trim.
