state: done
started: 2026-12-03 21:08 UTC
heartbeat: 2026-12-03 21:48 UTC
by: PR5mfMud
outputs: claude/phone-tour bb2d84dc6 (from main cf8e0176a; claude/view-feel and claude/memory-churn merged); no PR, no merge (the brief); screenshots and the dry walk's results in docs/queue/PHONE-TOUR/
## Resume
Done. Nothing owed by this row; PHONE-TOUR-REVIEW is due.

## Result

1. **The command**: `lab/devices/tour.sh phone` (builds the server, the certificate, checks adb, prints the firewall line, "start the recorder", Enter, counts
   ten seconds, walks); `desktop` rehearses in this host's Chrome; `dry` runs headless at 412 x 915 CSS px with a screenshot per card and per part's end;
   `--parts 1,2` runs some. `lab/devices/README.md` §The tour. Files: tour.sh, tour.py, tour.html, tour.js, tour-page.js, tour_test.py (in the gate).
2. **One Chrome, one tab**: the walk page shows a card for 2.5 s while it empties the site's storage, then loads the viewer in a frame under one 24 px line
   (it covers no picture). The tour's own host lets its origin frame the viewer (`frame-ancestors 'self'`); the product's policy is unchanged.
3. **The dry walk** (headless Chromium on one 4-core cloud host, loopback, no link shaping; *measured*, one run, `results.json`): first pictures
   622 / 660 / 421 / 415 / 239 ms; whole series here 4.2 s 1.6 MB (Q 24 G 16), 5.3 s 23.5 MB (Q 8 G 1), 0.24 s 0.3 MB (clip); the preview and lossless
   parts are not whole by their end (60.5 of 107.4 MB): those deliveries fetch only the memory window and the slices passed. The walk took about 55 s.
4. **Failures on the screen**: a series removed mid-walk (`missing-5-end.png`: the viewer's own 404 in a red line) and a series-server killed mid-part
   (`dies-2-end.png`, `dies-3-end.png`): each part says so, the walk goes on to its last card. A series missing at the start is refused by name in the terminal.
   Nothing ran off the screen: the dry walk measures the line and each card and fails if one overflows (it caught two long lines, since shortened).
5. **Not merged**: `claude/lossless-stays` (its review not done); README names `git merge origin/claude/lossless-stays`. So part 2's step away and back shows the
   AV1 view again, as the release does today (`2-end.png`).
6. **Not tried on a phone**: full screen is asked over DevTools as a tap would (`userGesture`); a phone that refuses keeps Chrome's bar, and the walk goes on.
   Gate: `scripts/gate.sh --quick` green on 1e14b86f0's successor d69c3a183 (PYTHON with the ingest's requirements; skips: Mesa, Xvfb, nginx, the stacks' fixtures,
   the decoders' rebuild); later commits touch only the tour's files. The dry run here used CHROME=a local headless wrapper: this host has no podman.

**The cards' sentences, cited**: quantizer 24 is further from the original than 8 (6.7-6.9 dB PSNR on dbts_b1, *derived*, `docs/phone-rows/view-feel.md` via
`docs/lines/client.md`); groups of 16 / 8 / one from each series' `lossy.g`; "the start of each slice's lossless bytes comes first, a half-size picture of it; then
the rest" is `client/README.md` §Deliveries ("The page asks the prefixes first, then the rests", level 1 = each side halved); "checked against their digest" is
`client/README.md` ("painted ... once its digest matched"); 9.4 a second = a step every 106 ms (`release_round.py`, the mobile round); frame counts and sizes
are the series' own metadata and files (dbts_b1 50 slices, 107.4 MB exact, 23.5 MB Q 8 G 1, 1.6 MB Q 24 G 16; uscine_crc1 21 frames, 1.5 MB, 0.3 MB).

**For the owner, in plain words.** You run one command on the laptop with the phone plugged in; it prints the one firewall line to paste, asks you to start the
phone's screen recorder, and after Enter and ten seconds the phone's Chrome plays the whole tour by itself, in about a minute: the tomosynthesis stack in its
lightest view, the finer view with one slice turned lossless, the resolution preview, lossless only, and the ultrasound clip in cine. Before each part a plain
card says what comes and how big the whole series is in that form against the original (1.6 MB against 107 MB, for example). During each part a thin bar above
the picture shows the part's name, how long the first picture took, and when the whole series was on the phone with its bytes, and every one of those numbers is
read from that very open, never typed in. If a part breaks, the bar turns red with the reason and the tour moves on. It ran end to end here in a headless browser
sized like a phone; it has not run on a real phone yet, so full screen and the recorder are the two things to watch on the first try.
