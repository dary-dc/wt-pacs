# NATIVE-TRANSPORT-ARMS-FIX-REVIEW: findings

Blind review (session `3Ji23jnV`; the fix's `HfoSHkF9`, the work's `dKpJ7aNk`), 2026-12-26, of `claude/native-transport-arms`
at `04fd9e7f4` (draft PR 900 into `claude/release-v0`) against `docs/queue/NATIVE-TRANSPORT-ARMS-REVIEW/findings.md`. Not merged.

## Nothing else changed

`106bdd98c` (the reviewed tip) merged with `claude/release-v0` `2c2fc1849` in a scratch tree, then diffed against `04fd9e7f4`.
Seventeen files differ, and each belongs to the brief: the Containerfile and the two build-context ignore files (B1); `checks.mjs`,
`checks.test.mjs`, `run.mjs`, `plan.py`, `native-plan.json` and `README.md` under `lab/htj2k-transports/`, plus the five mutant row
files (B2); the evidence page and `docs/lines/transport.md` (§11, m1 to m4); and `scripts/settings-owners.txt`. That last file
names owners for `--lab-get-port` and `--lab-get-file`, which the settings guard needs now that the release is merged in. The
merge's one conflict was in that file, and it was resolved by keeping both sides (`git show --cc 04fd9e7f4`). Nothing under
`server/`, `client/` or `.github/` moved. No counted row moved either: `git diff 106bdd98c 04fd9e7f4 -- rows/native/counted`
is empty. `native-plan.json` is back to mode `off`.

## B1: closed

PR 900's checks at `04fd9e7f4` (run 51877645203) are all `success`: `deploy`, `gate (product)`, `gate (lab)`, `gate (native)`
and `gate-passed`. The `deploy` job's log shows `COPY lab/native-arms/Cargo.toml` and `COPY lab/native-arms/src` in both
stages, then ``Finished `release` profile``, then `naming to docker.io/library/wt-pacs-server done`.

## B2: closed

* **The rule.** `uncaught(check, arms, rows, pooled)` returns the arms on which the check did not fire. A fire is a visit's
  `stop` or `VOID`, or the arm's pooled check 2. In mutant mode `run.mjs` now runs past a stop (`if (stopped && !MUTATE)`), and it
  exits 0 only when no arm is left. `cubic`'s check is now the specific "check 1: the server's sockets ran cubic", so a
  "nothing read" `VOID` no longer counts as a catch.
* **The test, mutated here.** `node checks.test.mjs` passes 25 of 25. One at a time, I put in the old any-visit rule
  (`arms.some(fired) ? [] : arms`), dropped the pooled term, dropped the arm match, dropped `stop`, and cut the check to its
  first seven characters. Each of these five breaks failed the new test (24 pass, 1 fail), and each was reverted afterwards.
* **The rows, read arm by arm** (run 51876342512 at `7817809f9`, workflow `native-transport-arms.yml`; the jobs are `success`).
  The five committed files equal the run's five artifacts once the runner's checkout path is dropped, as it is in every other
  committed row here (no `/home/runner` appears under `rows/native/`).
  * `cubic` on `c40`: NH2 and NWS each `VOID` "check 1: the server's sockets ran cubic", with `tcpCongestion` `["cubic"]`.
  * `ge-r-100` on NQ: no stop and no `VOID`. The job log shows the pooled check 2 failing: "client->server loss 0.913 %", where
    the form's is 3 %, and mean run 1.00. That is a genuine fire.
  * `one-direction-log` on NQ: `VOID` "check 2: client->server drop log 0 lines, tally lost 359".
  * `ask-after-fill` on NQS, NH3 and NH2: each stopped "check 4: frame 40 landed after frame 6, ..., 15".
  * `digest` on NQ, NQS, NWS, NH3 and NH2: each stopped "check 5: frame 0 false".
  * Each job's log ends with "MUTANT ...: FIRED on <every arm named>". Every mutant fired on every arm it names.

## m1 to m4: done as worded

* **m1.** I rebuilt §11's table from `rows/native/counted/summary.md` with a script: run 1 / run 2, two decimals, the cell
  collapsed when both runs round alike, and the verdict letter from `aa_rule`. All 40 cells match. The same script finds
  18 mismatches on `106bdd98c`'s page.
* **m2.** The HttpEngine `setDefaultNetworkMigration` quote is in `migration-mechanics.md`, and the WWDC22 "Using connection
  migration eliminates those stalls." is in `apple-network-change.md`. §3 now points to both.
* **m3.** I re-read Chromium `net/http/http_network_session.cc` at tag `158.0.8127.88` (2026-12-26), lines 47–49: "// The
  maximum receive window sizes for HTTP/2 sessions and streams." / "const int32_t kSpdySessionMaxRecvWindowSize = 15 * 1024 *
  1024;  // 15 MB" / "const int32_t kSpdyStreamMaxRecvWindowSize = 6 * 1024 * 1024;    //  6 MB". §5 quotes the two constants
  as they are written there.
* **m4.** The row name is gone from `docs/lines/transport.md`. The owed run is now "The platform's own clients (HttpEngine,
  OkHttp) at a network change, on the Android emulator (`native-transport-arms.md` §9)".

## §11's verdict: unchanged

*Interventions* is corrected in place. The old claim is quoted and marked *Retracted*, and the new run follows it, arm by arm,
matching the rows above. The cubic arithmetic is labelled *derived*. "Outcome C on every lossy form", and the paragraph that
argues for it, are word for word the same as at `106bdd98c`. The only hunks in the diff are §3, §5, §11 *Interventions* and
the table.

## Minor (no fix row)

* **m5. An arm with no visit counts as caught for a check-2 mutant.** `pooledLoss` over no rows fails with "no visit to
  pool". `run.mjs` prefixes that with "check 2: ", and `uncaught` then counts it as a fire. I confirmed this here (*measured*,
  a unit call): `uncaught("check 2", ["NH2"], [], {NH2: pooledLoss("b3-150", []).fails...})` returns `[]`. It would matter in
  one case: a mutant run with more than one arm, where a visit throws (that ends the run) or every visit of an arm is `VOID`
  by another check. *Why nothing is to be done now*: both check-2 mutants in this plan name NQ alone, and the logs show a real
  fire on NQ's own visit for each. So no claim rests on this case, and no further mutant run of the plan is owed. If one
  ever is, the one-line form is to leave the "no visit to pool" fails out of `pooled` in `run.mjs`.

## Gate

CI's gate is green on `04fd9e7f4` (above). That commit already contains `claude/release-v0`'s tip `2c2fc1849`, so it is the
merged tree itself. On the same tree here: the line-doc size step passes (`docs/lines/transport.md` 12 256 bytes, the largest),
`scripts/comment_budget.sh` passes, and `checks.test.mjs` passes 25 of 25. `scripts/gate.sh --quick --brief` stopped at its
prerequisites in this container ("missing client/transport/wasm/pkg/transport_wasm_bg.wasm", `gate.log`). It was not built
here: per the procedure, no tool is installed to change what the gate runs. CI's run stands in for it.

## Ends

ready to merge: `claude/native-transport-arms`, `04fd9e7f4`.
