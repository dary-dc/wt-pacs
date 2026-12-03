state: done
started: 
heartbeat: 2026-12-03 13:34 UTC
by: MCXLzcaX
outputs: claude/window-v1 168b931d9, 6f2444596 (docs/client/evidence/ask-model.md §13.16), be9fc5031 (docs/lines/client.md); docs only, no PR (the brief's output is the branch)
## Resume
Done. WINDOW-V1-FAST-FIX and -FIX-REVIEW appended (rows and briefs) for blockers B1 and B2.
## Result
* **Two blockers** (ask-model.md §13.16 on claude/window-v1). Quotes verbatim (IHE RAD TF-2 rev 23.0 fetched again, sha256
  23b6e028..., S1 6177-6186, S8 6793-6800, the basic profile's sentence 5633-5636; S4 from PubMed); numbers right (D); code right
  at claude/eval-release c5b811b9b (slider oninput, wheel by sign, canvas drag = window/level, Home/End, repaint, no clock).
* B1: (e) is not S8's acceleration (a gain: a fast hand moves more frames); past V on a slow device it is an unaccelerated scroll
  that passes frames, against S8's last sentence. "For a clip it meets S8 whole" is wrong; no option meets S8 whole (its left-drag
  Scroll tool is this viewer's window/level). The modifier-key line is real acceleration and stands.
* B2: the slider's jump rule splits at the input's event rate (A, ~60/s; 120 on a 120 Hz phone), not the paint rate: a drag between
  ~21 and ~60 slices/s is still held; dbts_b1 at 40/s: hand 1.25 s, picture 2.4 s, ~1.1 s behind (D). Near the rate it flips per event.
* Minors: S-W's typical 6 slices/s; the wheel's "above" wording; one unresolved link (the ledger's answer.md) by check_links.py.
* Fixtures and limits: none opened, nothing run; dbts_b1's 50 slices and 23.2 MB view, one phone's ~21 slices/s from the cache and
  133-135 ms decode as already measured; the input event rate assumed, not checked in a browser; no breast clip stored without loss.

For the owner: the sources are quoted exactly and the DBT answer holds (a second speed breaks the tomosynthesis rule). Two things
are corrected before you choose O1: the general standard's "acceleration" means a fast hand travels further, which a second speed
does not do (for an ultrasound clip it breaks that standard's no-skip rule instead); and on the phone the slider turns into a jump
only above about 60 slices a second, so a drag between ~21 and ~60 a second would still wait, up to about a second on dbts_b1.
