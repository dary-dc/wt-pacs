# LIST-ONLY-W-DEFAULT-REVIEW: findings

Blind review (this session wrote none of the work), 2027-01-02, of `claude/ordered-list-only` `27eebeff2a..5eef317407` (PR 1110, draft, into `claude/release-v0`).

## Verdict: holds

## What was checked

* **The condition that gates (1)** (read). ORDERED-LIST-ONLY-TRIAL's page as corrected by FIX and FIX-2, with FIX-2-REVIEW ending "holds": at c55 (103 Mbit/s, 27.5 ms, 725 ms buffer), L6 − L2 is "**+174 [+46, +207] loss**" on FLICK and "**+172 [+22, +210] loss**" on JUMPS 2nd (page §4 table, quoted). Both intervals exclude zero, so 6 MiB lost to 2 MiB beyond the spread. c55 had 9 VOID visits of 300 (page §Where the host saturates), so this is not a cell the page excludes. The brief says that in this case (1) changes nothing. The builder changed nothing, which is right.
* **(1) untouched** (checked). `server/src/transport/tuning.rs:98` still has `UNDER_WAY = 4 * 1024 * 1024`, and its test still asserts `4 << 20`. `docs/WIRE.md` §What is under way still says "W, 4 MiB". None of them is in the diff. The brief's line "the docs say 6 MiB everywhere they said 4" therefore has nothing to check. 4 MiB is stated consistently.
* **The setting reaches quinn's send window** (read, at 4 MiB). `TransportTuning::send_window()` returns `UNDER_WAY` unless the lab sets another value. `to_transport_config` calls `tc.send_window(self.send_window())`.
* **(2) the test** (checked). The diff to `client/view/controller.test.mjs` is the same, blob for blob (`a5bfd4ba57..eecd66d5b2`), as `docs/queue/ORDERED-LIST-ONLY-RESEND-REVIEW/m1-test.patch`. Rerun: `node client/view/controller.test.mjs` gives 87/87.
* **Mutant redone** (checked). In `client/view/store.js` `want()`, I removed `if (!this.#wanted.has(i))`, so every wait is settled on any want. Result: 86/87, and "a step still wanted is still waited for" fails. Restored, it is 87/87 again.
* **Nothing outside the brief** (checked). The diff has only the test and `docs/lines/transport.md`: the date, plus one entry line that is accurate ("W 4 MiB: 6 lost at c55"). The line doc update is procedure step 7. The author and committer are as `CLAUDE.md` names, with no trailer.
* **Line doc size** (checked). I merged the branch onto `claude/release-v0` with `git merge-tree`: no conflict, and every `docs/lines/*.md` is ≤ 12 288 bytes (transport.md is 12 287).
* **CI on 5eef317407** (read). gate (product) and deploy are green. gate (native) and gate (lab) are red with E0599: `FodMsg::RequestFrame` / `StreamFrames` no longer exist, in `client/native/src/transport.rs:88,92`. They are red in the same way at `27eebeff2a`, and green on `claude/release-v0`'s tip. This comes from the lists-only build. ORDERED-LIST-ONLY-BUILD-REVIEW and its FIX listed it as "not ported". It is not this row's doing, and no new fix row is needed for a branch that is off by default and not merged.
* **Simpler form**: none. Leaving the code as it is, is the simplest form.

## Minors

None.

## Fixtures and limits

The verdict on W is the trial's: simulated links through one user-space relay, synthetic series, one 4-core container, Chromium headless, `bbr-bound`, ten rounds, no phone. The test is a unit test of the view controller with a rigged store. Its mutant covers only the one guard named above.
