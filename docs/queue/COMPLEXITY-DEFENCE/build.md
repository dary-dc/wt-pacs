# BUILD: the defence

Read: the skeptic's page `docs/queue/COMPLEXITY-BUILD/page.md` and its `gate-steps.tsv`; at `claude/release-v0` `aa8e4958e`
(detached at `/tmp/wt-rel`): `.github/workflows/{perf-nightly,image}.yml`, `scripts/{gate.sh,pgo_build.sh,wtcompat.py,perf_counts.mjs}`,
`lab/host/deploy.sh`, `deploy/{README.md,compose.yml}`, `docs/adr/disk-access.md` §1–2, `docs/levers.md` (PGOSHIP),
`docs/merge-readiness.md` C10, `docs/transport/transport-conclusions.md` (the WebTransport engines), `docs/client/design.md`;
the adding commits by `git log -S` / path log. Read from GitHub with `gh api` on 2026-12-22: the last 100 runs of `image.yml`
and `perf-nightly.yml`, and the red runs among the latest 100 `gate.yml` runs created since 2026-12-01 (these span
2026-12-16 to 12-22: 100 is the API page, so the window is short and a count from it is a floor). Not read: other skeptics'
pages, the lab host itself, any product run. Nothing was run or timed here. Fixtures and limits of the numbers quoted: the
skeptic's single gate run (`50850980975`, GitHub `ubuntu-24.04`, warm caches, order of magnitude only below ~5 s); the
ADR's read-path cells (a 4-vCPU sandbox, a workstation with local NVMe, an agent container — three hosts, three answers, none
the deploy target); PGOSHIP (the server on 2 of 4 vCPUs, never past 0.16 of a core, so the host never saturated).

## Marks

| # | Mechanism | Mark | One-line reason | Experiment if any |
| --- | --- | --- | --- | --- |
| 1 | Nightly timing job | **skeptic holds** | It watches a branch frozen since 2026-11-04; every success since is "nothing landed"; its only two runs that reached the timing failed | — (repoint or unschedule; the script stays) |
| 2 | io_uring's deploy surface | **only an experiment tells** | Measured gains are CPU and threads per miss on hosts that are not the target; the target is unmeasured | P0: on the deploy target, `WTPACS_READ_PATH=auto` vs `pool`, interleaved, cold fills at the expected sessions; ring ties on CPU and threads → skeptic; ring cuts server CPU per miss materially at that load → defence |
| 3 | Dev image on both platforms | **defence holds** | The four reds are a registry push flake ("unknown blob") that also hit the prod push, not a lab defect; the dev consumer pulls a multi-platform tag on a host that may be either | — (a push retry addresses the reds whatever is decided) |
| 4 | PGO build script | **only an experiment tells** | −13 % server CPU per MB is measured and held (A/A ±1 %); whether server CPU binds at release scale is not | N concurrent paced fills at 103 Mbit/s on the deploy target, plain vs PGO image, interleaved; a core saturates below the release's expected sessions → defence, otherwise → skeptic |
| 5 | Browser-compat check | **defence holds** | A near miss is on record (neqo v0.31.0 required `reset_stream_at`, which quinn cannot offer) and Firefox's draft-15 branch drops draft-02 by design; keep it and schedule it | The skeptic's: one run now against today's stable, beta, nightly |
| 6 | Lab steps in the product gate | **skeptic holds** | 0 of 27 red gate runs (2026-12-16 to 12-22) stopped on a `lab:` step; but four product deploy tests and the leak guards sit inside `lab:` steps and must stay blocking | — (measured here; a longer window would firm it) |
| 7 | Native client's steps in the gate | **skeptic holds** | Native is "paused, not removed" by decision; a path filter keeps it compiling without 68 s on every push | The skeptic's `cargo tree` listing for the filter's inputs |
| 8 | Two servers for the page's files | **defence holds** | The check caught real serving differences at birth and again on 2026-12-03; 145 files name `dev-server.py` | — |
| L | `perf_counts` against its baseline (one-liner, "no catch on record") | **defence holds** | Mutation-tested guard on asks, reads and bytes — what a phone on wireless pays — at 40 s; judged by the failure it stops | — |

