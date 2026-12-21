state: done
started: 2026-12-21 14:52 UTC
heartbeat: 2026-12-21 14:59 UTC
by: 8z9aDu1r
outputs: findings in docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-REVIEW.md (74f223366); PR 583 not merged; FIX rows appended

## Plan

Decided by the brief: a blind review of PR 583 (`claude/network-change-split-tools` at cae490725 or later) against its brief
and its own Result; not merged. Steps, simplest first: (1) read the diff against `claude/release-v0` whole, and
`network-change.md` §6 for what measurement 1 needs; (2) check each option is off unless its query parameter is given and
the viewer's code paths are byte-for-byte untouched (diff of `client/` outside the lab keys, and the viewer passing none);
(3) check the clock claim: page rows (performance.now / Date.now pairs) and the phone log (epoch) on one base, or the offset
measured and how well; (4) run the tests it touches, then mutants of my own on each new branch of code; (5) the gate
(`--brief --log` to the ledger); (6) findings B/M/m/n in this file, fix rows appended for blockers. Rules out: merging; a timed claim.

## Findings

Read: PR 583 (`claude/network-change-split-tools` at cae490725, draft into `claude/release-v0`) whole, against its brief,
its Result and `claude/network-change-theory:docs/transport/evidence/network-change.md` §5–§6. Not merged.

**Blocker**

* **B1. `change=redial` does not dial when nothing is owed.** `networkChanged` calls `lost(true)`; `resume()` retires
  the session and returns before dialling when `wanted` and the owed asks are empty, so the dial waits for the next
  ask (`live()`). Shown: the probe `NETWORK-CHANGE-SPLIT-TOOLS-REVIEW/idle-redial-probe.mjs` in the PR's own rig prints
  `dials 1, closed [[1,1]]`. That is the state measurements 1–3 run in: a paced ask every 937 ms, and on 2026-12-10 no
  ask was in flight at any of the 16 switches (`network-change.md` §5). The brief asks "dial at once on `change`" and
  the README says it "resumes the session at once"; as built the arm is break-on-change, and its rows would charge the
  next ask with the dial. The PR's test covers only an owed ask. Fix: on a change under `redial`, dial even when
  nothing is owed (the new session adopted idle), and a test of the idle case, mutated.

**Major**

* **M1. `online` is untested as a trigger.** The README says "a `change` or `online`"; mutating `online` back to
  `watch`, or adding `offline` to the options, passes every test (`mutants.txt`). A test each.

**Minor**

* m1. `phone_net.py`'s commands are not checked: dropping `-v epoch` passes (the fake adb ignores its arguments), and on
  a phone every logcat row would lose `phone_ms`, the one field that puts it on a clock.
* m2. The `closed` row cannot tell the downloader's own close (`retire`, in the redial and recycle arms) from the
  network's: both resolve with code 0 and no reason in the headless rows. A row at the `close()` call would.
* m3. An unknown `change=` or `follow=` value runs as the baseline arm without a word: a typo mislabels a run. The page
  could refuse it.
* m4. A missing `adb`, or `adb shell date` past its 10 s timeout, raises: at start it stops the collector, later it ends
  the clock-check thread with no row, though the README says a command that ends leaves one.
* m5. `downloader.js` and `observe.js` point to `docs/transport/evidence/network-change.md`, which is on
  `claude/network-change-theory`, not on this branch or `claude/release-v0`; `check_links.py` does not read code.

**Notes**

* n1. The viewer is untouched: with neither key, `online` and `change` reach `watch()` as before, the transport file is
  read before each re-dial as before, and the dial's `catch` is now async (a failure surfaces one microtask later);
  `client/viewer/` is not in the diff. Each option is off unless its query parameter is given.
* n2. The clocks. Page pairs (`at`, `Date.now()`) at start and end put the page's clock on the phone's wall clock, which
  `logcat -v epoch` is on by theory (both the kernel's real-time clock; not seen on a phone). The worker's rows are on
  the worker's `timeOrigin`, the pairs on the page's: *measured* here, headless Chromium 158 on this container's
  Linux, 20 pings: worker minus page median 0.000 ms, max 7.85 ms (one ping, inside its own round trip); `Date.now()`
  minus `at` −0.9 to −0.1 ms (`worker-clock-check.cjs`). Not measured on a phone. `ip monitor` rows keep their own
  timestamps as text and carry only the host's receipt time.
* n3. On a phone the rows leave through `__wtpacsResult`, read by a driver not on this branch (the 12-10 sitting's
  `handover_am.py`, in the ledger).
* n4. The recycle guard `!resuming` survives its mutant: `recycle()` re-checks after its dial, so it saves a dial only.

**Gate.** `scripts/gate.sh --brief` stops at its prerequisites (no WASM client; `wasm-pack` absent, not installed):
`NETWORK-CHANGE-SPLIT-TOOLS-REVIEW/gate.log`. Run by hand on cae490725, green: comment budget, personal paths, the TS
client rebuilt to its pin and its tests, the downloader's and consumer's tests, `collector_test.py`,
`phone_net_test.py`, `plan.test.mjs`. `check_links.py`: 3 unresolved, the same 3 on `claude/release-v0`, none in this
diff. Not run: the contract, worker-safe and browser steps (they need the WASM build). No CI check ran on cae490725.

## Resume

2026-12-21 14:55 UTC: Read the whole diff of PR 583 (cae490725); tests green; probe: change=redial with nothing owed closes the session and dials nothing (B1 candidate). Next: own mutants in /tmp/claude-0/rv, the gate, findings in this file.
2026-12-21 14:52 UTC: claimed. Next: the brief.

## Result

Done: PR 583 (claude/network-change-split-tools at cae490725) reviewed blind, not merged; findings in this file's §Findings.
B1 (blocker): change=redial with nothing owed closes the session and dials nothing until the next ask (probe: 1 dial, session 1 closed) — the state measurements 1-3 run in; as built it is break-on-change, not "dial at once on change".
M1: `online` as a trigger untested (two mutants survive). m1-m5: phone_net's command arguments untested (-v epoch dropped passes); the own close indistinguishable from the network's in `closed` rows; unknown change=/follow= runs silently as baseline; a missing or hung adb raises without a row; two code pointers to a document not on this branch.
Checked: viewer untouched with neither key; each option off unless asked; clocks bridged by measured page pairs (worker-page skew median 0.000 ms, headless Chromium 158 on a Linux container, not a phone; logcat epoch on the phone's wall clock is theory).
Mutants of my own: 7 killed, 4 survived (mutants.txt). Gate stops at prerequisites (no WASM client, not installed); the steps it reaches by hand green; check_links' 3 unresolved are the base's. No CI check ran on cae490725.
Appended NETWORK-CHANGE-SPLIT-TOOLS-FIX and -FIX-REVIEW (not before 12-21 15:45).
For the owner: the new tools record what the brief asks and leave the viewer alone, but the "dial at once on a network change" switch only drops the old connection when the page is between questions, which is exactly when the phone runs measure; it would make that option look slower than it is. One fix row makes it dial right away, then the phone runs can use it.
