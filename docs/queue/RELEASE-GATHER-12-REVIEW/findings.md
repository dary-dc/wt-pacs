# RELEASE-GATHER-12-REVIEW: findings (2026-12-26)

Blind review of PR 994, `claude/release-gather-12` at `e26bc7383` (draft into `claude/release-v0`, on #975's `68364e04b`, which holds #972's `26597eb66`). The reviewer wrote none of it. Not merged.

## What was checked, and how

* **Each part is its reviewed commit.** The 15 `--no-ff` merges' second parents are the commits the brief names (921 `8698bdb58`, 930 `bc1984871`, 979 `c63ecd139`, 932 `c5908dd32`, 917 `bbac7615d`, 890 `527deebdb`, 927 `2ea0c3438`, 958 `775e1cb93`, 922 `6faa7cbba`, 898 `e7e06bffe`, 973 `e526f0f5a`, 969 `a2919e4d5`), and for 924, 985, 988 the commits their reviews named "ready to merge" before the row started (`f8dee678c` 13:08, `cfde4f06b` 13:06, `980f66ce4` 13:13 UTC; the row claimed 13:23). Every PR's head today is that commit (917's is `aeb70bfc3`; none of its commits after `bbac7615d` is in the tree).
* **Every conflict resolution read** against `git merge-tree --write-tree` of its parents: 921 (test summary line, the survival README's arms), 930 (two import lists), 917 (ADR sections reordered, text unchanged), 890 (RECYCLE dropped, JUMP and `__wtpacsAsks` kept; `lab/native-gain/native_gain.py:82` reads the latter), 922 (`--peer-ack-every` beside `--packet-threshold`/`--time-threshold`, all under `lab-levers`; `TransportTuning::default()` keeps all three `None`; `lab/recv-cost/run.py` is byte-equal to 922's), 898 (native §Open 7 joined: 898's sourced theory, 922's measured macOS numbers unchanged), 973 (two test methods kept), 924 (`recycle()` and `recycledAt` gone with 921, `mayHaveMoved()` kept, 924's `answerAll(made)` replacing the other). No default and no result changed.
* **979 left out cleanly.** A counterfactual tree (921 + 930, then 924 merged with no 979) differs from the tip's `downloader.js` and `downloader.test.mjs` only inside the conflict hunks, resolved as the tip does. `docs/client/evidence/a-frame-lost-in-an-outage.md` equals the base's; `docs/ARCHITECTURE.md`'s changes are 921's and 924's; 979's workflow and lab dir are gone.
* **Nothing the brief leaves out is in the tree:** 0 commits of 986 (`claude/host-serves-probe-page`), 987 (`claude/frame-buffer-reuse`), 959 or `claude/clean-ups-of-three`.
* **The four non-merge commits** read whole: line docs trimmed; `main.rs`'s parse test names each flag once; the minors (K0 range, outage page's void count, a comment); the outage page restored.

## Reruns (a 4-core cloud container; behaviour only, no time quoted)

* `cargo test` in `server/`: default build 198 passed + 11; `--features lab-levers` 223 passed + 12. All 30 `client/**/*.test.mjs` pass. Lab tests of every lab dir the PR touches pass (controller-tests, devices, native-gain, scripts, session-survival). Comment budget ok; every line doc within 12 288 bytes (largest 12 237).
* **Mutant** on 924's conflict: `check` back to `watch()` in `downloader.js` turns the downloader suite red ("no connection type, check during the session: quic,tcp, expected quic,quic,tcp"); restored.
* `scripts/gate.sh --quick --brief` stops at its prerequisites (no WASM build here; nothing installed): `gate.log`. **CI**: run 51956887690 on `e26bc7383` green (gate product, lab, native; deploy; parts; gate-passed).

## Findings

No blocker.

* **m1** (minor, docs only): the PR body defers two corrections to "the next edit": 921 m2 (two evidence pages still speak of the recycle in the present) and 988 m1–m7 (figures on the deploy page that change no conclusion). `CLAUDE.md` §Docs corrects such text in place; by this file's rules it is for the row that gathers minors, not a fix row.
* **n1**: `__wtpacsAsks` in `lab/session-survival/page.js` has no test of its own; only `native_gain.py` uses it.

ready to merge: claude/release-gather-12, e26bc7383
