state: done
started: 2026-12-24 22:28 UTC
heartbeat: 2026-12-24 22:32 UTC
by: nRibqoho
outputs: claude/app-network-callback-times-fix 2d71722db, PR 835

## Resume

2026-12-24 22:31 UTC: 2d71722db: page and line doc; next: scripts/gate.sh --quick --brief, then draft PR into claude/app-network-callback-times, then done
2026-12-24 22:30 UTC: b4f7402c7: reader and tests (B1, M1, m2's gap, m3), 15 mutants killed, emulator rows read again (summary unchanged); next: the page (m1, m2, M1's §On the phone), line doc, gate, draft PR into claude/app-network-callback-times
2026-12-24 22:29 UTC: claimed; branch claude/app-network-callback-times-fix from 33bb68470, nothing pushed yet; next: B1, M1, m3 in callback_times.py and its test, then the page
2026-12-24 22:28 UTC: claimed. Next: the brief.

## Result

Done: draft PR 835, `claude/app-network-callback-times-fix` `2d71722db` into `claude/app-network-callback-times` (from `33bb68470`).
B1: a move to no network is heard by the default `onLost` from 5 s before the line (after the previous switch); `D_os` may be negative; kept out of `k`.
M1: one check, no flag: a `clock` row logged outside 0 to 5 ms after its `wall_ms` voids the sitting ("the log's clock is not the app's wall clock"); test rows logged 3 ms after the read; page cites Android 11's `android_log_clockid()` (sources re-fetched, hashes match the review's) and the phone's run records the SDK and both logd properties.
m1, m2: both lines system_server's (48 of 48); `D_os` stays on the first line; the reader prints `second_line_s` (emulator 0.012 to 0.285 s, *behaviour*). m3: corrected in place on the page.
Checked: 15 mutants of the fix, all killed; the loss, join and gap tests fail on `33bb68470`. Emulator rows read again, not rerun: summary unchanged (24 switches, 8 valid, 8 void); emulator clock rows 0 to 1 ms (111 of 111, *measured*).
Fixtures: hand-made lines and one emulator run; no phone time. Gate: `--quick` stops at the missing WASM package (tools absent here); the device tests, comment budget and line-doc size ran green; CI read after push.
For the owner: the reader used to call "Wi-Fi off with no mobile data" a switch the app never heard, because the app hears the loss slightly before Android logs it; it now counts that as heard. It also now checks, from the phone's own rows, that Android's log and the app use the same clock, and throws the sitting away if not, which can happen only on Android 11 or older with a rare setting. Nothing about the decision or its thresholds changed.
