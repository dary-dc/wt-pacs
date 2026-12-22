state: done
started: 2026-12-22 18:15 UTC
heartbeat: 2026-12-22 18:19 UTC
by: FTTyJeja
outputs: claude/phone-controller-cell cd5b6c9e8, PR 653; page ledger 3d48a6e8f

## Resume

2026-12-22 18:18 UTC: Tools 7ae7a51c4; §Sitting C re-pushed at ledger 3d48a6e8f. Next: gate --quick --no-browser, line doc, PR 653 body, done.
2026-12-22 18:17 UTC: Tools fixed at 7ae7a51c4 on claude/phone-controller-cell (B2, m1-m3, rule report; mutants killed). Next: §Sitting C rule (B1, delta 0.05), --offset and --most-mb 3500 on the page, re-push; gate; PR 653 body; line doc; done.
2026-12-22 18:15 UTC: claimed. Next: the brief.

## Result

Done. `claude/phone-controller-cell` at `cd5b6c9e8` (tools `7ae7a51c4`), PR 653 (draft) body updated; §Sitting C re-pushed at ledger `3d48a6e8f`.
B1: the rule now bounds the times: on both links each of F's and J's median ratio against `bbr` at most 1 + δ, δ = 0.05, besides not *higher*.
δ is derived: 2026-11-11's per-pair fill ratios spread σ 0.10–0.12 (log), so a 12-pair median moves ≈ 0.04 by noise; 0.05 sits above that and below that night's 1.084.
On a true tie (derived, simulated, σ 0.11; J's phone spread unmeasured): 90 % a reading, ≈ 2 in 3 over four; 5 % slower passes half the time. Option (b) not adopted: on a tie it refuses 39 % a reading, 86 % over four, so a tie-on-time, half-the-bytes candidate would almost never be proposed.
B2: `across_switch()` splits at `issued`; a test with the 2 400 ms step between `issued` and `s` fails when split at `s`.
m1 EARLY_S both ways and earliest-not-first; m2 48 B over IPv6 from `client_family`; m3 `--offset` plus a clocks reading at the sitting's start; m4 cap set to the derived 3.5 GB (it binds).
Checked: controllers_test 9 OK, viewer_cells_test 49 OK, phone_test ok, comment budget ok; 11 mutants all killed. Gate --quick --no-browser stops at its WASM prerequisite (no wasm32 target here), log in docs/queue/PHONE-CONTROLLER-CELL-FIX/gate.log.
Fixtures: synthetic rows only; nothing ran on a phone or the lab host.
For the owner: the evening's rule no longer lets a setting through just because 12 tries could not prove it slower; it must also be no more than 5 % slower on the typical try, about the size of the measuring noise. The Wi-Fi-switch correction promised for the first evening is now in the code and tested. Next: the blind review of this fix.
