state: done
started: 2026-12-03 23:17 UTC
heartbeat: 2026-12-03 23:57 UTC
by: cMXV7UG7
outputs: draft PR 487 "Release 2026-12-03" from claude/release-2026-12-03 into main (Amendment 15), findings in its body (RELEASE-NEXT-REVIEW/pr-body.md); pointer comments on 485, 481, 483, 484; gate whole on ba40a884f (RELEASE-NEXT-REVIEW/gate-ba40a884f.txt); probes visitor.mjs, bar.mjs; rows tour/, tour-off/, bar/; rows RELEASE-NEXT-FIX and -FIX-REVIEW appended. Not merged.
## Result
Verdict: **one blocker, B1**; PR 487 opened, not merged. Read at ba40a884f; 0d614a8aa and 815b6b9f7 after it are NOISE-AND-QUALITY's documents only.
1. Gate whole on ba40a884f: GATE OK in 710 s, 5 skips by name (native painter and window, stacks end to end, cross-codec/Firefox, the nginx host check).
2. Deploy image built (REGISTRY=mirror.gcr.io/library after a Docker Hub 429; BUILD_CA the proxy's CA), EVERY_SERIES=1, reports on and off. Measured.
3. Visitor's tour (visitor.mjs, own probe), dbts_b1 and usb_cine, desktop 1366x768 and emulated Pixel 7, reports on and off: 8 tours, every claim held (list, wheel, finger 8 px a slice, pinch, keys, lossless stays, strip, cine, report saved and sent, reopen).
4. **B1 blocker**: on a phone the default bar leaves the status line 6 px (Pixel 7; main 189 px, "frame 1 of 50 ..." now "f."), 0 px at 320 px where the report button is off screen (398 of 320). Cause: finger button (94 px) and report button (68 px); RELEASE-NEXT's fit check ran before FINGER-SCROLL merged. Measured with bar.mjs on main's and this image. RELEASE-NEXT-FIX appended.
5. M1: the report's firstPictureMs is the first exact picture (ADR's definition): null on the default AV1 view without a lossless press, the press's time with one (8.0-12.9 s here). Next release.
6. N1 sent reports from the emulated phone carry the host UA (likely emulation); N2 Space/Enter on report/send toggles cine; N3 the console 404 without reports.
7. PR 485's body corrected in 487's: the pointer lines on 481, 483, 484 did not exist (added now).
Fixtures and limits: dbts_b1 (50 x 2560x3328, 10-bit) and usb_cine (64 x 512x512) at Q 8 from demo-series.sh; one 4-core container, loopback, headless Chromium on SwiftShader; phones emulated only (Pixel 7, iPhone SE's width in Chromium); nothing timed against main.

**For the owner.** I used the release as a stranger would, on a laptop-sized screen and an emulated phone, with a real breast tomosynthesis study and an ultrasound clip, and everything worked: the list, the wheel, the keys, the finger scroll, the pinch, a lossless slice that stays lossless, the live strip, cine, the report saved and sent. The full check suite is green. One thing is worse than today's main: on a phone, the two new buttons (finger mode and report) squeeze out the line that says which slice you are on, and on a small phone the report button falls off the screen. It is a small layout fix, queued as RELEASE-NEXT-FIX with its review; after that, PR 487 is ready for your word. Also, the report's "first picture" is really the first lossless picture, worth renaming next time. Owner decision: merge #487 into main, once RELEASE-NEXT-FIX-REVIEW has merged the fix.
## Resume
Done. Next: RELEASE-NEXT-FIX (B1), then its review, then the owner's word on PR 487.
