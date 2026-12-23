state: done
started: 2026-12-23 04:46 UTC
heartbeat: 2026-12-23 04:58 UTC
by: 6HRayoh8
outputs: claude/phone-sitting-1-read 34ad0db15, draft PR 708; ledger docs/queue/PHONE-SITTING-1-READ/

## Resume

2026-12-23 04:57 UTC: 05:55 docs pushed on claude/phone-sitting-1-read 34ad0db15. Next: gate --quick --brief (log to ledger docs/queue/PHONE-SITTING-1-READ/gate.log), scratch merge size check, draft PR into claude/release-v0, done.
2026-12-23 04:55 UTC: 05:40 read pushed (ledger docs/queue/PHONE-SITTING-1-READ/read.md), page corrected. Next: design lines on claude/phone-sitting-1-read (network-change.md, transport/design.md, local-link-cost.md, native/design.md, app-shell-options.md §9.4, native-migration.md §5.2, migrating-client.md), line doc, gate, draft PR.
2026-12-23 04:53 UTC: 05:25 recomputed tables pushed (ledger 4f0774b97, docs/queue/PHONE-SITTING-1-READ/recomputed.txt). Next: the read (docs/queue/PHONE-SITTING-1-READ/read.md), corrections on the sitting's page, then design lines on claude/phone-sitting-1-read.
2026-12-23 04:47 UTC: 04:55 claimed; reading the sitting's rows (ledger docs/phone-rows/raw/2026-12-22/phone-sitting-1/) and the rules at ledger d63efa482. Next: recompute tables in scratch, write docs/queue/PHONE-SITTING-1-READ/read.md on branch claude/phone-sitting-1-read from claude/release-v0.
2026-12-23 04:46 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: sitting 1 read against the rules fixed before it (`docs/queue/PHONE-SITTING-1-READ/read.md`, tables recomputed by its `tools/`, all agree with the status); design lines on `claude/phone-sitting-1-read` 34ad0db15, draft PR 708 into `claude/release-v0`.
Rules as written: *nearby* "does not see a switch" (10/10), *on demand* "pays the switch" (10/10) and a second wait after the return (10/10); step 2's 30 s refuted; links' frame bands refuted for scheme and both reply proxies, fill bands hold; S1t refuted (the scheme passes 100 KiB at once); probe I1/I3/I4/S1/M1 as predicted; W1, W2, the WebSocket band: cannot be applied (the probe listened on ::1).
Scope (measured/derived): *nearby*'s 40 is steps painted; in 9 of 10 opens the whole 23.2 MB was most likely on the phone before Wi-Fi off, so a long series is untested. *On demand*'s first ask came 6 s after the loss: it pays 1.1-1.6 s more on its first ask on the new network; an ask in flight at the loss is unmeasured.
New: the OS moves its default to mobile within 0.23 s of Wi-Fi's address going (S at most ~0.2 s of the 1.6-2.7 s wait), and drops cellular 1.70-2.08 s after Wi-Fi is the default again, which is §7's 5.4-5.5 s; AOSP reads the linger from `persist.netmon.linger` (source quoted); a dial fits ~11-21 times in that window (derived).
Corrected in place: the sitting page (step 2, sittings 2 and 3, a getprop at every start), network-change.md §5/§7 (+§8), transport and native design lines, local-link-cost.md (+§6), app-shell-options.md §9.4, native-migration.md §5.2, migrating-client.md.
Links: no link binds against 53-65 ms a frame (worst +13.8 ms paced, busy proxy); first frames of a visit faster in 23 of 25 (fits idle clocks, theory); smallest check `links.html?pace=0`.
Fixtures: one S23, Android 16, Chrome/WebView 159, home Wi-Fi, LTE, one evening, setting 0, svc wifi, one 50-frame series. Gate: full run stops at prerequisites (no WASM build here); docs steps pass by hand; CI on PR 708 to read.
Actions: probe faults are PROBE-LOOPBACK-FIX's (queued); the driver's frame count at Wi-Fi off and `issued` are for cell S's rerun. No owner decision.
