# NATIVE-C0-FILL-MOVES-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/native-c0-fill-moves` `945019754`, draft PR 860 into
`claude/native-keep-alive-late-route` (`2448c66c7`, unchanged since the branch left it; the merge is clean). 2026-12-25.

## What was attacked first, and what held

* **The old build reproduced the deaths on the same runner** (*measured*, read from the rows, not the page). CI run
  51696963328 has one job (`cell`, one runner, 00:50:27–02:48:53 UTC); `host.txt` is one machine (AMD EPYC 9V74, 4 cores).
  `order.tsv` is exactly `random.Random(20261225)`'s shuffle of the five builds in the workflow's `--builds` order, 20
  rounds (recomputed), and `runs.tsv` holds the same 100 (round, build) pairs. `old` ended `done` in 2 of 20, inside the
  page's prediction (at most 2) and its threshold (at most 9). Held.
* **The change named is the cause, not the machine.** Every build ran interleaved on that one runner, so the machine is
  common to all five. `new` and `new-nopatch` have the same `switch-client` (sha256 `1b371695…` in `trees.txt`) and
  differ only by the one word `sed` removes from `w-nopatch/scripts/patch_crate.sh` (`trees.txt` line 2); the patch is
  applied by `patched/quinn-proto/build.rs`, so the word reaches the build, and the server binaries differ
  (`0fbf3081…` vs `70bc6f97…`). `new-nopatch` 0 of 20 against `new` 20 of 20 on one runner names the patch. Held.
* **Pre-registration.** `b22b2cdf4` 00:38:06 before attempt 1 (run 51695380216 created 00:38:19); the amendment
  `ef3865af5` 00:50:20 before the counted run (created 00:50:24). The amendment changes the harness (the port wait, the
  capture), not an outcome threshold or prediction (`git diff b22b2cdf4 ef3865af5 -- docs/native/evidence/c0-fill-moves.md`).
  Attempt 1's one run is kept apart and not counted. Held.
* **The rows are what the page says.** `fill_moves_rows.py` rerun on `runs.tar.gz` here gives `runs.tsv` byte for byte.
  Counts recomputed: 2, 20, 20, 3, 0 of 20; 55 dying runs. In every dying run the client capture is empty (24-byte
  header) and, independently, the router's `r-srv` capture holds no datagram from `10.2.0.2` in any of the 55 and at
  least one in each of the 45 moves: the "no send from `cell`" is not a dead capture. First-send ranges and receipt
  gaps match the table (23–25 and 83–95 in `new`, 82–96 in `old-client`, 25–28 in `old-server`; gaps 80.4–81.0 ms).
* **Tests and mutants.** `phone_test.py`, `fill_moves_rows_test.py`, `keep_alive_rows_test.py` pass. Mutants redone here:
  `phone.py`'s fill rounds given `arms` (fails 3 checks), the condition inverted (fails 3), `fill_moves_rows.py`'s `CELL`
  set to Wi-Fi's address (fails). Comment budget ok; every line doc within 12 288 bytes. `scripts/gate.sh` cannot run in
  this container (no `client/transport/wasm/pkg`), and no CI ran on PR 860 (its base is not `claude/release-v0`).
* Sitting 3's arithmetic (ledger `f5c0dff6a`): 12 rounds × (2 pace × 2 arms + 1 fill × 3 arms) = 84 cycles; × 56 s =
  78 min, + 28 min of host steps = 106 min; 48 × 16–33 MB + 36 × 34 MB = 2.0–2.8 GB. Right.

## B1 (blocker): the verdict is applied to a server N does not run

The page's rule (line 30, *pre-registered*): C0 fill rounds return "only if `new`, the build N runs, moves". `new` is
`b231eb140`, but N does not run it. Sitting 3 (`docs/queue/PHONE-SHORT-SITTING/page.md` on the ledger) serves
`up dbts_a1 --raw-quic` from B5, "the server image of sittings 2–4: … `0e3174c89`", whose
`scripts/patch_crate.sh` reads `quinn-proto) VERSION=0.11.19 WHAT="probe-every-space reply-repeated-initial"`: the
`old` server's list, without `bbr-min-rtt-from-start`. `ad291e2c1` is on neither `main` nor `claude/release-v0`
(`git merge-base --is-ancestor`), only on the `native-keep-alive-late-route` line. By this page's own rows a server
without the patch kills C0's fill in 37 of 40 (`old-server` 17, `new-nopatch` 20), so Sitting 3 as corrected would
spend its 36 fill cycles' 12 C0 ones (about 11 min and 0.4 GB, *derived* from the page's own sizes) on an arm the
emulation says dies, and would read their deaths as the phone's. The correction's clause "on a server built at a
commit whose `scripts/patch_crate.sh` lists that patch" names a condition the sitting's own build list does not meet.
Also, the sitting says to run `phone.py` "from `claude/native-keep-alive-arm` … or the branch it merges into", whose
`phone.py` has no `--fill-arms` (`grep -c` 0): the command as written stops at argparse.

*Fix, simplest first.* The page's "the build N runs" corrected in place (*was* …): N's sitting 3 runs B5 (`0e3174c89`)
and B6's client, the server without the patch, so by the pre-registered rule N keeps no C0 fill round until its server
carries `ad291e2c1`. Sitting 3 back to 72 cycles, about 95 min, 1.6–2.4 GB, no `--fill-arms`, with one line: C0 fill
rounds return with `--fill-arms D1,E-os,C0` (84 cycles, about 106 min, 2.0–2.8 GB) when B5 is replaced by an image
built at a commit carrying the patch, and `phone.py` from a branch that has `--fill-arms`. The one line of
`migration-arms-emulated.md` and *NM* §5.3 says the same. Only if such an image already exists in the run sheet, name
it as B5's replacement instead.

## Minors (none blocks; wording and checks)

* **m1.** "Why", line 128: "with it, 37 of 40 are in the second" group; the rows give 35 of 40 (`new` 17, `old-client`
  18; 5 of the 40 sent at 23–25 ms). Theory paragraph only; corrected in place with B1.
* **m2.** `patch-check.txt` shows only that the test fails on the `nopatch` tree; that it passes on the `new` tree (the
  positive control) is not run in the workflow. The differing server hashes and the build script make it near certain,
  not shown.
* **m3.** Scope of "the patch is the cause": shown necessary on `b231eb140`'s server (`new-nopatch` dies); not shown
  sufficient on its own (the `old` server with the patch alone was not built). The verdict's wording "within it the
  quinn-proto patch" is within the pre-registered table; the scope line could say *necessary, on that server*.
* **m4.** The plain words call it "the server's congestion-control fix from 12-23" without saying it is on no release
  branch yet; B1's correction should reach that paragraph.

Not ready to merge: B1. Fix row NATIVE-C0-FILL-MOVES-FIX and its review appended.
