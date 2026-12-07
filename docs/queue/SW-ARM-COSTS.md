state: done
started: 2026-12-07 17:12 UTC
heartbeat: 2026-12-07 17:46 UTC
by: 5FXNuAMG
outputs: claude/us-element at 5765a0fa0 (amendment 224103a3f before any run; arms 2546edf4c, 3a8f6040f; readers 698315375; dry runs fe25517dc); no PR (the brief names none)
## Resume
Done. Next: SW-ARM-COSTS-REVIEW (blind), then PHONE-CARD-COMPLETE pins cells C and M at the reviewed commit.
## Result
* **Amended before any run** (`docs/design/us-element.md` §5.1 *The software arm*, §6 cell M): today's path, `prefer-software` with
  our `copy` draw, is a third arm of cells C and M; each arm twice a round, mirrored, its first arm rotated a round; the codec
  service read as a process kind (Chrome's PSS total kept without it); arms paired within a round on renderer, GPU, codec and
  total CPU against the larger A/A spread. *Theory* first: software above hardware on the renderer by 0.4-7 ms a frame, on the
  total by 0-7 ms (sign weak), GPU and codec above for hardware, PSS within 64 MiB, each with what refutes it.
* **Built**: `hwclip.js`/`hwclip.py` (cell C), `play.html`/`phone_play.py` (cell M); their tests in the gate, 16 reader mutants killed.
* **Dry runs** (*measured*, headless Chromium 158, 4 cores, software only, `uscine_crc1`, 1 round of 10 s): `hwclip.sh dry` green
  (second attempt; the first stopped on 1 of 248 paced frames fed late in protocol A's own run); `phone.sh costs-dry` green. The null,
  one decoder as `copy` and `software`, paired +0.03 ms a frame on the total against a 0.31 ms A/A spread: a tie. Nothing about
  the phone or hardware claimed; the codec service is not present headless.
* **Gate**: `scripts/gate.sh --quick` green on 5765a0fa0, 55 steps (browser steps run; 4 skipped: native window, stacks end to
  end, cross-codec arm, web host). Time on the phone (*derived*): cell C about 90 min for three clips (was 54), cell M about 30 (was 21).

For the owner, in plain words: the phone round compared the hardware decoder with software only on speed. At ultrasound size the
software decoder is already fast enough, so the real question is what each costs the phone: processor time, memory, and the heat
and battery that follow. Both cost cells now run today's software path beside the hardware ones, interleaved so heat and warm-up
fall on all arms alike, and they also read the phone's codec service, where hardware decoding actually happens, so hardware is not
made to look free. Theory expects software to cost a few ms of processor time more per frame, but it is not sure of the sign
overall; the phone decides. The price is time: these two cells now take about two hours of the phone, so the card may split cell C
over two sittings. No decision is asked of you.