## Arguments

### 1. The nightly timing job
* **Added by** `e6a548ca2` (2026-10-15): "runs it nightly on claude/av1-unified-mainbase against itself 24 hours earlier, on
  workflow_dispatch, and on a pull request labelled perf (never failing it)."
* **Measured by:** no verdict of the scheduled job is cited anywhere; `docs/client/evidence/speed-of-the-assembled-design.md:162`
  ran `scripts/perf_nightly.mjs` by hand (*source*). Runs (*measured*, `gh api`, 100 runs): 49 success, 49 skipped, 2 failure
  (2026-11-03 and 11-05 on `0cf5424a7`); successes run on to 2026-12-21, after the branch's tip `696c15d63` (2026-11-04).
* **Case missed:** none found. The only real defence is that the A/A-judged base-against-head design is sound and cheap to
  aim at the release branch — an argument for repointing, not for the job as it stands.
* **What broke before:** nothing on record that it caught; in its live window it failed twice itself.
* **Mark: skeptic holds.** It times nothing; `workflow_dispatch` and the label trigger keep the tool if the schedule goes.

### 2. io_uring's deploy surface
* **Added by** `f36897967` (2026-10-14): "deploy: seccomp-uring.json, Docker's default profile plus the three io_uring
  calls; the ring-compose test skips its ring assert where io_uring is refused, as its siblings do". The `.te` module came
  from a lab row, `c98f190b8` (2026-10-16): "lab: the read path on the owner's workstation in one command".
* **Measured by** `docs/adr/disk-access.md:160` (*measured*): "Sandbox: misses −56 / −70 / −75 % CPU vs pool at depth 1 / 4
  / 16. Workstation: a **tie at depth 1** … Agent container: the pool is **+106 to +138 % CPU, 6/6 RESOLVED**"; `:96`
  "ring readers **5** (sandbox) / 9 (workstation), flat to 256 in flight; pool 125–135 at 64 readers, capped at 512";
  `:167` "on 16 KiB misses the shipped reader is −45.4 % CPU against it". Target: unmeasured (`:2111` "P0 never run on a target").
* **Case missed:** the profile is narrow — Docker's default plus three calls, not `unconfined` (`deploy/README.md:707`
  "never use it"); and losing it is no outage: "Where `RWF_NOWAIT` is refused or a ring is refused, the session runs the
  pool" (`disk-access.md:141`). A tomosynthesis study opened cold by many viewers at once is the many-misses case where 5
  threads against 125–135 would matter (*theory* on the target). The phone's link itself does not care (*theory*, as the skeptic says).
* **What broke before:** under the default profile one read-path test failed, its ring assert lacking the skip
  (`deploy/README.md:704–706`, "fixed in `f3689796`"); memlock: a second same-uid container's first ring got `ENOMEM` (`:711–713`).
* **Mark: only an experiment tells** — the skeptic's P0 is the right one, and a flag runs it with no rebuild.

### 3. The dev image on both platforms
* **Added by** `6df8db262` (2026-12-16): "image: build and push linux/arm64 beside linux/amd64, one runner each, joined
  under the commit's tags; the server's tests on arm64" (no further reason in the message).
* **Measured by** `gh api` (*measured*, this session): of 76 runs, 5 failures — 4 at the arm64 dev push step (12-16, 12-18,
  12-18, 12-21) and one at "Push prod, tagged with the commit and the platform" (amd64, 12-18). The 12-21 dev failure's
  log and the 12-18 prod failure's log both end "unknown blob".
* **Case missed:** the failure is the registry's, not the lab's: the same error stopped the prod push, so removing the dev
  image would not remove the class (*derived*). `lab/host/deploy.sh:21` pulls `$commit-dev`, a manifest list, so the host
  picks its platform; `docs/design/lab-host.md:9` allows "x86-64 or ARM64", and `image.yml` runs the server's tests on arm64
  as "the platform the demo runs on". If the stats host runs the demo's platform, arm64 dev is the one in use (*theory*).
