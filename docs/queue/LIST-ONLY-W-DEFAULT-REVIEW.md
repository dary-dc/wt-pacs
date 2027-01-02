state: done
started: 2027-01-02 06:54 UTC
heartbeat: 2027-01-02 06:55 UTC
by: UpxasMWa
outputs: docs/queue/LIST-ONLY-W-DEFAULT-REVIEW/findings.md, 5a5209a089; reviewed PR 1110 at 5eef317407

## Resume

2027-01-02 06:54 UTC: claimed. Next: the brief.

## Result

**Done 2027-01-02: holds.** Blind review of LIST-ONLY-W-DEFAULT (`claude/ordered-list-only` `5eef317407`, PR 1110, draft). Not merged. Findings are in `docs/queue/LIST-ONLY-W-DEFAULT-REVIEW/findings.md` (`5a5209a089`).
* W left at 4 MiB, correctly (read): the reviewed trial verdict has 6 MiB losing to 2 MiB at c55 beyond the spread: FLICK +174 ms [+46, +207], JUMPS 2nd +172 ms [+22, +210]. So the brief's condition holds. `UNDER_WAY`, its test and `docs/WIRE.md` all still say 4 MiB, and the setting still reaches quinn's send window.
* Test (checked): byte for byte as `m1-test.patch`; 87/87. The mutant redone (`store.js` `want()` settles every wait) fails it (86/87); restored.
* Nothing outside the brief changed. Line docs are within 12 288 bytes on the tree merged onto `claude/release-v0`.
* CI (read): product and deploy are green. Native and lab are red with E0599 (`FodMsg::RequestFrame`/`StreamFrames`). They are red in the same way on the previous tip, and this was already known from the lists-only build ("not ported"). Not this row's doing.
* No line doc edit: a review has no output branch.
* Limits are the trial's: simulated links, one relay, synthetic series, one container, no phone.
* For the owner: the builder was right not to move the window to 6 MiB. Your decision was 6 MiB, but the trial shows it makes fast scrolling slower on one common link (about 0.17 s), because frames the reader has already passed get sent ahead of the one they want. The new test is sound. Choosing W, fixed or set from the link, is yours.
