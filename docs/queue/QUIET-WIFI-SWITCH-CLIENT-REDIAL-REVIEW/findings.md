# QUIET-WIFI-SWITCH-CLIENT-REDIAL-REVIEW: findings (2026-12-26, blind)

Reviewed `claude/quiet-wifi-switch-client-redial` at `f43824f9d` (draft PR 976 into `claude/reconnect-move-by-case`,
base `e7ea56ac5`) against the row's brief and `docs/native/evidence/reconnect-after-a-loss.md` §10–§11.
This container: `cargo test --release` in `lab/switch-client` (Linux, loopback relay). No emulator run, no gate.

## Verdict

No blocker. **Ready to merge: `claude/quiet-wifi-switch-client-redial`, `f43824f9d`** (into `claude/reconnect-move-by-case`; not merged here, by the row).

## Checked

* **Pre-registration** (measured, from git and the API): §10 at `2bef6b464` 08:23:01 UTC, the workflow at `265ff8a09`
  08:23:18, CI run 51921315210 created 08:23:22 on `265ff8a09`, success. The page came first.
* **The rows are what §10 says**: kind `silent`, three arms by two cycles, rounds 0–14; the workflow differs from
  `reconnect-move-by-case.yml` only in its name, branch, `kind: [silent]` and the dropped mode-file job.
* **Recomputed** (`by_case.py read` on the committed dir; output equals the committed `read.jsonl`): 43 counted Rust
  tries, 0 failed. Six Rust fills (002, 044, 087 reconnect; 016, 071, 088 move) log `closed conn=0 timed out` at
  33.03–33.07 s, `change closed` in the same microsecond, `dial conn=1` 0.7–1.3 ms later, `end done` at 45.54–45.58 s,
  `twice` 0.55–0.58 MB. Cell verdicts as §11 states.
* **Tests** (measured here): 32 of 32 pass; 2 of 6 full-suite runs failed `a_frame_slower_than_the_silence_is_no_change`, which
  passed 3 of 3 alone (m3).
* **Mutants** (each a full-suite run):
  * the rule out (`|| self.owed()` removed): the new test fails;
  * Migrate's `&& !lost` removed: the new test fails;
  * `self.owed()` → `true`: a review probe fails (below). With the branch as is it passes: **a close with nothing
    owed does not dial.** Probe: pace, frames 0–2, `--ahead 0`, `--pace-ms 1500`, `--idle-timeout-ms 300`, OS trigger;
    asserts one `closed conn=0 timed out` and no `dial conn=1` ([`probe.patch`](probe.patch), not pushed to the branch).
  * Reconnect's `&& !lost` removed, and Mode `None`'s new re-dial removed: no test of them fails (m1; the first run's one failure is m3).
* **Nothing outside the brief**: `lab/switch-client` (3 files), the new workflow, the evidence and its rows, the line doc.
  `TransportConfig::default()` with only `max_idle_timeout` set keeps quinn's defaults (30 s, the default unchanged).
* **The simpler form**: (1) is the brief's simplest; `redial_asking_again` factors the existing tail, no flag added
  but `--idle-timeout-ms` for the test.

## Minors (no fix row: none is a cost a reader, the server or the network pays; they gather at the end)

* **m1** Two new branches have no test: Mode `None` now re-dials a lost connection, and its doc in `main.rs` still says
  "Nothing done on a change"; Reconnect's `&& !lost` (an OS change arriving after the close) is unexercised. Neither
  is an arm of §10's decision.
* **m2** Counts in §11 and the row's Result: "the 31 other Rust tries" is 37; the page failed 5 of **11** reads and
  9 of **10** fills; voids are 26 (Rust 17, page 9), not 21. No verdict moves.
* **m3** `a_frame_slower_than_the_silence_is_no_change` is timing-sensitive under the full suite's load (2 of 6 full
  runs, one the Reconnect mutant's, which its migrate run does not reach); predates this branch (theory: it asserts a frame takes over 600 ms through the slow relay).
* **m4** (theory, predates the branch) Under the OS trigger a pace whose connection idles out with nothing owed
  then fails its next ask's write and waits to the time limit; the fixed-pace reader here never idles 30 s, so no
  run is touched.

## For the owner, in plain words

The fix does what it says: when the test client's connection times out while pictures are still owed, it opens a new
one and finishes, and when nothing is owed it leaves the closed connection alone. I reran its tests, broke the rule on
purpose to see the test catch it, and recomputed the rerun's numbers from its raw rows; they hold, with three counts in
the write-up slightly off that change no conclusion. It is ready to merge into its parent branch.
