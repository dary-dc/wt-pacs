state: done
started: 2026-12-24 23:40 UTC
heartbeat: 2026-12-24 23:43 UTC
by: db4fQeZh
outputs: claude/app-features-by-route, 0c39b87f9, PR 838

## Resume

2026-12-24 23:43 UTC: C8-C10 pushed at 0c39b87f9 on claude/app-features-by-route; next: line-doc size step on a scratch merge onto PR 838's base, then done
2026-12-24 23:41 UTC: reading done; scan2.py rerun at 120 reproduces the review's scan2.txt; by hand four CSS/HTML rows used past 120/17.4 (vertical slider 124, viewport-fit 135, @starting-style 117/17.5, -webkit-slider iOS 18); next: C8 edits on claude/app-features-by-route (n36, floor 120 kept with the slider's cost), bcd.py rows
2026-12-24 23:40 UTC: claimed. Next: the brief.

## Result

Done. `docs/app/evidence/features-by-route.md` on `claude/app-features-by-route` was corrected in place at `0c39b87f9`, with the changes marked C8 to C10. PR 838 is updated and not merged.
B1 (C8): a new need, n36, "the CSS and HTML the controls need", has its §1 row with files and its §3 cells from MDN 8.1.14 (*source*). Six rows were added to `bcd.py` and `bcd.txt` was regenerated. The floor stays 120. By the page's own rule ("met, or done without at a cost we can name"), on WebView 120–123 the slice slider stays horizontal in its 2 em column (*theory*, not run). One finger on the picture still steps every slice, since "finger: slices" is the default. That cost is named in §In short, §2, `docs/app/README.md` and the owner's paragraph.
M1 (C9): `viewport-fit` has a cell per route: WebView 135, iOS 11. Android's own page is quoted: "Apps are edge-to-edge by default on devices running Android 15 if the app is targeting Android 15 (API level 35)." That the bar may then sit under the navigation bar is *theory*. The fix belongs to the shell, so no floor changes.
m1 to m3 (C10): `@starting-style` (17.5) and `::-webkit-slider-*` (18) move no iOS cell. The files the CSS was read from are named under Fixtures. A probe case was added as §6 item 13.
Checked: the review's `scan2.py` over its `files.txt` at 120/17.4 reproduces its `scan2.txt` byte for byte. Each CSS and HTML row past the floor was read by hand, and only n36's four are used. The comment budget passes. A scratch merge onto `claude/app-options` is clean, and every line doc is within 12 288 bytes. The full gate was not run: the change is docs plus one Python list.
No fix row: the cost falls only on WebView or Chrome 120–123. The Play store updates both, outside our release, and no app route ships yet. §6 item 13 lets the probe confirm it on an emulator.
For the owner: on old Android web views (120 to 123) the slider on the right is drawn sideways and too narrow to drag. A finger on the picture still moves through every slice, so we keep 120 as the oldest web view and say what is lost, rather than raising it to 124. Separately, an Android app drawn edge to edge on a web view older than 135 must leave room for the phone's own buttons itself.
