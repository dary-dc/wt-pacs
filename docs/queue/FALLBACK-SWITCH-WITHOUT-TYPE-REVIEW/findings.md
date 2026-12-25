# FALLBACK-SWITCH-WITHOUT-TYPE-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/fallback-switch-without-type` `6ed4935fe` (PR 924, draft into
`claude/release-v0` `f238db911`), 2026-12-25. Host: a cloud container, 4 cores, Node 22.24.0; times below are this host's
only, quoted between runs on it.

## Claims rerun

* **The new test fails on the release (the brief).** `downloader.test.mjs` of `6ed4935fe` against `f238db911`'s
  `downloader.js`: 2 failed, exactly `no connection type, online during the session: quic,tcp` and `... check ...: quic,tcp`
  (*measured*). As the Result says.
* **Mutants redone** on `6ed4935fe`, the failures other than the leak of B1 counted: `online` not recorded → 1 (`online`);
  `check` only watching → 1 (`check`); `offline` only watching → 3 (`offline`'s three cases); `mayHaveMoved` recording
  nothing → 4 (`check` and `offline`'s three); the record never cleared in `resume` → 8. Every mutant fails (*measured*).
* **The WebKit rows recomputed** from `lab/fallback-switch-without-type/rows/51846967823-*.jsonl`: 18 rows, every page 40/40
  exact and ended on the WebSocket; `return` 2 sessions and 2 re-dials in 6/6, `return-release` and `quiet` 1 re-dial in
  6/6; every return `seen: [hidden, visible]`; `navigator.connection` "undefined" 18/18; the two macos-26 rows with
  `sessions: 2` and `resumes: 1` are the stray ports the Misses name. The protocol `6ab0d7884` (20:38:57) precedes run 1's
  commit `47e1186a0` and run 2's `ee9333834`; the run-1 harness fix leaves arms, order and predictions unchanged. Matches.
* **The workflow** obeys §CI machines: a push to this branch only, `contents: read`, no secret, actions pinned by the
  commits `gate.yml` uses. No existing workflow changed.
* **Nothing outside the brief changed**: `downloader.js` (+13 −7), its test, the design and architecture lines, the
  evidence section, the line doc, the lab harness and its rows. Comment budget ok. Merged `--no-ff` onto `f238db911` in a
  scratch tree: no conflict; `docs/lines/transport.md` 12 273 bytes (≤ 12 288); `scripts/gate.sh --quick` stops at its
  prerequisites (no WASM pkg); `consumer.test.mjs` ok.
* **Simpler form looked for**: none simpler. `mayHaveMoved` is the old `offline` handler named and shared; no flag, no
  per-browser branch. The Chromium cost (a return or an `online` excuses one silence: one stall wait, 3 s, before the move)
  is stated in the evidence as *derived*: accepted.

## B1 (blocker): the branch makes the downloader suite fail on this host, from a leak the release already has

On this host the downloader suite of `6ed4935fe` failed in 5 of 6 runs, the branch merged onto the release in 1 of 4, the
release's own in 0 of 5 (*measured*): each failure is 3 checks `a world left a decoder owing a frame: decoder 1 answered
nothing in 10000 ms (lost 2 times)`. Cause (*measured*): the release's suite already leaves 19 decode deadlines armed (the
10 s `decodeMs`), from worlds of `aLateAckKeepsTheGroupsReference` and `aGroupBrokenMidwayIsDecodedAgainOnce` (armed at
about 3.27 s; indices 1, 1, 2) and of `anEndedFrameNothingWaitsOnIsAskedAgain` and later worlds (about 4.5 s and 5.7 s,
16 more): with an 11 s wait added before the release suite's exit, 19 fail. The release passes only because the suite
exits at about 13.0 s on this host; the new test (about 0.4 s) moves the exit past 13.27 s. CI's gate on `6ed4935fe` was
green (`gate-passed`, `gate (product)` success): a faster runner. The gate's result thus rests on the host's speed, and
any later test will turn it red. Fix: FALLBACK-SWITCH-WITHOUT-TYPE-FIX.

## Minors (none blocks; gathered by the row that collects minors)

* **m1.** The rows' `failures` hold "the WebGL2 context was lost" in 18 of 18 rounds, every arm, release included; the
  Result and the evidence do not name it. It is the virtual-GPU loss already in `safari-draws-the-release.md` (P3), not
  this change; a line in the run's Misses should say so.
* **m2.** `mayHaveMoved`'s pointer `websocket-fallback.md §C` names option C (the stalled-session rule); the reasoning for
  the change is in §Where the browser names no network.
* **m3.** The Result's "CI's gate did not run" is out of date: CI's gate ran green on `6ed4935fe`.
* **m4.** No fake test shows the Chromium side the evidence accepts (a typed connection, `check` then silence keeps one more
  WebTransport session); the behaviour is stated, not checked.

## Verdict

Not ready to merge: B1. The change itself is right by its brief: its test fails first on the release, every mutant fails,
the WebKit rows say what the Result says. Fix row and its review appended.
