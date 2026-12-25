state: done
started: 2026-12-24 23:51 UTC
heartbeat: 2026-12-25 00:19 UTC
by: vLqMcu1Q
outputs: claude/phone-switch-frames-owed 0f89aa534, PR 827

## Resume

2026-12-25 00:11 UTC: all pushed (fb7e87029), PR 827 body updated, gate log on ledger; emulator run 51689784681 in its cell-O step; then note it as run 5 and done
2026-12-25 00:01 UTC: fb7e87029 pushed: code, tests, page, line doc; lab gate green; waiting on emulator run 51689784681 (CI mutant step green) to note it, then PR 827 body, gate log, done
2026-12-24 23:56 UTC: 4a9a0fe45: page amended, run 4 re-read, line doc; next: gate (scratch merge onto release-v0 line-doc size), PR 827 body, finish
2026-12-24 23:55 UTC: 329cdd51c: B1 count bound, M1 clock voids, m1 m2 tests (15 mutants killed) pushed; next: re-read run 4 by the new rule, page §2-3, §7 amended (m3 m4), line doc, finish
2026-12-24 23:51 UTC: claimed. Next: the brief.

## Result

Done. `claude/phone-switch-frames-owed` 0f89aa534, draft PR 827 (into `claude/release-v0`) updated, not merged.
B1: rules 5 and 6 are one, no rate: valid iff `linkOwed(before) − (linkFrames(after) − linkFrames(before)) > 0`, polls as `around_loss` picks them; each row gives it as "frames owed at the loss, at least". Removes "bytes came across the loss" as a void reason.
M1: void on an inverted loss interval, no clock check on each side of the removals, or checks whose offsets differ beyond their half spreads summed (`loss.clocksApart` from `loss_at`).
m1, m2: a test each kills the two surviving mutants; 15 of 15 mutants of the new code killed (measured, this container); CI's mutant (the bound dropped) fails the tests.
m3, m4 corrected in the page in place; §3 amended in place, dated 2026-12-24 23:55, before any counted run, with what the bound does to each arm (derived: a round is void only when every frame owed at the first poll arrived by the second; the lean that leaves, slightly toward *pays*, is named).
Run 4 read again, not rerun: *nearby* `ramp` 2 of 2 valid (at least 151, 152 owed; the round voided before is valid), all else void with nothing surely owed. Emulator run 5 (51689784681, on the new form) agrees: *nearby* `ramp` 2 valid (154, 155), the rest void. Behaviour only, no time quoted.
Gate: `scripts/gate.sh --quick --no-browser --parts lab` green (log on the ledger); client line doc within its size on a scratch merge onto `claude/release-v0` (12 278 bytes). Not run: the full gate (no built WASM client here).
For the owner, in plain words: the test used to throw out every try in which pictures kept arriving just as Wi-Fi went, and those are exactly the quick recoveries it looks for. It now counts how many of the awaited pictures were still missing a fifth of a second later and keeps the try if any were, and it throws out a try only if nothing was still owed or the phone's clock jumped around that moment. On the emulator the try thrown out before is now kept. The review row is next.
