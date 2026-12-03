state: done
started: 2026-12-03 14:16 UTC
heartbeat: 2026-12-03 14:18 UTC
by: CLkkJNhz
outputs: claude/window-v1 32dc4e32e (docs/client/evidence/ask-model.md §13.18), 562ac5f50 (docs/lines/client.md); docs only, no PR (the brief's output is the branch)
## Resume
Done. No blocker, so no fix row appended. WINDOW-V1 §13's next reader is the owner (O1's open part: a thumb drag a scroll or a jump).
## Result
* **No blocker; B1 and B2 of §13.16 closed, nothing changed beyond what §13.17 names** (ask-model.md §13.18 on claude/window-v1).
* B1: S8 re-read at lines 6790-6800 of IHE RAD TF-2 rev 23.0 (fetched again, sha256 23b6e028...): every quote verbatim. (e) is now
  written as no gain, (d) where the device keeps up and (a) where not, so against "Unaccelerated scrolling shall not skip frames."
  for a clip; no option meets S8 whole. Clip pointer, other side, §13.15 bullet and plain words follow.
* B2: code at claude/eval-release c5b811b9b read: slider oninput calls show(value), wheel by Math.sign, primary drag = window/level,
  controller.show keeps the step's sign only. The band ~21 to ~60 slices/s held on the phone, ~1.1 s behind on a 50-slice dbts_b1
  drag at 40/s (D: 1.25 s vs 2.38 s), the flip near the event rate, all where the brief asks; the event rate stays A.
* Recommendation unchanged (no (e)), rightly. M1-M3 taken (S-W quote checked); check_links.py 0 unresolved.
* Minors left for the next edit: N1, S8 does not forbid a left-drag window/level (the profile's left-button tools are modal,
  "mutually exclusive", lines 7025-7029); what is missing is a selectable Scroll tool. N2, Amendment 10 makes "one scroll rule" provisional.
* Fixtures and limits: none opened, nothing run; dbts_b1's 50 slices and one phone's ~21 slices/s from the cache, as already measured;
  the input event rate assumed, not checked in a browser; no breast clip stored without loss; theory only.

For the owner: the fix did exactly what the review asked. The "second speed" is no longer called the faster scroll the general
standard asks for (that means a fast hand moving further; a second speed only stops holding you, and on a slow phone it skips
frames). And keeping today's slider now carries its cost in writing: a thumb dragging between about 21 and 60 slices a second
still waits, up to about a second behind on dbts_b1. The advice is unchanged; your open choice is whether a thumb drag is a scroll or a jump.
