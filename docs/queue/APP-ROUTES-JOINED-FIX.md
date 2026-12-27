state: done
started: 2026-12-27 07:42 UTC
heartbeat: 2026-12-27 07:48 UTC
by: 4BunKtkc
outputs: claude/app-routes-joined, adf75e17c, PR 1064

## Resume

2026-12-27 07:47 UTC: README fixed a6fc7e4e6, line doc adf75e17c pushed; scratch merge onto claude/app-docs-gather: line docs within 12 288, links 3 unresolved (pre-existing, 4 on target). Next: PR 1064 body note, ledger.py done.
2026-12-27 07:44 UTC: claimed 07:43; no commits yet. Next: edit docs/app/README.md on claude/app-routes-joined (B1-B5 from docs/queue/APP-ROUTES-JOINED-REVIEW/findings.md), push, update PR 1064, docs/lines/app.md, ledger.py done.
2026-12-27 07:42 UTC: claimed. Next: the brief.

## Result

Done 2026-12-27. B1 to B5 of `docs/queue/APP-ROUTES-JOINED-REVIEW/findings.md` closed in `docs/app/README.md` on `claude/app-routes-joined` (`a6fc7e4e6`, line doc `adf75e17c`), PR 1064 updated. Text only; nothing re-run.
B1: every viability word and every cell before §Results now gives the documents' answer from `features-by-theory.md` (by its [w*]/[p*]/[t*] key), or says "not documented". Five trial rows were added to §Results to hold what the cells used to cite: route 0, the decoders, WebKit's paint, the links and the all-Rust slider. Several words changed. Compose, React Native, Flutter, MAUI and all-Rust on Android are now "viable if": our picture is drawn in the toolkit's surface. All-Rust on the iPhone is "not known": Slint's wgpu texture on iOS is not documented, and Slint's iOS support is a "tech-preview".
B2: route 0's Android trial is named as a stand-in server (`wt_server.py`, aioquic). Our server has not run in an Android web view.
B3: the shells table (plain, Capacitor, React Native) and the plain words say the Android paint fails the viewer's check in every arm. The ways that were read and not run are named.
B4: the all-Rust result comes from the flick branch's rows. With the fix, every arm passed 15 of 15. Nothing faster than 200 ms was tried. The drag-fix branch's 200 ms misses come from an app without the flick's fix, so they are superseded for the slider.
B5: "tens of lines" is replaced by the shell's piece of work (`pieces-of-work.md` §A). `grep lines` shows only the corrections' quotes.
Minors closed where a cell changed: m1, m3, m4, m8, m9, m12, m13, m14, m26, and parts of m10 and m23. Left to the gathering row: m2, m5–m7, m11, m15–m22, m24, m25, m27, m28, and the rest of m10 and m23.
Checked: a scratch merge onto `claude/app-docs-gather`. The line docs are within 12 288 bytes (`app.md` 12 275). The link check shows 3 unresolved, all already on the base (it has 4). The full gate was not run, CI did not run, and no PR was opened.
In plain words: the app page called ways possible partly because our own tests had worked. It now says what the platforms' documents promise, and puts the tests after that as checks. Several ways go from "works" to "works if the toolkit lets our picture be drawn". One test is now marked as having used a stand-in server, not ours. Another is marked as failing the viewer's own picture check on Android.
