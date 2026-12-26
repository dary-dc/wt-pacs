# DEFECT-HUNT-SERVER-2: the server, the ingest and the deploy since 12-22, read for defects

Read 2026-12-26 at `claude/release-gather-13` `f85ee6319`. What changed since DEFECT-HUNT (`aa8e4958e`) was read first
(`git diff aa8e4958e...f85ee6319` over `server/`, `common/`, `ingest/`, `carrier/`, `deploy/`: 102 files), then the parts those
changes touch. The server was read here. `ingest/`, `common/`, `carrier/` and `deploy/` were read by a subagent in a worktree.
Every test it wrote was run again here on the branch, seen failing, and seen passing under its saved fix.

**A defect counts only with a failing test.** The tests are on `claude/defect-hunt-server-2` (`98d3f47c7`). A Rust test is
`#[ignore = "defect: …"]` and runs with `-- --ignored`. The Python test runs only under `DEFECTS=1`. The gate stays green.
For each defect the smallest fix was applied, the test seen passing with the rest of its suite green, and the fix
reverted. Nothing in the product changed. **No fix here**, as the brief says: the review appends the fix rows.

**Decides: does gather 13 go in with a known defect?** Yes, with one that matters, S4: on a series with an exact file, one
session can make the server read frames into memory without bound. The rest are should-fix or low. The review decides
the fix rows. My recommendation is that S4's fix row comes before any deploy reachable by strangers.

## The 12-22 findings at `f85ee6319`

All eleven defects are fixed. Each one's test now runs in its suite and passes:

* ingest I1 to I4: PR 620 (`febdd979b`);
* client C2 and C3: PR 621 (`7d71e608e`);
* S1, S2, S3, C1 and C4: PR 636 (`2d98e7fb4`).

The receiver suite is green (53 passed). So is the server's: 198 passed, 6 ignored. Of the six ignored, two are this
row's tests and four need IPv6, which this container lacks.

The fifteen suspicions, where they stand:

* **Proved here:**
  * `check_frames` with a short `digests.frames` list (I5);
  * two receivers on one root (I7);
  * an `unplace` error that replaces the original one (I8).
* **Still stand, not proved:**
  * `writer.rs` `f.len() as u32` at 4 GiB (now `:112`, `:68`, `:22-23`): a proof needs a 4 GiB frame;
  * `from-parser` `group.rs:19` keeps the last copy of a repeated tag where the receiver keeps the first;
  * `htj2k.rs:43` `w*h*comps` in `u32`.

  Neither `from-parser` suspicion can be shown here: that crate links `ingest/tools.sh`'s build, which this container
  does not have.
* **Covered by a fix:** the Instance Number update. The I4 fix refuses that kind of update by name.
* **Unchanged and still theory:** the server's fill rank counter is per session (`link.rs` `Media::fills`).
* **Not re-read:** the client suspicions. They belong to DEFECT-HUNT-PAGE-2.

## Confirmed, worst first

The smallest fix is in the last list of each entry.

### S4, must-fix: memory without bound beside an exact file

* **Where:** `server/src/transport/link.rs` `Media::send`, the `ask && exact_from.is_some()` branch.
* **What goes wrong.** Beside an exact file, each exact ask is written by a spawned task that holds the frame's body
  until quinn has taken it. The loop goes straight on to read the next ask, and nothing bounds the tasks.
  * A client can open streams freely and give each one little credit. It can also sit on a slow link.
  * Either way, the server reads one more frame into memory for every exact ask the wire has not taken. The pool
    allocates whenever it is empty (`frame_pool.rs` `take`).
  * Repeating an ask reads the frame again. So one session, from one address, can grow the process until the
    session ends, and every reader on the host pays. This is derived from the code; no memory was measured.
* **Test:** `server.rs` `exact_frames_read_and_unsent_are_bounded`. It fails with `64 of 64 exact frames read and held
  unsent, past 8`. The client grants 10 000 uni streams and a 1 KiB stream window.
* **Smallest fix:** before spawning, `while self.acks.len() >= ASKS_AHEAD { self.acks.join_next().await; }`. With it,
  all 10 exact-file tests pass, including the view ask behind a held exact write. It removes nothing.

### A1, should-fix: dials that never answer bound a reader's address again

