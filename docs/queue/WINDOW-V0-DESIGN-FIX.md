state: done
started: 2026-12-02 06:06 UTC
heartbeat: 2026-12-02 06:10 UTC
by: i8TnrCgy
outputs: claude/window-v0 090ee3f76 (ask-model.md §12 fixed, §12.11 Fixed), fae1bb1f6 (docs/lines/client.md)

## Resume

Done. Next: WINDOW-V0-DESIGN-FIX-REVIEW (a session that wrote neither §12 nor this fix). Docs only: no gate run beyond
check_links.py (0 unresolved) and comment_budget.sh (pass); no PR opened.

## Result

* **B1 closed** by §12.1's new rule 4: a keep-part frame's coded bytes go to PR 458's cache on arrival (stored under
  their XXH3), and its first decode, on entering the decode part, is the check; a failure is dropped and asked once.
  **Provisional**: departs from the letter of the owner's answer (a); the fallback (decode the keep part, drop the
  picture, ~4.6 s of one phone decoder for dbts_b1's view, D) is named. Writes run when the decode part owes nothing and
  no decoder is busy; the keep part stops when the cache cannot keep. New §12.5 memory row, coded bytes waiting for a
  write (D): 11.1 MB view / 34 MB exact where flash keeps up; ~20 / ~76 MB at 5 MB/s flash on CLEAN; today 7.4 / 32 MB.
* **B2 closed** by §12.6's jump cells J1 (to 49, 0.5 s after the decode part's fill), J2 (to 49, +15 s), J3 (to 20,
  +2 s); 21 runs a cell on LTE and LOSS, 9 on CLEAN, ABBA, A/A in LOSS. **Predicted verdict: a refusal**, by J1 on LTE
  and LOSS (+0.3 to +2.4 s median on LTE, D). WINDOW-V0-BUILD is scoped as a setting, off, for later; TIMED still
  runs the cells. The lever for J1 is the transport's (the ask on a stream ranked above the keep part, the lab's QS).
* N1-N4 taken (W 16 for the view, the cost cap W + G·T, G's span, row 25's scope); one link pointer fixed.
* Fixtures: none opened; bytes from FIXTURES.md and cache-plan §11.2 (dbts_b1, the largest, 107 MB exact; 23.2 MB
  view); rates the lab relay's lines; no phone, no radio, nothing built or run.
* For the coordinator: with a refusal predicted, RELEASE-ASKS-FIRST is likely due after WINDOW-V0-SWAP; the queue's
  rows were not edited here.

*For the owner:* the window design downloads slices ahead of where you are reading without decoding them, but the
cache built on 12-01 only stores a slice after decoding it once, so nothing ahead would have been stored. The fix
stores those slices as soon as they arrive and checks each the first time it is decoded, before it is ever shown, so
what you see is checked exactly as today; only the moment a bad slice is caught moves. That is a small departure from
your answer of 12-01, so it waits for your yes; if you say no, the slices ahead get decoded and thrown away, which
costs a phone about 4.6 s of decoding on the largest study. Second, the measurement that decides whether this becomes
the release's default is now fixed in advance: three far jumps at set moments. The design's own arithmetic says one of
them, a far jump while the ahead-download is running, waits up to one group of eight slices longer (tenths of a second
to seconds on a slow link), which the adoption rule counts as slower. So the honest prediction is that v0 stays a
switch (?window=v0) for later, not the release's default; the fix for that jump is a transport priority we already have
in the lab, for the later link work.
