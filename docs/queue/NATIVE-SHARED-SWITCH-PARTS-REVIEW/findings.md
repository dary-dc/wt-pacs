# NATIVE-SHARED-SWITCH-PARTS-REVIEW: findings

Blind review (§Reviews, code) of PR 788, `claude/native-shared-switch-parts` at `1847dba7b`, against its base
`claude/native-nearby-depth` at `2f8e2b6ad` (unmoved since the row began). 2026-12-24, one cloud container (Linux,
the session's own CPU, shared with nothing the review started but the runs named below).

## What holds

* **Scope.** The diff touches `client/native` (`lib.rs`, `transport.rs`, `redial.rs`, `path.rs` and `netlink.rs` moved
  whole), `lab/switch-client`, one new workflow, two lock files and three docs. Nothing in the browser's client
  (`client/transport`, `client/view`, ...) and nothing of *nearby*'s code changed.
* **The rows.** `shared_parts_rows.py` on the committed rows reproduces `summary.txt` byte for byte. Counted
  independently from each run's `rows.tsv`: 84 of 84 native runs end `done` with `conns=2`, each change `os`, no `error`
  or `gave_up` row; 888 `last_byte` rows in the native arm, 888 `exact=true`; `runs.tsv` 168 rows, all `done`; each
  round's two arms in the seeded order of `order.tsv`.
* **The page first.** §1–§2 are unchanged from `7e5463048` to the tip; that commit is in the push of `515e78ed0` whose
  workflow run 51476455108 (push event, started 00:48:35 UTC) made the rows. The workflow: push to its own branch only,
  `permissions: contents: read`, no secret, actions pinned by commit.
* **The claim stays in its fixtures**: the page says that no cell exercised the silence rule, the tries or the return
  check, and quotes no phone's time.
* **Mutants redone** (`mutate.py` here, each run against `redial::tests` or `transport::tests`): the old connection's
  close, the rebind, the re-asks on the new connection (none, and the single asks dropped), the return check's `>=`,
  the sixth try's `>=`, the deadline's doubling, the read hook's report: **8 of 8 killed**.
* `client/native` tests 26 passed (1 ignored) here; `scripts/comment_budget.sh` ok.

## Blockers

**B1. An accepted session that closes or stays silent spends no try, so a server that accepts and never sends is
re-dialled for ever.** `failures` grows only in `Woke::Dialled(Err)`; `Woke::Quiet` and `Woke::Session(None)` call
`redial` without touching it, and `Woke::Dialled(Ok)` does not either. The page says the tries are the browser's
(§2: "the tries are the browser's (`docs/ARCHITECTURE.md` §Re-dial and re-issue)"); that section says, verbatim:
"**`tries` bounds the re-dials since a frame last arrived**, across resumptions: a session that is accepted and then dies
or stays silent before delivering spends one, as a refused dial does, and once they are spent what was owed is named.
*Corrected 2026-10-03:* `tries` bounded the dials in one resumption only, so a server that accepted every dial and never
sent was re-dialled for ever at a doubling wait." *Shown* (`review-tests.patch`, `silent_accepted_sessions_spend_tries`):
the real server behind a UDP relay that stops answering each client socket once its session is up, silence 200 ms, one
owed ask: **13 sessions accepted, 12 silence re-dials, no `GaveUp` in 15 s** (the browser names the ask failed after 6).
The test fails at `1847dba7b`. No cell of the trial reaches this path (every change was the OS's word), so the run
could not see it.

**B2. The lab suite turned flaky at this change.** `cargo test -p switch-client` in `lab/`, the tip and the base
interleaved on this container: `run::tests::a_frame_slower_than_the_silence_is_no_change` (migrate arm, stall trigger:
`assert_eq!(count(&rows, "change", ""), 0)` at `run.rs:924`) failed **7 of 12 runs at the tip, 0 of 7 at the base**; 1
of 4 at the tip with the two new native tests skipped, so not their load alone. The row's Result saw it once in 6 and
left it ("untouched code ... nothing to be done"); the gate runs this suite. Its cause is not found here (the change
in `run.rs` is the `--mode native` branch and `fire` made a free function; `path.rs` now comes from `native_client`).
Separately and pre-existing: `the_reader_keeps_asking_on_the_old_connection_while_the_new_one_dials` ("run: handshake",
`run.rs:684`/`674`) failed 3 of 12 at the tip and 2 of 7 at the base.

## Majors

**M1. The tries' timing is not the browser's either.** (a) The wait after a failed dial is a full second from the
failure (`retry_at = Some(Instant::now() + REDIAL_EVERY)`); the browser changed on 2026-12-23 to tries that *start*
`redialMs` apart (`ARCHITECTURE.md`: "the tries now start `redialMs` apart"; `downloader.js:718`
`await sleep(deadlines.redialMs - (performance.now() - dialledAt))`). (b) The dial's deadline doubles with every
failure, a refusal included, and is reset only by a frame; the browser's doubles only when a dial's deadline ends it, up
to 120 s, and "is 5 s again once a session opens" (`ARCHITECTURE.md`; `downloader.js:919`
`if (e?.name === "DialTimeoutError") dialMs = Math.min(2 * dialMs, MAX_DIAL_MS)`). Here the sixth dial's deadline is
5 s × 2⁵ = 160 s (*derived*). The page's "six tries 1 s apart, the deadline doubling" names the difference without
saying it is one.

**M2. A failed bind leaves nothing to dial again.** In `dial`, a bind or rebind error pushes `DialFailed` and returns
with the old session already closed, `dialing` and `retry_at` both `None` and `failures` unchanged; the quiet timer
needs a session. With asks owed nothing dials again and nothing is failed until the caller's next `moved` or `ask`.
*Shown* (`a_failed_bind_is_retried`): `moved` to 192.0.2.1 (not local) on Linux → `DialFailed "bind ..."`, then no dial,
no retry, no try spent. On Android a network gone between the OS's word and the bind is the same path (theory).

**M3. No gate has run on CI for this commit.** The Result says "the full gate stops here at its prerequisites (no WASM
build): CI's run is the full one"; but `gate.yml` runs on pushes to `claude/release-*` and PRs into five named branches,
neither of which this branch or PR 788 (into `claude/native-nearby-depth`) is: the only run on the branch is the trial's
(`actions/runs?branch=...`: one run, 51476455108). §Merges of `queue-network-change-2026-12-20.md`, which this file
holds: "the work is pushed there too, and the review reads that run on that commit."

## Minors

* **m1. Three mutants survive** (`mutate.py`): a frame no longer restarting the count (`self.failures = 0` on
  `Event::Frame` removed), `moved` no longer restarting it, and a refused fill's frame clearing only itself rather than
  the fill's rest. The first is the clause "since a frame last arrived" the page and B1 rest on.
* **m2. `next()` is documented cancel-safe but its write is not, at a window's edge** (theory). `ask`'s doc says "a
  caller's `select!` may drop it at any await", and `lab/switch-client/src/native.rs` does, beside a 10 ms tick and the
  read hook's channel. `session.send` is `write_all` on the one control stream; dropped after a partial write, the
  message stays at the front of `unsent` and is written whole again, so the server reads a broken FoD stream. A FoD ask
  is a few bytes, so only a control-stream send window short of one message makes it partial.
* **n1.** `lab/switch-client/src/main.rs` cut `/// The server's cert_sha256=.` for the comment budget; on a clap field
  that is the `--help` text, now empty.
* **n2.** The first socket is bound twice: `new` binds tag 0 for the endpoint, then `dial(path, "first")` binds tag 1 and
  rebinds.

## Fix rows

B1, B2, M1 to M3 and m1 are one fix, appended: NATIVE-SHARED-SWITCH-PARTS-FIX and its review. Simplest form (B1, M1,
M2): one count of dials since a frame, raised in `dial` itself, so a refused dial, an accepted session that closes or
stays silent, and a failed bind each spend one, and one retry timer set from the dial's start; the deadline as the
browser's (doubled on its own expiry, at most 120 s, 5 s once a session opens). That removes `failures`' three separate
resets and the bind's dead end. Not merged.
