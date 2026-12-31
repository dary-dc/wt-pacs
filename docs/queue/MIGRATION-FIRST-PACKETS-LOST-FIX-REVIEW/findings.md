# MIGRATION-FIRST-PACKETS-LOST-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/migration-what-decides-it` at `901b19d2b4` (PR 1105),
the fix `c3d531cf2e..901b19d2b4`, against the brief of MIGRATION-FIRST-PACKETS-LOST-FIX and
`docs/queue/MIGRATION-FIRST-PACKETS-LOST-REVIEW/findings.md`. 2026-12-31.

**Fixture, every run here:** one cloud container (not the fix's), root, Linux 6.18, veth, no delay, debug build,
quinn 0.11 / quinn-proto 0.11.19, tracing-subscriber 0.3.23, iproute2 6.1 installed for the run. No IPv6 in this
container's namespaces (`RTNETLINK answers: Operation not supported`, at the parent `c3d531cf2e` too), so `moves-ipv6`
was not run. Behaviour only, no times quoted as a phone's.

## Run first

* The five cases, 5 each side by side (`./run.sh lost-writes lost-padded lost-keep-alive lost-owed-ack writes-slowly`):
  exit 0; 20 of 20 `pass`, `lost-owed-ack` 1 moved and `pass`, 4 `stayed` with the hold counting 0 packets received.
  Logs: `lost-writes` and `lost-keep-alive` 2 moves, 1 given up each; `lost-padded` and `writes-slowly` 1 move, none.
  Raw: [`rows/run1.txt`](rows/run1.txt).
* Every other quinn case, 5 each (first table, then the second without `moves-ipv6`): all `pass` (`new_address` changed
  for every case, so this was checked). Raw: [`rows/other-cases.txt`](rows/other-cases.txt),
  [`rows/second-table-no-ipv6.txt`](rows/second-table-no-ipv6.txt). `tcp` see n1.

## Asks

**B1 closed.** M4 redone as the first review wrote it (the hold drops what the server receives over `lte` and lets
through what it sends): 5 of 5 `stayed` runs fail ("stayed, yet the hold counted…"), the batch fails, exit 1. Mutant
of the second assertion alone (M4 with the `stayed` check made `false`): the batch still fails ("no lost-owed-ack run
moved first"), exit 1. Raw: [`rows/mutants-m4.txt`](rows/mutants-m4.txt).

**B2 closed.** `given_up` is `VALIDATIONS_FAILED > 0` and `new_address` takes `MIGRATIONS > 0`, both counted by a
`tracing` layer on target `quinn_proto::connection`. At quinn-proto 0.11.19, `connection/mod.rs:3064` is
`trace!(%remote, "migration initiated");` and `:1224` is `debug!("path validation failed");` (`:1223` is its
`Timer::PathValidation =>` arm). Counts recomputed from the raw output with [`recompute.py`](recompute.py): rerun
`lost-writes` 5 × (2, 1), `lost-padded` 5 × (1, 0), `lost-owed-ack` 7 × (1, 1) and 3 × (0, 0), `writes-slowly`
5 × (1, 0), `lost-keep-alive` 105 × (2, 1) — as the page says.
Mutants, one per changed assertion:
* `given_up`: the hold lets everything through (`lost-writes`, `lost-keep-alive`, 3 each): 6 of 6 fail, each on
  `given_up` alone (`Some(true)` expected, `Some(false)` seen). Raw: [`rows/mutant-mx4.txt`](rows/mutant-mx4.txt).
* `new_address` from the log: "migration initiated." matched instead: `lost-owed-ack` 5 runs, all read `stayed`; the
  three whose client's packet arrived fail, and the batch fails; `lost-writes` 5 of 5 still pass (its last address
  differs, so the log term is asserted only through `lost-owed-ack`). Raw: [`rows/mutant-mx3.txt`](rows/mutant-mx3.txt).

**`lost-keep-alive`'s failure got no reading, and the page says so.** 100 runs pass (+5 in the rerun), none repeated
the review's 3,105 ms failure; §8 (4) states "which it was is not shown", with both readings. B2's point, that the
assertion no longer rests on the 10 ms sample, holds either way: the tick saw the return in 105 of 105.

**The new ranges and derived figures follow the rows** (recomputed, *measured* as the rows give them):
`lost-writes` 37–493 ms, back 3.07 s, again 0.36–0.93 s, wait 3.46–4.48 s; `lost-padded` 2.12–2.45 s;
`lost-keep-alive` first move 29–83 ms (56) or 1.51–1.55 s (49), back 3.06–3.08 s, again 0.02–1.50 s (bins of 0.25 s:
16, 23, 17, 11, 20, 17, 1: spread over one interval, as written), wait 3.12–6.04 s, 3.12–4.60 s for the 56 early
ones, 5–10 packets and 320–637 bytes received; `lost-owed-ack` 7 of 10, timed out 30.03–30.05 s; `writes-slowly`
29–458 ms; the owner's 2.1–6.0 s and 13 of 13 (6 + 7). Derived: 15 + 3.07 + 15 ≈ 33 s and "up to twice the
interval + 3.07 s" (6.07 s at 1.5 s, above the measured 6.04 s), both labelled derived. Quinn sources at 0.11.19:
`:3101`, `:1147`, `:593–594` (verbatim across a line break), `:3238`, `paths.rs:160`; at 0.11.14 (crate from
crates.io): `:3088`, `:3222`, `:1202`, `paths.rs:154`, all the same code.

**Nothing but the named lines changed.** `run.sh` (B1: one function, one counter, one batch check), `main.rs` (the
`quinn_log` module, its two counters read in `facts` and printed; two doc lines), `Cargo.toml`/`Cargo.lock`
(`tracing`, `tracing-subscriber` and their four dependencies), §8 and the README in the places the fix's Result lists,
`docs/lines/app.md`, and three new rows files. Nothing in `server/` or `client/`. Merged onto `claude/release-v0`
(`37eee3cdd2`, scratch, no conflict): line docs within 12 288 bytes (`app.md` 9,759), comment budget ok. CI on PR 1105
at `901b19d2b4`: `gate (lab)`, `deploy`, `parts` success; `gate (product)` success (read 21:04 UTC after it finished).

## Minors (wording, none blocks)

* **m1.** Code comment and §8 cite `:1223` for "path validation failed", which is at `:1224`; and §8's 0.11.14 list
  has no counterpart for the new `:3064` ("migration initiated" is at `:3052` there).
* **m2.** §8 (2): "(15 of 20 in the rerun) the first move came 29–83 ms after the cut": in the rerun's 20 it was
  32–57 ms; 29–83 ms is with the 100 `lost-keep-alive` runs. Say which set.
* **n1 (pre-existing, outside this change).** `tcp` failed its 100 ms "nothing read after the cut" margin in 1 of 5 with
  the second table side by side (176 ms), 5 of 5 with all 16 cases at once (295–596 ms), and passed 5 of 5 alone at
  both `c3d531cf2e` and `901b19d2b4`: the host's load, not data over `lte`. Raw:
  [`rows/tcp-ipv6-parent-vs-fix.txt`](rows/tcp-ipv6-parent-vs-fix.txt). Its path (`src/tcp.rs`, unchanged since
  `44544c7df9`) does not reach this fix's code. No fix row here: it changes no figure of §8 or of this fix, and this row
  may append only a fix of its own subject. Simplest form for the row that gathers minors: judge by what the server's
  `lte` counted after the cut rather than by the time of the last read, or say in the README that the second table is
  run below saturation.

## What could be cut

Nothing found in the fix: the tick timeline is still the only source of the times, and the log counts the only source
of the two facts.

## Verdict

**Holds.** B1 and B2 closed, each assertion fails under its mutant, the figures recompute from the rows. m1, m2 and
n1 for the gathering row. Not merged (the queue file: nothing merged).
