state: done
started: 2026-12-02T06:47Z
heartbeat: 2026-12-02T06:49Z
by: rtdhaQUo
outputs: claude/window-v0 3e46568e3 (ask-model.md §12.12 Re-review; docs/lines/client.md); WINDOW-V0-BUILD's brief points to §12.12
## Resume
Done. Docs only: check_links.py 0 unresolved, comment_budget.sh pass; no PR, no merge. Next: WINDOW-V0-BUILD, once
PR 458 has merged (CACHE-BUILD-MINIMAL-REVIEW).
## Result
* **Both blockers closed, no new blocker.** Scope held: the fix's diff (2386f6fe8..090ee3f76) touches only B1, B2, N1-N4.
* B1: rule 4 admits a keep-part frame on arrival (XXH3 as 458 stores it), checks it at its first decode in any
  session, drops and asks once on failure; provisional, fallback named. quiet() counting the decode part only equals
  458's isQuiet without a keep part (checked in downloader.js at 6a036d29f).
* B2: J1-J3 fixed before any run; every figure reproduced (D). Predicted verdict a refusal by J1 stands.
* Not blocking: R1 the memory row's "W + one group" holds only where decoders idle while the keep part arrives;
  else pending reaches the series' coded bytes (23.2 MB view, 107 MB exact, dbts_b1, D). R2 cache.js's remember()
  drops silently past MEMORY_BYTES, so the downloader cannot see "room": write must say whether it kept. R3 J2/J3's
  CLEAN figures omit the RTT, 22 Mbit/s ones include it. Both R1 and R2 added to WINDOW-V0-BUILD's brief.
* Fixtures: none opened; bytes from FIXTURES.md and cache-plan §11.2 (dbts_b1, the largest, 107 MB exact; 23.2 MB
  view); rates the lab relay's lines; no phone, no radio, nothing built or run.
* Owner (provisional rule 4, gates only the swap, not the off-by-default build): keep a slice downloaded ahead in
  the cache before its first decode, checked at that decode? Recommended yes.

*For the owner:* the fix answered both problems the first review found. Slices downloaded ahead are now stored as
they arrive and checked the first time they are decoded, before anything is shown, so what you see is checked
exactly as today; this needs your yes, but only before v0 could become a default, since it is built switched off.
The deciding jump test is now fixed in advance, and its arithmetic checks out: a far jump while the ahead-download
runs waits behind up to one group, so the honest prediction remains that v0 stays a switch for next week. Two small
things go to the build: memory held for writes can grow to the whole series' compressed size (107 MB for the
largest study) when the decoders stay busy, so it will be shown on screen; and the cache must tell the downloader
when it could not keep a slice.
