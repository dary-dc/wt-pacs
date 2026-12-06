# Session survival, the loopback analogues, 2026-12-06

The cells of [`../../survival-device.md`](../../survival-device.md) that have a loopback analogue, run before any phone to test the
page's theory. **Measured**, on the rig below only; nothing here is a phone's answer.

## Rig and fixtures

* Code: the release's client at `claude/release-2026-12-07` `972b5fe3b`, with `lab/devices/` and `lab/viewer/levers.js` from
  `claude/device-round-mobile` `b3cc55907` copied over it (the kit's branch is behind the release; the copy also carried the kit's
  older `lab/devices/decode-worker.js`, which the viewer does not load).
* Browser: Chrome for Testing 158.0.8127.88 (Playwright's), headless, SwiftShader, a fresh profile, the site's storage emptied
  before every open (`wipe.html`); one 4-core cloud container.
* Series: synthetic, `lab/scripts/gen_htj2k_fixtures.sh g1024` at `FRAMES=50` (1024 × 1024, 16 bits, about 1.6 MB a frame), packed
  by `pack-series`, 82 MB, opened whole as the exact delivery (no AV1 view: no encoder here). **Not `dbts_b1`**, which is not in
  the container; no optimal-quality view, so no Lossless button.
* Link: `lab/scripts/link_impair.py --udp 5433:4433 --delay-ms 10 --rate-kbit 8000 --rate-up-kbit 8000`, so a fill takes about 87 s
  and outlasts each action. The radios off: the relay's `blackout` in `drop` mode, every datagram both ways dropped until the link
  returns. ~~So a dial **hangs** rather than failing at once (the review's S1 branch, not a phone's likely one).~~ *Corrected
  2026-12-06 by its review*: a dial into this blackout neither hangs nor fails at once; Chromium ends it itself at **4.0 s**
  [4 005–4 033 ms, 3 dials], "Opening handshake failed", before the client's 5 s `dialMs` (*measured*, the review's `dial-probe.txt`, linked below). A handover: the
  relay's `cut` (the old path dead, a new port served). The lock: DevTools `Page.setWebLifecycleState` `frozen`, then `active`.

```bash
CHROME="$CHROMIUM --headless=new --no-sandbox --enable-unsafe-swiftshader" CHROME_FLAGS=--remote-debugging-port=9222 PROFILE=/tmp/p \
  python3 lab/devices/survival.py loopback OUT --series g1024.sbnd --cells O,H1,H3,L
```

`rows.jsonl.gz` holds every run whole (the samples every 250 ms, the page's events, the derived readings); `read.txt` is the table.
`dry-phone.jsonl.gz` is the phone path's dry run (`survival.py phone --series`, `ADB=lab/devices/fake_adb.sh`, one H1 and one S):
the plumbing works end to end; the fake's radio commands do nothing, so nothing is noticed there, as expected. A first set was
void and is not kept: from its third run the profile's cache served the fill, so nothing was owed at t0; the storage is now emptied
before every open.

## Against the predictions

| cell | runs | measured | prediction | read |
| --- | --- | --- | --- | --- |
| O, 10 s | 2 | resumed 10.28 s after the cut, a frame 1.7 s later, 0 withheld, fill completed | likely withheld (dials failing at once) | **miss on this rig**: ~~a dial that hangs outlasts a 10 s outage; S1's branch~~ *corrected 2026-12-06*: the second dial, sent at about 8 s (3 s of silence, a 4 s dial, 1 s), is still in flight when the link returns at 10 s (*derived*) |
| O, 60 s | 2 | at 28.2 s every owed frame (10 to 49) failed, the once-more ask failed within 4.2 s, **40 withheld**, fill never completed in the 120 s after the link returned | every frame not yet arrived withheld | **hit**: the defect, measured |
| O, 300 s | 2 | the same, to the millisecond: give-up at 28.2 s, 40 withheld | the same | **hit** |
| H1 | 5 | noticed 3.06 s [3.056–3.064], back 4.76 s, 0 failed, 5 of 5 fills completed | ≤ 3.2 s by the silence, 0 failed | **hit** (the relay's 3 016 ms again) |
| H3 | 3 | each cut noticed 3.1, 6.1, 6.6, then 12.1 s after it (the fourth 6.6 s in the third run), 0 failed | 3, 6, 12, 24 s if each is noticed by the silence | the doubling seen; the third and fourth sooner than predicted (not explained here); the fourth past 10 s in 2 of 3 runs, the rule's call for resetting the wait |
| L, 10, 60, 300 s | 2 each | the page frozen (worker included: the fill took 10, 60, 300 s longer), one re-dial 63–89 ms after the unfreeze, a frame 1.7 s later, 0 failed | one re-dial at unlock, 0 failed | **hit**; the re-dial counts as a false re-dial (the session was not cut) |

The give-up at 28.2 s in all four long outages is measured. ~~How it splits between the silence (3 s), the dials' deadlines
(5 s, doubling) and the pauses (1 s) is not, since the rows keep no dial times.~~ *Corrected 2026-12-06 by its review*: the split
is **derived** from a measured dial: 3 s of silence, then five dials each ended by the browser at 4.0 s and each followed by the
1 s pause (`resume` in `client/transport/downloader.js`: `tries: 5`, `redialMs: 1000`), 3 + 5 × (4 + 1) = 28 s; `dialMs` never
doubles, since the error is the browser's `WebTransportError`, not the client's `DialTimeoutError`. So on this rig an outage
withholds frames only when it outlasts about 25 s after detection. To a port nothing listens on, a dial fails in 2–27 ms (the
protocol's "fails at once" branch), whose give-up is about 3 + 5 × 1 = 8 s (*derived*, not run): what a phone with no network
is predicted to do. The probe: `claude/work-ledger:docs/queue/SURVIVAL-KIT-REVIEW/dial-probe.txt`.
In O, `noticed` (`read.txt`'s `noticed_ms`) is the **give-up**, not the detection: no resume succeeds and nothing is refused
before it, so 28 252 ms reads for an outage the downloader detected by the silence at about 3 s; the rows keep no field for the
downloader's `lost`. The 1 640 refusals a run are 40 frames, each want
of the owed frames failed whole as it is sent again: the view's once-more ask is spent within about 4 s of the give-up, so it
guards nothing during an outage (SURVIVAL-DEVICE-PROTOCOL-REVIEW, read from the code; here measured).

**Scope**: one browser build, headless, loopback, a synthetic HTJ2K series opened exact, drop-mode blackouts (each dial ended by the browser at 4 s), a
frozen page for a lock. Not run here: O-press, I, L-doze, S and H2 (they need an AV1 view, a cellular network or Doze), a phone,
a real link, a dial that fails at once.
