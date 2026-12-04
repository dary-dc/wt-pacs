state: done
started: 2026-12-04 07:26 UTC
heartbeat: 2026-12-04 07:28 UTC
by: SEsv1nqF
outputs: claude/phone-screen at d65e5ede4 (docs/design/phone-screen.md, drawings A, B and C, docs/lines/client.md); docs only, nothing built, no PR, nothing merged
## Resume
Done. Next: PHONE-SCREEN-FIX-REVIEW (a session that wrote none of it).
## Result
Closed B1, M1 to M4 and N1 to N7 of docs/queue/PHONE-SCREEN-REVIEW.md in docs/design/phone-screen.md on claude/phone-screen; no other claim moved.
- B1 (§3): a tap is one finger, no second down meanwhile; its largest distance from where it landed, in any direction, under 8 CSS px for the whole touch; no slice stepped; lifted within 400 ms. Down-and-back, a sideways swipe of 8 px or more, a push of 8 px or more past an end, and a hold are not taps and do nothing. 8 CSS px against Android's 8 dp: equal where Chrome's device pixel ratio is the density (theory). In window mode a sub-8 px tap may nudge window and level (theory, no dead zone today).
- M1: the number top left, #mark directly under it, #metrics under the mark, fixed places; drawn in A, B and C.
- M2: the strip a fixed 8 px line at the bottom edge, the canvas above it, set once at load (body.strip); A's panel above the strip; #counts in the panel's status row (C: behind ⋯); #ask at a fixed place above where the panel shows. Drawn in A and C.
- M3: A's panel covers 18 % (64/360) and 16 % (64/412) of a landscape slice while shown (derived); the order stands.
- M4: A on touch screens only, chosen once at load by (pointer: coarse) (theory); the desktop keeps today's bar.
- N1 the finger button is usual (54 px with it, the review's measurement); N2 B is 3 px more than today's 29 in landscape; N3 hide_on_touch quoted from PlayerView's page (re-fetched); N4 the cine pause holds in slice mode only; N5 the canvas column marked derived; N6 Apple quoted whole (re-fetched 2026-12-04; its page also has three-finger pinches for cut, copy and paste, quoted); N7 the trial recounted at about 70 lines (theory), naming what hangs on --bar.
Also: the one unresolved path in check_links (window.md on claude/window-v1) written branch:path; check_links 0 unresolved (393 files); personal paths ok.
Fixtures and limits: no new measurement; the bar's numbers are the design's and its review's (headless Chromium, five viewports, no series, no real phone); the drawings place pieces, they do not measure them; Apple and Media3 re-fetched today, the other makers' pages not.

For the owner, in plain words: the review asked one thing to be made exact before anyone builds option A: what counts as a tap. It now reads: one finger that never moved 8 px away from where it touched down, in any direction, never moved a slice, and lifted within 0.4 s. So a finger that slides down and back up (which scrolled two slices) is not a tap, and neither is a sideways swipe or a push past the last slice; those do nothing to the controls. The slice number now has a fixed place in the top-left corner with the NOT EXACT warning right under it; the live strip, when on, is a thin line along the bottom edge that the picture sits above and the controls never cover. Option A is for phones and tablets; a desktop keeps today's bar. In landscape the tapped-up controls cover about a sixth of the slice while they are shown. The smallest trial is about 70 lines, not 40, because the pieces placed from the bar's height today need fixed places. Nothing is built.
