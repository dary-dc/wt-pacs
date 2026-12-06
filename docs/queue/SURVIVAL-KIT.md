state: done
started: 2026-12-06 13:37 UTC
heartbeat: 2026-12-06 15:03 UTC
by: 3DH8jdjd
outputs: claude/device-round-mobile 3ab18ac78 (from 5455acf67: 960cf17af driver, e2894010a test in the gate, 8bad78d02 docs, b3cc55907 storage emptied before each open, 3ab18ac78 rows and read); rows in docs/phone-rows/raw/survival-loopback-2026-12-06/; OUTAGE-WITHHELD-FIX and its review appended; nothing merged, no PR (the kit's branch)
## Resume
Done 2026-12-06. Nothing to resume. SURVIVAL-KIT-REVIEW is due; OUTAGE-WITHHELD-FIX is due.
## Result
1. **Built**: `lab/devices/survival.py` (`phone --dial HOST`, `phone --series` the dry run on `fake_adb.sh`, `loopback --series`),
   reusing `release_round.py`'s adb, page host and DevTools plumbing (`evaluate` split into `devtools`); its page half
   `survival-page.js` (samples every 250 ms, posted each second; a press, a far step or the end in the post's answer) and view-worker
   half `survival-view.js` (arrivals, refusals, withheld, both sessions' resumes); `?survival=` in `lab/viewer/levers.js`.
   `survival_test.py` in the gate: 14 tests, 12 mutants of the derived readings and plans killed. Dry run: plumbing whole.
2. **Measured on loopback** (headless Chromium 158, a synthetic 50-frame HTJ2K series opened exact, 82 MB, relay 8 Mbit/s,
   blackouts in drop mode so dials hang; storage emptied before each open; read in the raw folder's README):
   * O 60 s and 300 s, 4 of 4: give-up at 28.2 s, every owed frame failed, the once-more ask spent within 4.2 s, **40 of 50
     withheld**, the fill never completed. **The predicted defect, measured.** O 10 s, 2 of 2: recovered (a hanging dial outlasts
     it), back 12.0 s; the page's "likely withheld" missed on this rig (the review's S1 branch).
   * H1, 5 of 5: noticed 3.06 s, back 4.76 s, nothing lost. H3, 3 of 3: cuts noticed 3.1, 6.1, 6.6, 12.1 s (fourth 6.6 s once).
   * L (frozen page) 10, 60, 300 s, 6 of 6: one re-dial at the unfreeze, nothing lost.
3. Void and not kept: a first set whose profile cache served the fill from run 3 (now wiped per open).
4. Not run: O-press, I, L-doze, S, H2 (need an AV1 view, cellular or Doze), a phone, a dial that fails at once, dbts_b1.

**For the owner, in plain words.** I built the tool that will run the phone's survival tests: it opens the viewer on the phone,
waits until the series is partly loaded, then switches radios off, hands over from Wi-Fi to mobile, or locks the screen, and
records every frame's arrival, every reconnection and every slice the viewer gives up on. Before any phone, I ran the same
tests in a cloud browser with a fake network that can be cut. The worry from the code review is real. If the network is gone for
a minute or more while a series loads, the viewer gives up after about 28 seconds. It asks once more, and that ask fails within a few
seconds because the network is still down. Then it marks every slice still missing (40 of 50 here) as unavailable for the rest of
the visit. They stay blank even after the network returns, until the page is reloaded. A 10-second outage recovered here, but only because this fake
network makes connection attempts hang rather than fail at once, as a phone with no signal likely would. A handover is noticed in
3 seconds and loses nothing, and a frozen page reconnects once when it wakes and loses nothing. Limits: one test browser, a made-up
image series rather than the real DBT one, no phone. The fix is queued as its own row with a review (OUTAGE-WITHHELD-FIX).
