# PHONE-SITTING-PLAN-FIX-2-REVIEW: findings

Blind review, 2026-12-22, of PHONE-SITTING-PLAN-FIX-2: `docs/queue/PHONE-SITTING-PLAN/page.md` from ledger `f1a6045ee` to
`0b47cdb92`, and `claude/phone-sitting-builds` `7c0c06083` (the new workflow) and `ce0d855ac` (the line doc), against
`docs/queue/PHONE-SITTING-PLAN-FIX-REVIEW/findings.md` and §Reviews of `docs/queue-measure-2026-12-22.md`. The reviewer
wrote none of the work. Nothing ran on a phone, on the lab host or under docker. Labels: *read* (the cited code or doc at
the cited commit), *measured* (run here), *derived*, *theory*.

## Verdict

**No blocker. B1 is closed, m1, m2 and n1 are closed as worded, and nothing outside the findings changed.** Nothing to
merge: the page is on `claude/work-ledger` at `0b47cdb92`, and the builds branch has no PR and is not bound for `main`. Ready
as they stand: ledger `0b47cdb92`, `claude/phone-sitting-builds` `ce0d855ac`. Four nits below, none blocking, no fix row.

## B1, closed

* **The server is P1's** (*measured*): `lab/server-telemetry/src/path.rs` has `pub remote: String` at `0e3174c89` (line 39)
  and no `remote` at `aa8e4958e`. P1's tree, made here with `git merge-tree` (`0e3174c89` + `5b917b0dc` + `ecd39bce5`,
  tree `34a170010`), differs from `0e3174c89` in no file under `server/`, `lab/server-telemetry/`, `deploy/` or any Cargo
  file. So the page's "P1's server is `0e3174c89`'s" holds.
* **The workflow keeps this file's CI rules** (*read*, `7c0c06083`): a new file only; `on: push` to
  `claude/phone-sitting-builds` only; `permissions: contents: read`; no secret; no registry push; checkout and
  upload-artifact pinned to the same commits as `phone-sitting-builds.yml`. It checks out `SERVER_COMMIT` `0e3174c89`,
  greps `pub remote`, builds with `image.yml` line 57's `SERVER_FEATURES`, which `deploy/compose.yml`'s `x-build` passes as a
  build argument to `deploy/Containerfile` line 47's `cargo build`. It then tags `wt-pacs-server:<commit>-dev` and saves it.
* **Run 50968218403** (*measured*, `gh api`): `push` on `claude/phone-sitting-builds` at `7c0c06083`, `success`, both jobs
  green. Both artifacts were downloaded here: `sha256sum -c` passes, and the SHA-256s and image ids in `build.txt` equal
  the page's table. In each tar, `manifest.json`'s `RepoTags` is the page's `img=` tag and its `Config` is the page's image
  id, so `docker load` gives the tag that `up` runs.
* **The binaries** (*measured*): the amd64 `series-server` from its layer lists `--raw-quic` in `--help`. Its JSON field
  names run `current_mtu`, `remote`, `schema`, as `PathSample` does at `0e3174c89`. It carries `WTPACS_PATH_TELEMETRY_MS`,
  `WTPACS_LOSS_TRACE` and `WTPACS_PATH_TELEMETRY_PATH`. The arm64 one is `ELF 64-bit … ARM aarch64` and carries the same
  `remote` field run (not executed).
* **`server.rs:63-65`** at `0e3174c89` is the `--raw-quic` flag (*read*), so the "Why this order" bullet's new commit cites
  the right lines.
* **The sentence is corrected**: "adds only server tests" is gone. The page now names `9d1c98fe4`, `29ed6b663` and
  `c6766faef` and says why `aa8e4958e-dev` is ruled out. It gives the reason option (a) was not taken, which the brief allows.

## Minors, closed as worded

* **m1**: `$SW` now excludes `--net-log`, and C2, C5 (both runs), C7 and C9 each name their own under `$OUT/checks/`.
  No other `$SW` use remains.
* **m2**: C7 adds `--pace 937` and says why. The default `--pace 0` is at `switches.py` line 316 in P1's tree (and in
  `5b917b0dc`; line 255 at `0e3174c89`), and step 1's `--pace 937` comes after `--adb "$ADB"`, so `$SW` indeed carries none.
* **n1**: `up` loops on `docker exec srv-4434 test -s …` and then reads the file. The image's base is `debian:bookworm-slim`
  (`Containerfile` line 50), which has `test`.
* **Nothing else changed**: each hunk of the diff maps to B1 (the header line, P5, the Builds server table, the commit in
  "Why this order", the server paragraph and its commands), m1, m2 or n1. No host name, address or serial is in the page.

## Nits (none blocks; for the sitting's operator)

* **n2.** The new `scp … "$LAB_SSH:sitting/"` comes before the host's `mkdir -p ~/sitting`. On a fresh host, scp with
  several sources refuses a missing target directory (*theory*, not tried). It fails loudly. Create the directory first.
* **n3.** "`<arch>` the host's, by `uname -m`": `uname -m` prints `x86_64` or `aarch64`, while the artifacts are named
  `amd64` and `arm64`. The operator maps one to the other.
* **n4.** `up`'s `until` loop has no bound. If the container exits at start, `docker exec` fails each second for ever.
  A bound such as 30 tries, or a `docker ps -q -f name=srv-4434` check, would stop it.
* **n5** (outside m1's wording, from before this fix): step 2's warm-up is "the same command" as step 1, so it keeps step 1's
  `--net-log $OUT/phone-net.jsonl`. Its net rows are appended to the reading cell's net log. The fill command after it
  writes there too, so the net log is shared by step 1, the warm-up and step 2 alike. That is consistent, but it is not
  "a check's rows are not counted".

A later push to the builds branch (`ce0d855ac`, the line doc) ran both workflows again (runs 50968764249 and 50968764268,
green). The page pins runs 50958338669 and 50968218403, so those later artifacts are not the sitting's.
