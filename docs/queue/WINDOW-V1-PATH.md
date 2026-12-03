state: done
started: 2026-12-03 12:07 UTC
heartbeat: 2026-12-03 12:12 UTC
by: WgdbzSz1
outputs: claude/window-v1 6816c3371 (docs/client/evidence/ask-model.md §13.7 O1, §13.6 ideas 11-15, §13.13, S8; docs/lines/client.md)
## Resume
Done. Nothing left. WINDOW-V1-PATH-REVIEW is due (a session that wrote none of §13).
## Result
* **O1 for clips: (d) recommended, changed in place from (a)** (theory; code read at claude/eval-release c5b811b9b). On a
  clip held whole (W >= n) (a) and (d) differ only (1) while it opens, about 0.12 s of a 20 Mbit/s link for the liver
  cines' 0.3 MB (D; decode on a phone not measured), and (2) when steps outrun the paints: repaint paints only the latest
  step, so under (a) steps faster than the refresh pass unpainted. Nowhere else (no eviction, cine on its own clock, a
  jump is (a) under both). Not checked: whether the browser merges wheel events per displayed frame.
* Costs: (d) a 28-frame clip takes >= 0.47 s at 60 Hz (D), visible as the picture trailing the phone's slider if a drag is
  a scroll (§9); (a) passed frames never shown, each under 17 ms above the refresh.
* Sources: S1 is DBT's only. New S8, the same IHE volume (sha 23b6e028... as S1): the Basic Image Review profile lists
  Ultrasound Multi-frame and states "Unaccelerated scrolling shall not skip frames."; a basic profile, silent on a display
  that cannot keep up. No source on how clips are scrolled by hand. One rule removes a series-kind test, no state.
* §13.6: sparser path refused; a second scroll-only coding refused (clips x1.96-2.10, M, GROUPS); stop only behind what is
  kept adopted (PR 478 on the client, rule 2 on the wire); once-a-session adopted as rule 2's consequence, a server record
  refused; time on a black or old picture adopted as a measure. N1, N2 corrected in place.
* Fixtures and limits: none opened; GROUPS' three sound liver cines (21-28 frames, 552 x 421) and dbts_b1; no breast clip
  stored without loss, no phone or browser run. Gate not run: docs only (check_links 0 unresolved).

For the owner: when you scroll faster than the screen can show, the viewer either skips slices (a) or slows the scroll to
show each one (d). For tomosynthesis the standard asks for (d). For an ultrasound clip already in memory the two differ
only for a moment while it opens and when the hand outruns the screen's refresh, under half a second either way, so I now
recommend one rule, (d), for both: simpler code, and the standard's general review profile asks that an ordinary scroll
skip no frame of an ultrasound clip. Its price: on the phone's slider a fast drag sees the picture trail the thumb. Yours
to choose (O1), with whether a slider drag counts as a scroll.
