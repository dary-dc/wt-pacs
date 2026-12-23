# WIRE-ASKS-TRIM-REVIEW: findings on `claude/wire-asks-trim` d4f6a7a2a (PR 687)

Reviewed 2026-12-22 by a session that wrote none of the work, against WIRE-ASKS-TRIM's brief
(`docs/queue-measure-2026-12-22.md`) and §Reviews. Base `claude/release-v0` 524e57ed0, still its tip, so the merge tree is
the branch tip itself.

## Checked

* **Scope.** 35 files, +156 −230; every change serves items (1)–(4) or the docs the brief names. Nothing else changed.
* **Old senders (measured by grep, base and branch).** On the base, the only sender of `end_session` was
  `lab/window-harness/src/client.rs:232` (now closes instead). No file in `lab/devices/` (the device kit), the native
  client, the TS or WASM client, the viewer or the lab's scripts sends `end_session`, builds `?ask=frame:`, or sends a
  `stream_frames` without both ends. `lab/av1/delivery/top-first/transport.js` spreads `{from, to}` from `serverRange`, both set.
* **Kept `stats().inFlight`.** Its readers exist: `client/transport/ts/test/run.ts:108` and `client/contract/clauses.ts:343`
  read it as leak checks; the clause at `clauses.ts:303-313` keeps the count those checks rely on true. Keeping both is right.
* **Mutants redone, each killed by the named test:**
  `EndSession` restored in `fod::FodMsg` → `retired_asks_are_refused_by_name` fails;
  `#[serde(default)]` on `from`/`to` → the same test fails;
  the `("frame", n)` arm restored in `parse_opening_ask` → `an_opening_ask_is_taken_only_whole_and_in_range` fails;
  the `/harness` alias restored in `dev-server.py` → `test_the_harness_answers_at_its_own_path_alone` fails.
* **Rerun here (one cloud container, x86_64, no wasm32 target, no `client/transport/wasm/pkg/`), all green:**
  series-server tests (168 pass, 4 ignored), fod (6), native-client (16, 1 ignored), lab window-harness and switch-client
  tests, the lab workspace build of window-harness, disk-access-bench and switch-client (all targets), the TS build and
  its pin, `ts/test/run.mjs`, telemetry build and both tests, downloader and consumer tests, dev-server tests, the type-check,
  comment budget. `scripts/check_links.py`: 3 unresolved links, the same 3 on the base (not this change).
* **Not run here:** `scripts/gate.sh` stops at its prerequisite (no WASM `pkg/`; log `gate.log` beside this file), so the
  transport contract (`client/contract/run.mjs` needs `pkg/`) and the browser steps did not run in the container. CI's gate
  on `claude/release-wire-asks-trim` (the same commit, pushed for §Merges): B1.

## Findings

* **B1 (blocker). CI's gate is red on d4f6a7a2a, and stops before any test.** Run 51202429722 on
  `claude/release-wire-asks-trim` (the same commit), job `gate`: "docs/lines/transport.md is 12863 bytes, over 12 288"
  (`docs/lines/README.md`'s cap; the base's is 12 279 bytes). `scripts/gate.sh` stops at its first failure, so the
  transport contract, the WASM build and the browser steps, which the container could not run either, have run nowhere on
  this work. The `deploy` job is green. Fix: the line doc under its cap (the PR's entry folded into one line, or the
  oldest finished entry moved out as `docs/lines/README.md` says), and the whole gate read green on a `claude/release-*` push.

The rest block nothing:


* **m1. Two docs still name the dev host's `/harness/` route**, which this change removes: `lab/README.md:17` ("served by the
  dev host at `/harness/`") and `docs/CLIENTS.md:672` ("The dev host's `/harness/` route points there, so every URL … is
  unchanged"). Both are claims about the current host; correct in place to `/lab/harness/`, a dated note in CLIENTS.md.
* **m2. The lab harnesses fill to `--frames`, not the banner's count.** The brief said "send the banner's frame count";
  `ask_during_fill` sends `to: args.frames - 1`, `server_ab` `frames - 1` from its `--frames`, `fill_load` the item count.
  None of these tools reads the banner. Before, `{}` filled the whole series whatever `--frames` said; now a `--frames` below
  the series stops the fill early (`fill_frames_after` changes meaning) and one above it is refused. `ask_during_fill` already
  took `--frames - 1` as its target, so the tool assumed the two agree. Lab only; say so in its usage line, or read the banner.
* **n1.** `server/src/transport/planner.rs:377` `Command::Fill { from: from, to: to }`: clippy's redundant field names
  (two new warnings; `{ from, to }`).
* **n2.** `docs/WIRE.md` §The opening ask quotes the log as "opening ask ignored: frame:N is retired"; the code logs
  "opening ask ignored: `frame:N` is retired, ask `fill:N-N`". Quote it verbatim.