* **Where:** `server/src/transport/admission.rs` `admit`. Its `crowded` counts every place taken, handshake or not.
* **What goes wrong.** The 12-25 change applies the per-address bound only once half the places are taken, so that
  readers behind one hospital or office address are not refused at their 17th page.
  * A place is taken at a dial's first packet and held to the idle timeout. That is 30 s for a dial that never answers
    (`docs/WIRE.md` §How many sessions a server admits).
  * So Initials whose answers never arrive count toward "crowded". At the defaults that is 128 of them, at most 8 from
    each unproved address (16 addresses). Their source addresses can be forged, because nobody has to answer.
  * About 4 Initials a second keep the server crowded, about 5 KB/s (derived). While it is crowded, the shared address
    is cut back to 16 sessions, and every new dial pays a Retry round trip.
* **Test:** `server.rs` `dials_that_never_answer_do_not_bound_one_address`. It uses 64 places in all and 16 per address.
  32 dials go out from 127.0.0.2 to .5 through relays that drop every answer; then one address makes 17 sessions.
  It fails with `a 17th reader behind one address refused: 32 dials that never answered made the server crowded`. The
  same 17 sessions are admitted without the silent dials.
* **Smallest fix:** the half that makes the server crowded counts only places whose handshake has completed. Add
  `Admitted::established()`, called after the QUIC or WebTransport handshake and at a WebSocket's admission; the bound
  in all still counts every place.
  * With it, this test and every server-level admission test pass.
  * The four `admission.rs` unit tests that call `admit` alone must call `established()` too, because the meaning
    changes.
  * It removes nothing; it moves one counter.

### I5, should-fix: a bundle short of frame digests is stored

* **Where:** `ingest/receiver/src/lib.rs:407-430` `check_frames`.
* **What goes wrong.** A series package whose bundle has fewer `digests.frames` entries than frames is stored. Every
  later addition is refused by the merge, so the series never grows, and the client is served a digest list one short.
* **Test:** `test/defects.rs` `a_bundle_with_a_frame_digest_missing_is_refused`. It fails with `a bundle with 1 digest
  for 2 frames was Stored`.
* **Smallest fix:** when `digests` is present, require `declared` entries in `digests["frames"]`.

### I7, should-fix: two receivers open one root

* **Where:** `ingest/receiver/src/lib.rs:90-92`.
* **What goes wrong.** The lock file is `incoming/.lock`, so a receiver started on the same root with another
  `incoming/` opens beside the first. The ADR says one writer (`docs/adr/pacs-receiver.md:162`).
* **Test:** `defects.rs` `a_second_receiver_on_one_root_is_refused`. It fails with `a second receiver opened … beside
  the first`.
* **Smallest fix:** also `try_lock` `root/.lock` and hold both.

### D1, should-fix: one oddly typed report stops the device count

* **Where:** `deploy/visit_devices.py:13-22`.
* **What goes wrong.** The server keeps any JSON object of schema 1 to 7 (`reports.rs` `wanted`). A report whose
  `visit` is a list, or whose `sent` is text, raises `TypeError` outside the `try`, and the whole count stops. The
  script promises that unparsable lines are left out.
* **Test:** `deploy/visit_devices_defects_test.py`. It fails with `TypeError: unhashable type: 'list'`.
* **Smallest fix:** inside the `try`, check each field's type.

### I6, low: waiting revisions taken in name order

* **Where:** `ingest/receiver/src/lib.rs:127-139` `pending`.
* **What goes wrong.** Revisions 9 and 10 of one unit waiting together are taken in name order, and `U.10…` sorts
  before `U.9…`. So 10 is refused as a gap, and a resend of it goes to quarantine. It is low because the sender waits
  for each revision before it sends the next.
* **Test:** `defects.rs` `revisions_waiting_together_are_taken_in_revision_order`. It fails with `Refused("revision 10 …
  after stored revision 8")`.
* **Smallest fix:** sort by `(unit, revision)` parsed from the name.

### I8, low: a failed undo replaces the refusal's cause

* **Where:** `ingest/receiver/src/lib.rs:298`, and `:305-307` on the verify path.
* **What goes wrong.** `self.unplace(&placed)?` makes the undo's error the outcome, and the cause is lost. The serving
  tree's state after a failed undo is not tested here.
* **Test:** `defects.rs` `a_refusal_whose_undo_fails_names_its_cause`. It fails with `refused for "No such file or
  directory (os error 2)"`.
* **Smallest fix:** keep the cause and add the undo's error as context. The verify path is owed the same.

## One client, one address: what it can make the server hold

Derived from the code at `f85ee6319`; nothing here was measured.

