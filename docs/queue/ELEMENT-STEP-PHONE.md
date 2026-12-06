state: done
started: 2026-12-06 19:16 UTC
heartbeat: 2026-12-06 19:27 UTC
by: H3GB3PBZ
outputs: claude/us-element e7314d3f4 (protocol: us-element.md §6 cell S, before any run), 7a878c31d (lab/element/phone.sh step|step-dry, phone_step.py, phone_step_test.py in the gate, clip.py --plant, step.html posted mode, dry rows), e59458fa8 (dry run note); no PR, not merged
## Resume
Done. Protocol e7314d3f4 pushed before the tool and any run; tool 7a878c31d; dry note e59458fa8. Gate steps the change can move run
green here: comment budget, links (also fixed one unresolved ledger path in docs/lines/codecs.md left by 567c05a28), personal
paths, hwclip_test.py, phone_step_test.py; the full gate not run (lab-only change, no product code touched). Next: ELEMENT-STEP-PHONE-REVIEW.
## Result
Cell S added to protocol B (`docs/design/us-element.md` §6 on `claude/us-element`), pre-registered 2026-12-06 before any run: ELEMENT-STEP
replicated on the phone. Fixture: `lab/element/clip.py`'s numbered clip, 64 frames 552 x 420, 8-bit 4:2:0 neutral chroma, AV1 Main
(the form the S23's hardware took at 256 x 256, hardware.md §19.1, measured), fMP4 at G 1, 8, 16. 6 rounds, Williams order over G, each
open a fresh Chrome (a declared deviation from one browser, so each open's log names its own decoder); a planted round first
(`clip.py --plant 37`: frame 37 carries 38) that must read wrong exactly there. Verdict over hardware opens (log names a hardware AV1
decoder, none software), exactness and cost by element-step §1's rules, latency only. Theory: cost rises with G for steps both ways; at
the S23's 5.5-8.3 ms a hardware decode (256 x 256, measured), a G 16 back step could pay up to about 80-125 ms if serial (derived, bound).
Command: `lab/element/phone.sh step` (adb; about 10-15 min, estimate); `step-dry` green (measured, headless Chromium 158, software,
4 cores, 1 round): plant read 37 as 38 on all 18 moves asked 37, nothing else wrong; clean round 0 wrong, 0 unread of 1 146 moves;
reader's 9 mutants killed. Limits: one synthetic clip; no phone run; the dry round has no spread, so its cost rule is degenerate.

For the owner: we now have a one-command test for the phone that checks whether Chrome's own video player, using the phone's
hardware decoder, shows exactly the frame a reader steps or jumps to in an AV1 ultrasound-like clip, and how long each step takes.
It first plays a deliberately broken clip (one frame labelled wrong) to prove the phone's check catches a wrong frame, then 18
fresh opens, and reads the phone's system log to confirm the hardware decoder actually ran. It works end to end in the cloud
(software only); it needs the phone over USB to give its answer.
