state: done
started: 2026-12-03 17:26 UTC
heartbeat: 2026-12-03 17:48 UTC
by: pYxf9k2q
outputs: findings here, of claude/window-strip c0c6eab18 (PR 481); probe.mjs, phone.mjs, pictures and time-thin.tsv in docs/queue/WINDOW-STRIP-REVIEW/; rows WINDOW-STRIP-FIX and -FIX-REVIEW appended
## Resume
Done. One blocker, B1: WINDOW-STRIP-FIX is due, then WINDOW-STRIP-FIX-REVIEW. Not merged (the owner's word). The line doc on claude/window-strip was not
updated: a push to that branch was refused to this session; WINDOW-STRIP-FIX carries it.
## Result
Fixtures and limits: the contract's 16-bit grey frame copied 200 and 515 times, a tiny HTJ2K frame; series-server over loopback; headless Chromium 1024x768
on SwiftShader, and a Pixel 7 emulated (412 CSS px); 4-core cloud host. No real phone, no real link, no series beyond memory's budget, so "kept, not decoded"
was seen only at a reopen on demand.
* Cells true (*measured*, probe.mjs): eleven moments (open +0.2, +0.4, +2 s; scroll down 20/40/60; paused; turn up 15/30; settled; reopen) on demand,
  under a fill and under ?window=v0, 200 frames; and v0 at 515 (grouped, 512 cells). Every moment the line's pixels, read back per frame, agree with
  the full-word counts (the frame under the mark excepted); heights 2/4/6/8 px by state; kept never above the OPFS files; under a fill nothing is
  "not asked"; a reopen on demand shows 60 kept, 1 ready, the 60 frames the first visit stored. A scroll over loopback never caught "on the way".
* **B1 (blocker)**: on a phone a tap, the only way to the full words, unfolds the bar but the counts (flex none, no wrap) run 493 px in a 412 px
  screen: "199 not as" is cut and "of 200" is off screen (phone-unfolded.png). The brief asks for them legible at a phone's width.
* M1: unfolded, the bar (164 px) covers the line it explains and 127 px of picture (line at 802-810, bar from 675).
* M2 (by reading, not run): a withheld frame (failed) shows as "not asked for"; the exact frame on request and its own cache are not on the line.
* M3: re-timed after the thin change, 8 interleaved rounds, A/A arm (*measured*): asks step-to-paint S 4.4-4.9 against B 4.7-5.2 ms; fill
  S-B +13.5 ms [-5.2, +37.8], inside the A/A spread (A2-A -26.0 [-96.9, +15.1]); WINDOW-STRIP's 24 rounds had S-B -7.6 [-31.4, +7.3]. No
  slowdown shown; 8 rounds cannot exclude ~20 ms. The fix re-times at 24 if it touches the drawing.
* Tests: unit suites green; the author's mutants stand. Mine: consumer "always kept" killed; no "uncached" on a refused read killed; N1 cache.kept()
  reduced to `listed` survives (pending and memory are empty at the open, its only call: the union is unneeded); N2 the owed loop without `% n`
  survives (a level series' owed wholes untested).

For the owner, in plain words: I opened the page with the strip on and stopped it at eleven moments while it loaded, scrolled down, turned back
and reopened, and each time read the line's colours back pixel by pixel and compared them with its totals and with what is really stored on the
device: they always agreed, and turning it on did not make loading or scrolling measurably slower. One thing must be fixed before it ships: on a
phone the totals' full words are only reachable by a tap, and the tap shows them cut off at the screen's edge, with the line itself hidden behind the
opened bar. A small layout fix; the row for it is queued. Owner decision: whether PR 481 merges once WINDOW-STRIP-FIX-REVIEW finds no blocker.
