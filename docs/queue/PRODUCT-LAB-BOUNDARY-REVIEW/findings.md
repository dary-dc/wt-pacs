# PRODUCT-LAB-BOUNDARY-REVIEW: findings

Reviewed: `claude/product-lab-boundary` e4c90544a (draft PR 598), `docs/paths-inventory.md` §Product and lab, against the
row's brief (`docs/queue-network-change-2026-12-20.md` §PRODUCT-LAB-BOUNDARY). 2026-12-21 22:50-23:30 UTC, by a session that
wrote none of it. Own sweep first ([`sweep.md`](sweep.md), pushed before the section was opened), then each B-row re-read in
the code. Not merged (the row's line: the owner reads it first).

**Verdict: no blocker.** Two majors to correct before the owner reads B1 and the gate check; the rest minor.

## Checks redone (measured, at e4c90544a, in this container)

* `scripts/check_lab_absent.sh`: `OK: no lab crate, source or module in the images or the default build`, exit 0.
* `server/scripts/check_telemetry_absent.sh`: `OK: no telemetry symbols, no lab controller and no lab lever in default build`, exit 0.
* `strings target/release/series-server` (the default build those checks made): `reply_repeated_initial`,
  `segmentation_offload=false`, `telemetry=absent` once each; none of `cubic-classify`, `force_pool_reads`,
  `advise_tile_names`, `cwnd_follows`, `fill_resumes`. Matches B5/B6's sentence.
* The dev image's server: `cargo check -p series-server --features "telemetry lab-levers lab-classify lab-frame-cache"`: exit 0.
* B15: `node` import of `lab/view-dk/order-compare.mjs` and `dk-exact.mjs` both fail `SyntaxError: The requested module
  '../../client/view/controller.js' does not provide an export named 'wantFrom'`; `units` is exported by
  `client/decode/av1-payload.js`, not `av1-frame.js`. Confirmed.
* B6: `patched/quinn-proto/build.rs` runs `scripts/patch_crate.sh quinn-proto`, whose list is
  `WHAT="probe-every-space reply-repeated-initial"`: the patch is in every build. Confirmed.
* B13: `deploy/agent.py:14-15` `sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lab" / "host"))`,
  `from runner import COMMIT, JOB_ID, …`. Confirmed.
* History: this review unshallowed the clone (8 848 commits to f88d52c96, against the row's 1 156), so the row's "no
  evidence in this clone" was re-searched over the whole history (m1).

## The second search (the brief's *Checked by*)

My sweep (S1-S15, other words: `grep 'lab/'`, `[features]`/`cfg(feature`, Cargo `path =` both ways, JS/Python imports)
re-found B1-B4, B6, B8, B9, B11, B12, B14, B15, B16, B5's two tuning fields and B7's gate step. It **missed B10 and B13**:
B13 because `deploy/agent.py` builds the path as `"lab" / "host"` and never writes `lab/` (see M2). Every row of mine is in
the section but S15 (m4).

## Findings

**M1 (major) — B1's evidence names the wrong commit.** B1: "V0-SIMPLIFY-SERVER (merged `a7a6e2d02`, 12-09) rewrote
`lab/server-telemetry/src/path.rs`'s sampler to `sample(&ConnectionStats, closed)`". Measured: `git diff a7a6e2d02^1
a7a6e2d02 -- lab/server-telemetry` is empty; `git log -G'fn sample\(' -- lab/server-telemetry/src/path.rs` gives
`d8c177f07` (2026-12-09 03:42 UTC) "lab host: the servers' path rows per session (sent bytes, a wall clock, a closing
row), deploy.sh stats and path-stats.sh", which edits `path.rs` and `server/src/transport/server.rs` together and is in
both parents of `a7a6e2d02`. So the release side of today's clash is a lab-host measurement change, not a product
simplification: both sides were lab instruments for lab runs, each editing the server's call and the lab crate. The
mechanism B1 names (one change edits the server and the lab crate) holds; "a product change … is an edit of a lab file"
and the commit do not. Fix: replace the commit and the sentence; B1's *against* ("the clash would have happened at the
new path too") gains weight and should say so.

**M2 (major) — the proposed gate check would not hold B13's crossing.** §Could the gate hold it: "no file outside `lab/`,
`docs/`, the gate and CI naming a `lab/` path". `deploy/agent.py` names no `lab/` string (`… / "lab" / "host"`), so the
grep passes on it today; the same holds for any `os.path.join(..., "lab", ...)`. This review's own sweep missed B13 for
exactly that reason. Fix: say the grep holds only literal paths, and either add `"lab"` as a path component
(`/ "lab"`, `"lab",`) to the pattern or name B13's class as unheld.

**m1 — "no evidence of a break" is now found for two rows**, with the full history:
B7: `2a36c526e` (2026-10-26, "Serve many series under --root…") re-ported `lab/disk-access-bench/arms/ring-no-coop.patch`
(22 lines) inside a product change: the cost B7 names, observed once. B6: `3828400d4` (2026-12-06, "quinn-proto 0.11.18 ->
0.11.19, both patches moved unchanged (RUSTSEC-2026-0523, -0524)"): the patch rode a security upgrade, unchanged that
time. B2, B12, B13: none found in the full history either (searched: `git log` on `lab/cc-classify`, `lab/av1/size.py`,
`lab/av1/tools/ingest_coded.py`, `lab/host/runner.py`, `deploy/agent.py`). The Limits' "1 156 commits" should go.

**m2 — B7's count.** "14 files in `lab/disk-access-bench/arms`, `lab/view-dk/opening`, `lab/ranked-deep-cause`,
`lab/read-ahead`": those four hold 8 patches. `lab/` holds 14 in all; 9 patch product source (those 8 and
`lab/decode-bench/copy/wrapper.patch` → `client/decode/wasm/openjph/htj2k_decoder.cpp`, which B7 omits); 5 patch
external coders (`lab/av1/…`).

**m3 — two quotes not verbatim.** B3 quotes "the port is a proposal" (`adr/disk-access.md` §13): not in the file; §13's
words are "**B1 goes to the owner as a proposal**". B4 quotes "until phase 2's window": the file says "σ_min waits for
phase 2's window" (`av1/noise-point.md` 924, `lines/codecs.md` 60).

**m4 — a lab-read product interface with no row.** `server/src/transport/banner.rs` is "the start-up banner: `key=value`
lines on stdout that the harnesses and `lab/` scripts read", and `main.rs`'s test `every_transport_flag_the_lab_passes_parses`
holds the lab's flag names in the product. A banner key rename breaks lab readers no gate step runs (B15's class). One line
in B8 or B15 would cover it.

**n1** B5 lists `FrameStore::with_index` as lab-only state; `FrameStore::open` calls it (`frame_store.rs:48`). **n2** B2
"5 `cfg` sites": 6 in `server/src` (`main.rs` 2, `tuning.rs` 4). **n3** B11's "named by 119 files" / "77": `git grep -l`
gives 194 and 99 (docs included); state the method.

## Not checked

The four *Found on the way* items: two read and true (`transport/design.md:50` names `cubic-restart` "the default
controller"; `client/README.md:558` "a lab setting, off by default"), two not read. The proposals' cost counts beyond
B7 and B11. The full gate (documents only; nothing built from the branch but the checks above).

## Fixtures and limits

No fixture; nothing timed. One tree (e4c90544a, server and client identical to f88d52c96: the PR changes two docs). Text
search and the existing checks; a crossing through a computed name is found only where a caller names it (M2 is one).
