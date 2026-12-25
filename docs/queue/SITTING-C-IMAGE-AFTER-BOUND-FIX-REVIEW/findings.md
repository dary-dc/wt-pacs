# SITTING-C-IMAGE-AFTER-BOUND-FIX-REVIEW: findings (2026-12-25)

Blind review of ledger `11c73cbf6` (page) and `6804fc4e4` (line doc), written by another session. Checked from a cloud
container (not the lab host, no phone, no docker daemon).

## Checks (measured unless marked)

1. **The image's commit holds PR 803.** PR 803: merged, base `claude/release-v0`, merge `3165cea92`, head `5d1453d3a`.
   `git merge-base --is-ancestor 3165cea92 9c7399ff8`: yes (and `5d1453d3a`: yes); against B5's `0e3174c89`: no.
   `9c7399ff8` is on `claude/release-v0`. `server/src/transport/loss_bound.rs` is unchanged from `3165cea92` to `9c7399ff8`.
2. **The checksum matches the run.** Run 51819942493: `image.yml`, event push, `claude/release-v0`, head
   `9c7399ff8cb266d24881b6a4f29b3b06b59ee5c2`, success; jobs image amd64, image arm64, server-tests-arm64, manifest all success.
   The dev build step (`SERVER_FEATURES="telemetry lab-levers lab-classify lab-frame-cache" WEB_SET=dev`) writes
   `788c1798…` (amd64) and `21c0d359…` (arm64), each the server's (`naming to docker.io/library/wt-pacs-server`). The
   manifest job pushes `sha256:a1a907dd…` to `…-dev`. An anonymous registry pull of `…9c7399ff8…-dev` returns bytes whose
   SHA-256 is `a1a907dd92e3a5d68e4974d3c73a7f2e6456a2f9bf7220246380c55dfadab6b2`; its amd64 and arm64 manifests name
   configs `788c1798…3de` and `21c0d359…0f0`, as B13's line says.
3. **The binary.** The amd64 layer `bf4c0a1c…` (digest recomputed) holds `series-server`, SHA-256 `83ac21f7…850a` as the
   page says; `--help` lists `cubic`, `bbr`, `cubic-restart`, `bbr-bound`, `cubic-classify`; it carries
   `WTPACS_LOSS_TRACE` and the three `WTPACS_PATH_TELEMETRY*` names `upc` sets. arm64 not run (as the page says).
   `deploy/server-start.sh` writes `/run/wt-pacs/dev-transport.json` the same way at both commits.
4. **Nothing else of §Sitting C changed.** The diff of `11c73cbf6` touches: §Builds (B5's line, new B13 and its check),
   §Sitting C's "one image (B13; *was* B5 …)", "`$img` is B13" and the two lines that set and check `$img`; the sheet's
   §C *Ready when*. The cell, its arms (`upc 4434 bbr; upc 4435 cubic-restart; upc 4436 bbr-bound`), seeds, warm-ups,
   predictions and rule are untouched. No later commit changed either page.
5. **Sittings 2–4 keep B5** (derived from the code): their servers start with `--congestion bbr`
   (`PHONE-SITTING-PLAN/page.md`); at `0e3174c89` `LossBoundConfig` is built only for `Congestion::BbrBound`
   (`tuning.rs:39`), and PR 803 touches `loss_bound.rs` alone among server files. Holds.

## Minor

* **m1 (theory, not checked here).** The host's check `docker image inspect -f '{{.Id}}' $img` "equals its image id for the
  host's arch, else stop". Under Docker's containerd image store ("the default storage backend for Docker Engine 29.0 and
  later on fresh installations", docs.docker.com/engine/storage/containerd, read 2026-12-25) the image ID may be the
  index's digest (`a1a907dd…`), not the platform config (not sourced; no daemon run here). Then the check stops a good
  image. It fails safe, before any counted run. A form that holds in either store: also accept `a1a907dd…`, or read
  `{{index .RepoDigests 0}}`. For the row that gathers minors; no fix row (nothing wrong is measured either way).

## Verdict

No blocker. Ready: `claude/work-ledger` `11c73cbf6` and `6804fc4e4`, already on the ledger; no branch, nothing to merge.
