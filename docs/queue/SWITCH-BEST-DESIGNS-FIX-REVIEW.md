state: done
started: 2026-12-23 06:13 UTC
heartbeat: 2026-12-23 06:17 UTC
by: wGfPNDaj
outputs: claude/work-ledger docs/queue/SWITCH-BEST-DESIGNS-FIX-REVIEW/findings.md; reviewed claude/switch-best-designs 5b6df4623, PR 712

## Plan

Decided: whether PR 712 at 5b6df4623 closes B1, B2, M1–M5, m1–m4 of SWITCH-BEST-DESIGNS-REVIEW and changes nothing else.
1. Diff 5c03cf15b..5b6df4623: every hunk mapped to a finding; anything else is a finding.
2. B1: recompute ΔX, §4's ranges, M2's band, the tunnel row, the browser's R1 and the false alarm from the page's own terms (scratch script).
3. B2: fetch quinn-proto at the release's pin, apply its patches, read the cited lines (mod.rs, server.rs, paths.rs) and say whether they say what the page quotes.
4. M1–M5, m1–m4 read against their sources. check_links.py and the line-doc size step on a scratch merge onto claude/release-v0.
Ends "ready to merge: branch, commit" or fix rows. Nothing runs but arithmetic and source reading.

## Resume

2026-12-23 06:16 UTC: findings pushed (no blocker, ready to merge 5b6df4623); next: done
2026-12-23 06:13 UTC: claimed. Next: the brief.

## Result

Blind review of PR 712 (`claude/switch-best-designs` `5c03cf15b..5b6df4623`) against SWITCH-BEST-DESIGNS-REVIEW's findings: no blocker. Nothing run but arithmetic and a source read.
B1 closed (*derived*, recomputed): `ΔX` 0.03–0.09 s at 262 144 B, 0.06–0.12 s at 607 kB, 0.013–0.026 s at 131 kB; best reconnect against best move −0.07 to +0.11 s with a standby, −0.12 to +0.11 s against a dial; the tunnel −0.23 to −0.05 s against a dial, 0 against a kept session; a browser false alarm 0.07–0.21 s; the browser against an app 0.9–2.4 s less `D_os`. Every number reproduces.
B2 closed (*source*): quinn-proto 0.11.19 rebuilt with `scripts/patch_crate.sh` (checksum checked, three patches); each cited line of `mod.rs`, `paths.rs` and `server.rs:293` reads as quoted, patched and unpatched.
M1–M5, m1–m4 closed. M5 was corrected the other way, and rightly: the release's port-only patch is newer than the review's source. Every hunk maps to a finding. Nothing else changed.
Three minors for the gathering row, none a fix row (`findings.md` n1–n3): the ranges hold for half a frame received, and the headline could say so; one quote has a word wrong; `migration-mechanics.md` predates the port-only patch.
Checks: `check_links.py` gives 3 unresolved before and after, so none are new. The scratch merge onto `claude/release-v0` `d38be878b` is clean, with the transport line doc at 12 286 bytes. No CI ran on `5b6df4623`. The line doc is unchanged: it already names PR 712, has 2 bytes left, and its branch is not this row's.
Ready to merge: `claude/switch-best-designs`, `5b6df4623`. Not merged here.
For the owner: the corrected sums are right. Moving a connection against reconnecting is about a tenth of a second either way. Our server's source confirms that probing a new network first buys safety, not speed.
