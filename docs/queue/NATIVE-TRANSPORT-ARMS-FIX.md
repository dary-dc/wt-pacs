state: done
started: 2026-12-26 01:15 UTC
heartbeat: 2026-12-26 01:46 UTC
by: HfoSHkF9
outputs: claude/native-transport-arms, 04fd9e7f4, PR 900

## Resume

2026-12-26 01:29 UTC: release-v0 2c2fc1849 merged in (owners conflict resolved), pushed; next: PR 900 gate+deploy green, ledger done
2026-12-26 01:26 UTC: pushed 8d2ff6342: B1 (Containerfile + ignore files), release-v0 merged in + settings owners for --lab-get-*, B2 rule 7817809f9, mutant rows run 51876342512, §11 corrected, m1-m4. Next: read PR 900 gate+deploy at 8d2ff6342, line doc, ledger done
2026-12-26 01:18 UTC: m1-m4 pushed; mutant run at 7817809f9 running (native-transport-arms.yml): then commit rows/native/mutants/, mode off, §11 Interventions, gate, line-doc size
2026-12-26 01:17 UTC: B1 5a9450cf3; B2 rule+test 7817809f9 (mutated 3 ways), mode mutants pushed: read run of native-transport-arms.yml at 7817809f9, commit rows under rows/native/mutants/, set mode off; then §11 Interventions, m1-m4, gate, line-doc size
2026-12-26 01:15 UTC: B1 pushed 5a9450cf3 (Containerfile copies lab/native-arms); next B2: run.mjs any-visit rule -> every-arm in checks.mjs with test, cubic on c40, mutant rerun
2026-12-26 01:15 UTC: claimed. Next: the brief.

## Result

B1 and B2 are closed, and m1 to m4 are done as worded, on `claude/native-transport-arms` `04fd9e7f4` (draft PR 900). CI is green on PR 900 at `04fd9e7f4` (run 51877645203): `deploy` and the gate's four jobs. I did not run `scripts/gate.sh` locally.
B1: the image build needed three changes. `deploy/Containerfile` now copies `lab/native-arms`. The two build-context ignore files (`.containerignore`, `deploy/Containerfile.dockerignore`) now let it in; the first deploy rerun failed without this, with "/lab/native-arms/Cargo.toml: not found". `claude/release-v0` (`2c2fc1849`) is merged in, so the settings guard it gained now runs on this branch. Under that guard, `scripts/settings-owners.txt` now names an owner for `--lab-get-port` and `--lab-get-file`: `lab/htj2k-transports/run.mjs`, the lab script that sets them.
B2: added `uncaught` to `checks.mjs`. A mutant now counts as caught only when its check fires on every arm it names, and the run carries on past a fire. Its test fails on the old any-visit rule and on two more mutants. The `cubic` mutant now runs on `c40`. Mutant run 51876342512 at `7817809f9`: every mutant fired on every arm it names. `cubic`: NH2 and NWS each `VOID` "the server's sockets ran cubic". `ask-after-fill`: NQS, NH3 and NH2 each stopped by check 4. `digest`: all five native arms stopped by check 5. `ge-r-100` and `one-direction-log` fired on NQ. The rows are under `rows/native/mutants/`.
§11's *Interventions* are corrected in place (the old claim is marked retracted). The verdict is unchanged.
m1: §11's cells are rebuilt from `summary.md` in run-1/run-2 order. m3: Chromium's HTTP/2 windows were checked against the source at tag 158.0.8127.88 and are now quoted. The line doc is within its size limit when merged onto `claude/release-v0`.
Fixtures: GitHub-hosted `ubuntu-24.04`, one round per mutant, `b3-150` (`cubic` on `c40`), `dbts_b1` frames 0–15 and 40.
For the owner: the earlier mutant test claimed that each safety check had been seen catching a planted fault on every client. In fact each had been seen only once, on one client. The test now requires the catch on every client, and it was rerun that way: every check caught its fault on every client. The comparison's results are unchanged. The server's deploy image builds with this branch again. Next is the blind review, NATIVE-TRANSPORT-ARMS-FIX-REVIEW.
