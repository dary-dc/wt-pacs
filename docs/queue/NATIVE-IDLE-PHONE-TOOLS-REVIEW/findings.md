# NATIVE-IDLE-PHONE-TOOLS-REVIEW: findings

Blind (this session wrote none of the work), 2026-12-26. Reviewed: `claude/keep-alive-idle-cell` `bbac7615d..dc9d70a05`
(PR 917, draft, into `claude/release-v0`), against the brief of NATIVE-IDLE-PHONE-TOOLS and its plan (`keep-alive-on-a-phone.md` §5).

## The brief's two claims

**The wait's resolution, shown on the emulator** (*measured*, run 51960381316 at `2b6331231`, rows
`docs/transport/evidence/keep-alive-on-a-phone/emulator-2026-12-26/idle/idle.jsonl`; behaviour only). Recomputed from the
eight rows: `polledMs` falls in three bands 50 ms apart (153.8–155.1 ms in 5 visits, 204.5–205.4 in 2, 255.4 in 1), the
poll's step; `waitMs` is spread off that grid (126.7, 134.1, 137.3, 141.3, 143.3, 182.3, 203.3, 248.2) and is under
`polledMs` by 1.2–27.1 ms in 8/8, under 50 in each, as the page says. *From source:* the stamp is `now()` when the visit's
thread takes the event (`Visit.kt` `take`), and the pump's `core.events(200)` is `recv_timeout`, which returns at the first
event (`lab/compose-app/core/src/lib.rs` `events`): no poll between. Shown.

**The charger given back on a failed visit.** The EXIT trap sends `dumpsys battery reset`; bash 5.2 runs it on a non-zero
exit under `set -e`, on SIGTERM and SIGHUP (checked here), not on SIGKILL. The shipped test's failed visit fails at
`install`, before that visit's unplug. Added here, not on the branch: `idle_failed_visit_test.sh` (`HERE=<checkout>/lab/compose-app/android bash idle_failed_visit_test.sh`: the shipped test plus a
failure at `am start` and at the radio read, both after the unplug): each run non-zero, its last adb call `battery reset`; 12 checks,
both pass. No visit failed on the emulator; `charger-after.txt` reads `AC powered: true` after the run. Shown, by stub.

## §Reviews for code

* Rerun: `idle_test.sh` 8/8 ok, `radio_test.py` 2 ok.
* Mutants redone, each caught: the EXIT trap's reset removed (2 shipped checks fail, and both added); the per-visit reset
  removed; the unplug removed; `batterystats --reset` misnamed; `radio.py` keeping any uid's lines (2 fail) or wake locks (1).
  `waitMs` from the poll is not caught by a test (Kotlin, no unit test): it is caught by the emulator's rows alone.
* Nothing outside the brief: `lab/compose-app/{android/idle.sh,idle_rows.py,idle_test.sh,radio.py,radio_test.py,serve.sh}`,
  `Visit.kt`, the new workflow, the page, the line doc, the rows. The workflow: push to its own branch only, `paths-ignore: docs/**`,
  `contents: read`, no secret, actions pinned by commit; `apk-libs.txt` lists 8 arm64-v8a and 8 x86_64 libraries.
* Simpler form: none found; `serve.sh`'s split into `visit_json` is the least that lets `idle.sh` skip the server.
* Merged in a scratch tree onto `claude/release-v0`: no conflict; every line doc under 12 288 bytes; `comment_budget.sh` ok.
  CI at `dc9d70a05`: gate-passed, gate (native, lab, product), parts, deploy all success. `scripts/gate.sh` not run here.

## Findings (no blocker)

* **M1, for the owner before the sitting.** The page pre-registers **b** at 10 s (§2 "quinn's `keep_alive_interval` 10 s",
  §4 "a ping each way every 10 s, 6 in the 60 s idle", §9 "a radio woken every 10 seconds"); the kit builds **b** at
  `KEEP_ALIVE_S: 15` and §5 says "15 s as built". A phone run with the kit as it is would not be the protocol as written.
  Which interval is the owner's (the brief's 12-26 note); then one line moves: either `KEEP_ALIVE_S` or §2, §4 and §9,
  before the first counted run. No fix row: the choice is not the reviewer's.
* m1. §5 item 3 says the uid comes from `dumpsys package`; since `2b6331231` it comes from `pm list packages -U`.
* m2. §7 "once §5's three needs are met" and §9 "once three small tool changes are made": four, and now built.
* m3. No shipped test of a failure after the unplug (above, added here by stub); worth taking into `idle_test.sh`.

Ready to merge: `claude/keep-alive-idle-cell`, `dc9d70a05`.
