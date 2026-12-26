state: done
started: 2026-12-26 07:55 UTC
heartbeat: 2026-12-26 08:00 UTC
by: Yko5yAZV
outputs: findings docs/queue/LINKS-PHONE-KIT-REVIEW/findings.md (ledger a22e1b765); reviewed claude/links-phone-kit 696be90d0, PR 971; not merged

## Plan

Decided: a blind review of `claude/links-phone-kit` 4f38c5e7f..696be90d0 (PR 971 into `claude/ring-fewer-notices`) against LINKS-PHONE-KIT's brief and plan; nothing merged.
1. The merge 4f38c5e7f redone with `git merge` in a scratch tree: same tree, or each difference read.
2. `table.py`/`table_test.py`: tests rerun, the six mutants redone, one more of my own on the pass bar.
3. `android.sh`: read whole; resumability, the mobile-data refusal, the budget, the sums and certificate checks; run what runs without a device (shellcheck, a stubbed `adb`).
4. The page (§The S23 sitting): pushed at 27529b50e before the dry run's run; the bar in `table.py` is the page's bar; recompute `table.md` from the dry run's `rows.jsonl`.
5. Run the kit from its page alone: download run 51909589576's artifact, check SHA256SUMS and the certificate, follow the steps as far as a container with no device allows; an emulator here if KVM exists, else named as not run.
6. The workflow: push-only trigger, `contents: read`, no secret, actions pinned.
Checked by: commands rerun here; findings as B/M/m in `docs/queue/LINKS-PHONE-KIT-REVIEW/findings.md`; ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 07:58 UTC: kit artifact 17897492203 downloaded: sums ok, cert 12-26..01-08 localhost/127.0.0.1, both ABIs, APK signed v2, no 10.0.2.2; table.md and rows.jsonl recomputed identical; stub-adb refusal exit 2 and tampered-sum stop reproduced; mutants: 4 of the page's rules survive (miss, 15 min, decode-on half, leader by decode on). Next: gate steps, findings, result
2026-12-26 07:56 UTC: merge 4f38c5e7f redone: identical tree; table_test 6/6 green; page section unchanged since 27529b50e but the dry run's section. Next: mutants, the kit from its artifact (no KVM, no adb here), table recomputed from visits.tar.gz
2026-12-26 07:55 UTC: claimed. Next: the brief.

## Result

Done, one blocker; not ready to merge. `claude/links-phone-kit` `696be90d0` (PR 971) read whole: `docs/queue/LINKS-PHONE-KIT-REVIEW/findings.md`.
Holds (rerun here): the merge `4f38c5e7f` redone, same tree; §The S23 sitting pushed at `27529b50e` before the kit's run 51909589576; the kit artifact's sums, its 13-day certificate (to 2027-01-08 06:36 UTC), both ABIs, a signed APK, no `10.0.2.2`; with a stand-in `adb` the command refuses with mobile data on (exit 2) and stops on a changed kit file; `table.md` and `rows.jsonl` recomputed byte for byte; Q1–Q3's emulator figures recomputed; five test files green, six mutants caught.
Not run: steps 2 to 5 on a device (no device, no KVM here); CI's gate (the PR is not into the release); `gate.sh --quick` stops at prerequisites (no WASM client).
B1: under the server's default `bbr`, the bar's asked-frame half fails `ws` on the Rust QUIC receiver's steps (asked-frame-steps.md §Verdict), which `port` and `journal` share, and the leader's asked frame is never judged. On the emulators `journal` asks 35.6 ms and `ws` 43.2 against `wt`'s 17.3 (dry run); in run 51858124745, `journal` 66.6 and `ws` 23.6 against 19.9. So the expected outcome would swap the socket for a link no better on the half it failed. LINKS-PHONE-KIT-FIX and its review appended; the bar is pre-registered again before any phone run.
m1 (four rules survive their mutants: a miss counted, the 15-minute rule, the decode-on half, the leader read decode off), m2 (`table.cells` is close to a copy of `wakes.verdict`), m3 (the steps assume `adb` on `PATH` and `gh`): for the gathering row.
In plain words: the kit is sound and does what its page says. But the rule it would apply on the phone would blame the simple local socket for a delay that comes from the transport's receiver. Every native link has that receiver, so the rule could swap the socket for a link that is no faster. The fix row corrects the rule before anyone holds the phone. The certificate still limits the sitting to before 2027-01-08.