* **What broke before:** nothing; it is a week old.
* **Mark: defence holds** on the attribution. Concession: an amd64 dev image may have no consumer — the owner's call, and
  dropping it removes none of the four reds.

### 4. The profile-guided build script
* **Added by** `aebf248dc` (2026-09-10): "scripts/pgo_build.sh: instrument, train on the measured cells, rebuild. Alone: −9
  to −25 % CPU per ask. The profile is per source, so the script runs per release build and `cargo build --release` stays plain."
* **Measured by** `docs/levers.md:238–241` (*measured*, 2026-10-22, the script's build, not the image): "CPU per MB ×0.867 at
  103 Mbit/s and ×0.873 at 18, A/A ×0.989 and ×0.994 … the server on 2 of 4 vCPUs and never past 0.16 of a core".
* **Case missed:** at cellular rates "server CPU per byte weighs ~5× more" and "at row 162's rates server CPU sets fills per
  core (~31 a core at 103 Mbit/s against ~160 at 20 …)" (`levers.md:11`, `:237`, *derived* there). One phone is link-bound;
  a server of phones is CPU-bound sooner — ×0.867 CPU is ~+15 % fills per core where CPU binds (*derived*).
* **What broke before:** nothing; it is a held lever, 46 lines.
* **Mark: only an experiment tells** whether a core saturates at the release's sessions; until then it is a cheap recipe.

### 5. The browser-compatibility check
* **Added by** `3add8a9cd` (2026-10-11): "scripts/wtcompat.py fetches the newest builds, decrypts each dial from its key
  log and fails on any draft or reset_stream_at change".
* **Measured by** `docs/transport/transport-conclusions.md:2139–2167` (*measured* 2026-10-11): five builds pass; "Mutated:
  Chromium with draft-07 enabled, an expectation without Firefox's `reset_stream_at`, frame 1's bytes in place of frame 0's,
  and a wrong Initial salt each fail it, by name". "About 3 min for five browsers, by hand or on a schedule."
* **Case missed:** the threat is concrete (*source*, same file): "*A near miss already happened:* neqo v0.31.0 (#3756) made
  the *peer's* `reset_stream_at` a requirement … A release with that requirement would refuse this server, since quinn
  cannot offer the parameter"; neqo's draft-15 branch "stops recognising draft-02 by design". Every session on that browser
  stops; no other check here dials an unpinned browser.
* **What broke before:** nothing in this repository; the near miss was upstream and backed out.
* **Mark: defence holds**, on the skeptic's own condition: it pays once scheduled (~3 min); dropping it loses the only warning.

### 6. The lab's steps inside the product gate
* **Added by:** many rows; B14 on file.
* **Measured by** this session (*measured*, `gh api`, each red job's first `GATE FAILED:` line): of 27 red gate runs
  2026-12-16 to 12-22, **0** stopped on a `lab:` step — 16 `check_links.py`, 8 the line-doc size cap, 1 `comment_budget.sh`,
  2 CI's "No skip but those the runner cannot open". The gate stops at its first failure, so a later `lab:` step could be masked.
* **Case missed:** two things filed under `lab:` are not lab. The step "the device kit's plan, … the renewal hook, the deploy
  command, the host's setup and its agent" runs `deploy/deploy_test.sh`, `renew_test.sh`, `host-setup_test.sh` and
  `server_start_test.sh` — the product deploy's own tests (the skeptic's one-liner says those scripts pay). And the runner
  step (34 s) and the scrub step guard against pushing a host's name into a public repository — leak guards, judged by
  what they stop. Both must stay blocking if the rest moves.
* **Mark: skeptic holds** on the remainder (~100 s), with that split made first.

### 7. The native client's steps in the gate
* **Added by** `0eff024f4` (2026-10-28): "Native window: winit and M1's painter on the wgpu surface, read back against the CPU reference".
* **Measured by:** 68 s, verified in `gate-steps.tsv` (55 + 4 + 2 + 4 + 3). Decision `docs/client/design.md:106`: "Native is
  paused: it rides the merges as an experimental crate, off the served path … paused, not removed".
* **Case missed:** "paused, not removed" means it must stay buildable; a path filter does that. The second CPU reference is
  weak: it flags a reference drift only where the two implementations do not drift together.
* **What broke before:** no fix commit under `client/native/` traced to these steps; 0 of the 27 reds above.
* **Mark: skeptic holds.**

### 8. Two servers for the page's files
* **Added by** `98abbf519` (2026-09-14): "Running one in development and another in production means the isolation headers,
  the rewrites and the MIME types are only ever exercised by the one that does not ship. check_equivalence.sh is the part
  that makes this safe to adopt … Two differences it found … nginx types .js as application/javascript and .ts as video/mp2t".
* **Measured by** the check's own catches (*measured*, commits): those two at birth; `255794f85` "three mutants caught";
  `8715fd2a5` (2026-12-03) the visit-report setting; `c210a26b4`, `5726b4a7b`, `8bf7f6552` widened it as the page grew.
* **Case missed:** the isolation headers gate the decoders' threads; a local run that sends them while the deploy does not
  (or the reverse) shows a picture the phone never gets. And `dev-server.py` is named by **145** files at the tip, 104 under
  `lab/`, `client/`, `scripts/` — the Python-only start is load-bearing for the harness.
* **Mark: defence holds.**

### L. `perf_counts.mjs` against its baseline (one-liner)
* **Added by** `2591eb432` (2026-10-15): "Shared runners swing too much to time, so the gate now fails on any change in nine
  machine-independent counts"; "Mutations, each red: a doubled read … a fill asked twice … a frame padded by 8 bytes".
* **Measured by:** its mutants (*measured*, same commit); 40 s in the gate run (skeptic's).
* **Case missed:** bytes on the wire and asks per frame are what a phone on wireless pays; a count guard is the regression
  check that survives shared runners. "No catch on record" is what a holding guard looks like.
* **Mark: defence holds.**

## Numbers corrected

| Where (page, row) | Said | Correct | Source quoted |
| --- | --- | --- | --- |
| Skeptic, row 8 | `dev-server.py`: "over 20 files name it" | 145 files at `aa8e4958e`, 104 under `lab/`, `client/`, `scripts/` (understated, not wrong) | `git grep -l "dev-server.py" aa8e4958e \| wc -l` → `145` |
| Skeptic, one-liner `perf_counts` | "the baseline's history on this tip starts at a merge, `a7a6e2d02`" | Its history is one commit, `2591eb432` (2026-10-15), unchanged since; first-parent gives `bf6a5b860` | `git log aa8e4958e -- scripts/perf_counts.baseline` → "2591eb432 2026-10-15 scripts/perf_counts.mjs: performance guarded by counts in the gate, not clocks (row 232)" |
| Skeptic row 2, quoting `docs/adr/disk-access.md:140` | "On local NVMe the ring is 56–75 % of a miss" (verbatim from the ADR: the quote is faithful, the ADR line is wrong) | The ring cuts 56–75 % of a miss's **CPU** against the pool, on the **sandbox**; on the workstation (local NVMe) depth 1 is a tie | `disk-access.md:160`: "Sandbox: misses −56 / −70 / −75 % CPU vs pool at depth 1 / 4 / 16. Workstation: a **tie at depth 1**, where the pool was the cheaper of the two (311 vs 326 µs CPU/ask)" |

Checked and found right: row 1 (BRANCH, tip `696c15d63` 2026-11-04, 49/49/2, the two failure dates and commit; 100/136/23/41
lines); row 2 (ADR quotes at `:101`, `:108`, `:113`, `:96`; README `:393–394`, `:688`); row 3 (76 runs, 5 failures, 4 at the
dev arm64 push on the four dates, one prod amd64); row 4 (×0.867/×0.873, A/A); row 5 (382 + 401 + 10 = 793; no caller but
`README.md:137`); row 6 (108 s; 34/28/26/10 s); row 7 (68 s); row 9 (200 s). The per-step seconds in `gate-steps.tsv` sum to
933 s against the page's 934 s (rounding of per-step seconds; not a correction).
