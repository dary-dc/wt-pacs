# SWITCH-CLIENT-KEEP-ON-LOST-REVIEW: findings (2026-12-26)

Blind review of draft PR 949, `claude/switch-client-keep-on-lost` at `1c955b835`, into `claude/release-v0` (parent
`f238db911`). Not merged (the row says so). Which of this branch and PR 945 (RECONNECT-KEEPS-DEAD-WIFI) is kept is
RECONNECT-KEEPS-DEAD-WIFI-REVIEW's choice, not this row's; it had not been made at 01:26 UTC.

Fixtures and limits: this container, loopback only, debug build; `lab/switch-client`'s own tests (8 frames of 8 MiB for
the new test). Loopback cannot lose a route and has no Android network, so nothing here shows the change on a device or
an emulator. No time here is a phone's.

## Rerun (measured, this container)

* `cargo test` in `lab/switch-client` at `1c955b835`: 26 passed, 0 failed, three runs in a row (12.1–12.5 s each).
* The new test, `a_loss_after_a_make_before_break_keeps_no_frame_on_the_old_connection`, cannot compile at the parent
  (`Signal::Lost` does not exist there). The parent's behaviour (nothing reacts to the loss) is mutant M1 below: it fails.
* Diff: `lab/switch-client/src/{path,run}.rs`, its README, `docs/lines/native.md`. Nothing in `server/` or elsewhere.
  `docs/lines/*.md` within 12 288 bytes on the branch merged onto `claude/release-v0` (`client.md` 12 273, the largest).

## Mutants (redone, measured)

| | mutant | fails |
|---|---|---|
| M1 | `lose_old` writes its row and does not retire (the parent's behaviour) | the new test |
| M2 | a fill's kept frames asked one by one again | the new test |
| M3 | the rtnetlink check `!routed(server, old.path)` replaced by `false` | **nothing: 26 of 26 pass** |
| M4 | an arrival (`Appears`) also retires the old connection | `a_reconnect_beside_a_live_old_path_lets_the_old_connection_finish` |
| M5 | `routed` drops the network mark | `a_path_routes_while_its_address_and_network_do` |

An arrival still makes before it breaks (M4 shows the arrival test guards it; it passes at the head).

## B1 (blocker): CI's gate is red on PR 949, from this change

Run 51877154280 at `1c955b835`: `gate (product)` fails at `python3 scripts/check_links.py`. Locally at the head and on
the branch merged onto `claude/release-v0`, the one line it adds (quoted from the script's output):

    PATH lab/switch-client/README.md:41: `docs/transport/evidence/native-transport-arms.md`

The README names a path that exists only on PR 925's branch. The parent's CI gate was green. Fix: name it beside its
branch or commit as `scripts/check_links.py` line 16 allows ("A path that no longer exists may be named beside the
commit, tag or word that says so."), or drop the pointer.

`gate (lab)` fails too, at `transport::server::tests::a_server_that_cannot_listen_fails_with_its_own_error`
("Address already in use (os error 98)"): `server/` is untouched by this PR and the parent's lab gate was green, so this
is read as a port flake, not this change (not rerun here).

## M1 (major): the line that reads the loss from rtnetlink is untested

The new test sends `Signal::Lost`, which calls `lose_old` directly; the product line in `Signal::Netlink` that calls
`routed` on the kept path is never run by a test (mutant M3 survives). The author's Result says so. A seam closes it,
tried here (measured: 26 of 26 pass with it, and M3 then fails the new test): the test-only `Lost` marks the kept path's
network unroutable and goes through the rtnetlink branch instead of calling `lose_old`:

    Signal::Lost(at) => {
        if let Some(old) = &mut self.old {
            old.path.network = Some(100);
        }
        Box::pin(self.on_signal(Signal::Netlink(at, "route"))).await
    }

(Off Android no network can be set, so `routed` is false, as the path test already relies on.)

## Minor

* m1 (theory): the loss re-asks a fill from its first owed frame on the new connection, which restarts the new
  connection's fill there; frames already begun on it after that frame are sent again. The new test does not read
  `twice=`. Bytes per byte needed at a loss are not measured on this branch (PR 945's cell measured 1.006× for its form).
* m2 (theory, as the author says): that Android's `connect` on a socket bound to a network with no route fails is not
  shown; if it does not, the `del_addr` that follows 0.1–2.5 ms later (the rows on file) makes `routed` false at the next
  rtnetlink message anyway, since every message re-checks.
* m3: `docs/lines/native.md` drops "with its sha256" from the aarch64 client's line to fit its size; a wording minor.

## Simpler form

PR 945 fixes the same defect by asking every owed frame on the new connection at the dial, removing code, at up to one
frame sent twice when Wi-Fi only appears (its derived cost). This branch keeps make-before-break for an arrival and adds a
path per kept connection, a check per rtnetlink message and a test signal. Which earns its place is the choosing
review's call.

Raw: none beyond the test output summarised above (the suite prints no rows to keep).