* **Sessions.** While the server is uncrowded, one address can hold up to half the places: 128 by default. It holds
  them for as long as it keeps them alive, because a session has no lifetime, only the 30 s idle timeout of silence.
  Once the server is crowded, a reader behind that address is refused past 16. This is the 12-25 design
  (`docs/WIRE.md`); A1 shows that silent dials from any address bring that cap back.
* **Memory.** One session on a paired series can hold memory without bound (S4).
* **Visit reports.** A flood from many addresses spends the day's 64 MiB cap, and the readers' reports after it are lost
  that day. `docs/adr/telemetry-in-production.md` §10 already accepts this. Derived: one IPv6 /56 is 256 addresses, each
  with a burst of 5 reports of up to 16 KiB, and spends the cap in about 6 minutes.

## Suspicions, not proven

**Server:**

* `server.rs` `handle_incoming` sets no deadline between the QUIC handshake and the WebTransport CONNECT, or the raw
  session's control stream. The WebSocket has its 10 s `HANDSHAKE`. A client that keeps the connection alive holds the
  place either way, so this changes nothing a hostile client can already do.
* `link.rs`: an exact frame's spawned write drops its error (`if let Ok(None)`). The next `open_uni` fails the session
  instead, so nothing is lost but the log line.
* `server.rs` `endpoint_config_from`: the restart's reset keys derive from the TLS private key. A certificate renewed
  with a new key, the usual renewal, ends the reset across that one restart. This is scope, not a defect.

**Ingest and carrier (the subagent's):**

* The carrier's `handoff.rs` expects verdicts the receiver does not write: `committed` and `refused retry|final`
  against `stored`, `refused` and `quarantined`. The two are not wired yet, but `carrier/README.md:38` says they are.
* The receiver answers a transient fault of its own, such as `ENOSPC` or a busy database, as `refused`, and on resend
  as `quarantined` (`lib.rs:189-311`).
* `run` stops at the first error, so every package waits behind a persistent fault (`lib.rs:119-124`).
* `series-bundle` `format.rs:43-58` does not refuse overlapping or out-of-order index entries.
* An upload record from the carrier's earlier format is now `InvalidData`. No carrier has run, so this is moot today.

## Fixtures and limits

* **What was run:** unit and loopback tests only.
  * Server: synthetic SBND bundles of 1 to 8 frames, each about 64 KiB plus up to 8 KiB. wtransport clients on
    127.0.0.1, and one-way UDP relays from 127.0.0.2 to .5.
  * Receiver: its test packages.
  * `visit_devices.py`: hand-written report lines.
* **What was not run:** no browser, no phone, no lab host, no measured memory or time. The io_uring path was not
  exercised.
* **Not read, or only partly:**
  * `server/telemetry/` and `bounded_classify.rs` are feature-only and were read only where the default build reaches
    them;
  * `lab/`;
  * `client/`, which belongs to DEFECT-HUNT-PAGE-2.
* **The gate:** `scripts/gate.sh --quick --brief` stopped at its prerequisites here (`client/transport/wasm/pkg/` is not built, its build needs a wasm target this container lacks, and a worker installs nothing; log `gate.log` beside this page). Run instead at `98d3f47c7`: `cargo test` for `series-server` (198 passed, 6 ignored) and `pacs-receiver` (53 passed, 4 ignored), each defect test with `--ignored` (all fail), the Python test with and without `DEFECTS=1`, `scripts/comment_budget.sh` (ok), the line-doc size step (every line doc within 12 288 bytes). CI did not run.

## For the owner, in plain words

The defects the hunt of 12-22 found are all fixed, and their tests pass. Reading what changed since then turned up seven
new ones, each pinned by a test that fails until it is fixed. Nothing in the product was changed.

**The one that matters is in the server.** When a series has its exact copy beside it, one viewer can ask for the
exact images faster than it takes them, or on purpose, and the server keeps reading them into memory with no limit.
Everyone else on the server would pay for it. The fix is a few lines: let only a handful of those images wait at once.

**The second is in the server's admission.** On 12-25 it was changed so that many readers behind one hospital
address are not turned away early. Someone sending a few unanswered connection attempts a second, from addresses that
need not be real, undoes that change: the hospital is held to 16 sessions again.

**The rest are in the ingest and the deploy tools:**

* a series stored with one image's checksum missing, which then can never grow;
* two receivers allowed on one store;
* two waiting revisions taken in the wrong order;
* an error message that hides the real cause;
* a deploy script that stops counting devices at the first odd report.

A review now re-runs these and writes the fix rows. No decision is asked of you.
