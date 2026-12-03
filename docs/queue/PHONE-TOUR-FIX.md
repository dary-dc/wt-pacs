state: done
started: 2026-12-03 22:29 UTC
heartbeat: 2026-12-03 22:53 UTC
by: kATMSe5K
outputs: claude/phone-tour 1bafd25e5 (claude/release-next c2176f34b merged at 3ce65a1da; names 638ed8f13; units ce2746212); no PR, no merge (a tool, PHONE-TOUR's brief); the dry walk's pictures and results.json replaced in docs/queue/PHONE-TOUR/
## Resume
Done. Nothing owed by this row; PHONE-TOUR-REVIEW is due.

## Result

1. **Names** (brief item 1): one name a part, the same on the line, the card's heading and the last table: *light view*, *fine view*, *preview first*,
   *lossless only*, *ultrasound clip*. The card's words carry no codec letters; the setting stands once, small, under them ("AV1 at quantizer 24, in
   groups of 16 slices", "HTJ2K, lossless"…). *Digest* became "checked against a fingerprint of them". `tour_test.py` holds it (two mutants killed:
   a setting put back in the words, a setting emptied).
2. **The partial series** (item 2): parts 3 and 4 say on their card "Only the slices near the reader are brought, not the whole stack: the rest would
   come as the reader moves on"; the line and the table say *near the reader: 60.5 MB* in place of *not yet: 60.5 MB of 107.4 MB*. Source:
   `client/README.md` §Deliveries, timed ("Fill is the memory window's frames (256 MiB: `dbts_b1` 15 or 16 of 50)"), plus the 20 slices passed.
3. **The slice that stays lossless** (item 3): `claude/release-next` at `c2176f34b` merged (one conflict, `docs/lines/client.md`, both entries kept).
   Part 2's end picture (`2-end.png`) shows slice 26 after the step away and back with *✓ Lossless* and no button back; the card says "the slice stays
   lossless". Source: `client/README.md` §Optimal quality ("a slice asked exact has one picture from then on, the exact one").
4. **A false sentence corrected**: part 5's card said "A breast ultrasound clip"; `uscine_crc1` is "ultrasound cine, B-mode liver (biopsy)"
   (`docs/FIXTURES.md` line 523). It now says "one ultrasound clip of a liver biopsy".
5. **The dry walk again** (item 4; *measured*, two runs, the second kept; headless Chromium 1243 from Playwright's install on one cloud container,
   SwiftShader, loopback, no link shaping, 412 × 915 CSS px): first pictures 788 / 638 / 385 / 532 / 382 ms; whole series 4.4 s 1.6 MB, 5.3 s 23.5 MB,
   0.19 s 0.3 MB; parts 3 and 4 near the reader 60.5 of 107.4 MB. The same five parts and moves; the walk about a minute. Nothing ran off the screen
   (the walk's own overflow check). All eleven pictures looked at and copied over the old ones; `dies-*` and `missing-5-end.png` are the first
   run's failure pictures, not made again, and still show the old names.
6. **Every sentence on the screen**, cited: 9.4 a second = one step every 106 ms (`PACE` in `tour.py`); sizes are the series' files; "the lightest
   view, the furthest from the original": quantizer 24 costs 6.7–6.9 dB PSNR against 8 on `dbts_b1` (*derived*, `docs/phone-rows/view-feel.md`) and is
   the smallest form here (1.6 MB); "half-size picture first, then the rest": `client/README.md` §Deliveries (level 1, each side halved); "each
   compressed on its own": G 1; numbers and units now never split at a line's end.
7. Gate: `scripts/gate.sh --quick` green on `ce2746212` (611 s; skips: nginx, Mesa, Xvfb, the stacks' fixtures, the decoders' rebuild by `--quick`);
   the last commit touches only `docs/lines/client.md`.

**For the owner, in plain words.** The tour now speaks like a person, not a codec manual. Each of the five parts has one short name, the same
everywhere it appears: light view, fine view, preview first, lossless only, ultrasound clip. The card before each part explains it in ordinary words,
with the technical setting in one small grey line underneath for anyone who wants it. The two parts that never bring the whole stack now say why on
their card: they fetch only the slices around where you are looking, and the rest would come as you move, so "60.5 MB" reads as what was brought,
not as something that failed to finish. The tour's branch now carries the next release, so in the fine view the slice you press Lossless on stays
lossless when you step away and come back, and the card says so. One thing on the screen was wrong and is fixed: the ultrasound clip is a liver
biopsy, not a breast. It ran end to end again in a headless browser the size of a phone, and every picture was checked; it has still not run on a
real phone.
