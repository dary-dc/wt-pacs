# PHONE-SITTING-PLAN-FIX-REVIEW: findings

Blind review, 2026-12-22, of PHONE-SITTING-PLAN-FIX: `docs/queue/PHONE-SITTING-PLAN/page.md` from ledger `1a0dcdd4c` to
`f1a6045ee`, against `docs/queue/PHONE-SITTING-PLAN-REVIEW/findings.md` and §Reviews of `docs/queue-measure-2026-12-22.md`.
The reviewer wrote none of the work. Nothing ran on a phone, on the lab host or under docker. Labels: *read* (the cited
code or doc at the cited commit), *measured* (run here), *derived*, *theory*.

## Verdict

**One blocker (B1 not closed); not ready.** B2 is closed, m1–m6 and n1 are closed as worded, and nothing outside the
findings changed. Fix rows PHONE-SITTING-PLAN-FIX-2 and its review are appended.

## Checked and holding

* **The image exists as named** (*measured*, `gh api`): image run 50850980886 is `push` on `claude/release-v0` at
  `aa8e4958ec56e4aa…`, `success`, jobs `server-tests-arm64`, both `image` jobs and `manifest` green; `image.yml` line 57
  builds the dev set with `telemetry lab-levers lab-classify lab-frame-cache`, and `manifest` joins `<sha>-dev`
  (line 85), so `wt-pacs-server:<sha>-dev` is a two-platform tag (*read*).
* **The `docker run` line against `serve`** (*read*, `docs/phone-rows/run-env.sh` lines 6–14 and `deploy/server-start.sh` at
  `aa8e4958e`): host network, the same seccomp file, `memlock` 8 MiB and `nofile` as `serve`, the four row variables
  spelled as `lab/server-telemetry` reads them (`cc_trace.rs:231`, `path.rs:55,68,113`), `--port 4434 --congestion bbr`,
  `--raw-quic` a flag of `ServeConfig` (`server.rs:63-65`). `WT_URL` is added, which `serve` lacks; the entrypoint writes
  `/run/wt-pacs/dev-transport.json` from it and the fresh certificate's hash, as the page says. `/run/wt-pacs` is a plain
  directory of the image owned by 10001 (`Containerfile` line 53, no `VOLUME`), so `docker cp` from the stopped container
  gets the rows. The deploy's container is `wt-pacs-server-1` (project `wt-pacs`, service `server`, `deploy.sh` line 30).
* **B2, recomputed** (*derived*, from `docs/av1/groups.md` line 710 and `docs/htj2k-tiles.md` line 390 at `aa8e4958e`, and
  §5.3 at `33756f7cc`): step 1, 13–56 frames × 78 kB = 1.0–4.4 MB a try, 50 tries 0.05–0.22 GB; step 2, 0.6 × 69 MB = 41 MB,
  20 tries 0.83 GB; step 3, §5.3's 48 rounds × 4 arms = 192 cycles, 96 pace at 13–27 of frames 0–35 × 1.23 MB (16–33 MB)
  and 96 fill from frame 28 (34 MB): 4.8–6.4 GB; step 4 4.0 GB + 4 × 46 MB; step 5 0.9 GB. Total 10.8–13.0 GB: the page's
  "about 11–13 GB" holds. The cut: `--rounds` is "blocks of the four conditions" (`phone.py` line 203), so 6 gives 96
  cycles, 2.4–3.2 GB, and 6 is §5.3's floor ("A cell with fewer than 6 rounds is reported and its rule not applied"). The
  owner's line 2 agrees with the table.
* **m1** typical and bound (88 × 240 s ≈ 5.9 h; second half at most ≈ 7.4 h). **m2** the hand-started copy gone.
  **m3** radios by `svc wifi`/`svc data`, keys read back, *theory*. **m4** no `--seed` on decode. **m5** the deploy stopped by
  its compose label and started again at the cut, *theory*. **m6** a line for each of C1–C9, C7 written as the findings
  asked, checked against §7's table at `5b917b0dc` (lines 310–322). **n1** no firewall wording left.
* **Nothing else changed**: every hunk of the diff is one of B1, B2, m1–m6, n1 or the "corrected in place" line.
* No host name, address or serial; placeholders only.

## Blocker

**B1 (not closed). The named server does not write the path rows' `remote`, which C5, measurement 3 and the native
arms read.** The page says "`claude/lab-tools` adds only server tests over `aa8e4958e` (`c6766faef`)". It does not
(*read*): `git log aa8e4958e..0e3174c89 -- lab/server-telemetry server/src` lists `9d1c98fe4` ("the client's address and
wall clock in each path row") and `29ed6b663` before `c6766faef`, and `lab/server-telemetry/src/path.rs` at `aa8e4958e`
has no `remote` field (it has `unix_ms`); at `0e3174c89` it has `pub remote: String` (line 39). `9d1c98fe4` is not in
`claude/release-v0`, and the last image run there is `aa8e4958e`. So with the registry's `aa8e4958e-dev`:
* C5's line, `jq -r .remote | sort -u | wc -l`, reads `null` once and stops at 1: §7's "if not" is "measurement 3's
  address clause cannot be scored: 3 stops".
* Measurement 3's refutation reads "its `remote` label" (§7 line 438).
* §5.3's I1 and I2 read "the server's path row shows the new address" (`native-migration.md` line 275–276 at
  `33756f7cc`), and the page's step 8 replaces `remote` addresses that would not exist.

Fix, simplest first: (a) the dev image of a `claude/release-v0` commit that holds `9d1c98fe4` (the image workflow
builds it on that push), named with its run, once P1 is merged there, the sitting's steps 1–3 waiting on it as a
precondition in the table; or (b) the dev image built from P1's server on the builds branch's CI (`docker compose build`
with the dev features, `docker save | gzip` as an artifact with its SHA-256; the file's CI rules hold: no registry
push, no secret), copied to the host and `docker load`ed, its tag in the `up` line. Either way the "adds only server
tests" sentence is corrected, and the server's commit is the one whose `path.rs` has `remote`.

## Minor

* **m1.** `$SW` is "step 1's command up to `--adb "$ADB"`, without its `--out`", which keeps `--net-log
  $OUT/phone-net.jsonl`: the checks' net rows are appended to the reading cell's net log, against "each check's rows go to
  `$OUT/checks/` and are not counted". Give each check its own `--net-log` under `$OUT/checks/`.
* **m2.** `$SW` carries no `--pace`, so C7's warm-up of the reading cell runs as a 64-frame fill (`--pace` default 0,
  `switches.py` line 316), not at the cell's 937 ms. §7's C7 asks only that every frame arrive and the store be opened, so
  this may be enough; say so or add `--pace 937`.
* **n1.** `up` reads the transport file after a fixed `sleep 3`; the entrypoint writes it whole (`mv -f`), so a slow start
  reads nothing. Loop until the file exists.
