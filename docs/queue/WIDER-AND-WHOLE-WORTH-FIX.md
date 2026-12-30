state: done
started: 2026-12-30 19:56 UTC
heartbeat: 2026-12-30 19:57 UTC
by: iZfCfoFP
outputs: claude/work-ledger, 6779a89b71, no PR

## Resume

2026-12-30 19:56 UTC: claimed. Next: the brief.

## Result

Reading only, at `claude/release-v0` `8f4e57e66`: `docs/queue/WIDER-AND-WHOLE-WORTH/page.md` corrected in place (ledger `6779a89b71`), with a dated note under its head; the diff touches only §1, §2, §3, §5 (b), §5's fourth row and §6.
B1: option 4 (the one-way K in the default) now passes only under `cubic-restart` (keep-ahead-depth §9.2.1: −800 ms scroll, −75 ms silence on a 53 ms floor, no jump cost); under today's `bbr` (`tuning.rs` `#[default] Bbr`, open question T1) the same arm removed 723 / 966 ms and cost the still jump +97 ms (§9.1). §6 says the small look-ahead needs the server's pacing changed too.
m1: §2 adds J3 (×0.73 LTE, −0.29 s; ×0.57 LOSS, −1.5 s); §3 adds J2 on LOSS ×1.41 (847 → 1 196 ms) (ask-model §12.14).
m2: §1 and §6: the cache outlives a visit on disk (OPFS) only; without OPFS it is memory, capped at `MEMORY_BYTES` 256 MiB (`remember`), gone with the page.
Fixtures as the page's: `dbts_b1-q8-g8`, one 4-vCPU container, software decode, relay links; no phone. Nothing run. No line doc changed: the output is the ledger page alone, as the reviewed row's.
In plain words for the owner: the page now says plainly that the "small look-ahead in the default" option is free on jumps only if the server's sending pace also changes; as the server is today it costs a far jump about a tenth of a second, like *wider*. It also lists one more benefit of *wider* (an earlier jump within its reach) and one more cost (a later jump on a lossy link), and says the device's copy survives a visit only where the browser allows on-disk storage.
Owner's decision unchanged: keep both, keep *wider*, remove both, or remove both and fold the look-ahead in (which then also needs `cubic-restart`).
