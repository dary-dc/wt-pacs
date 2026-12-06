state: done
started: 2026-12-06 13:11 UTC
heartbeat: 2026-12-06 13:15 UTC
by: kJYNmsUv
outputs: claude/device-round-mobile 5e3e7a78d (the page, two blockers fixed) and 5455acf67 (docs/lines/client.md one entry), from f45db32bc; findings here; nothing merged, no PR (the kit's branch)
## Resume
Done 2026-12-06 13:15 UTC. Nothing to resume. SURVIVAL-KIT is due (no blocker open).

## Scope

Read only, nothing run. `docs/phone-rows/survival-device.md` at `claude/device-round-mobile` `f45db32bc`, every claim against
`claude/release-2026-12-07` `972b5fe3b` (`client/transport/downloader.js`, `consumer.js`, `client/view/controller.js`,
`client/view/store.js`), `docs/ARCHITECTURE.md` §Session survival and `docs/adr/transport-idle-sessions.md` at `claude/lossless-back`
`6e822654a`, RFC 4787 REQ-5 and RFC 9002 §6.2.2 for the two quotes. Chromium's throttle source not re-read here (the page quotes
ARCHITECTURE.md, which quotes it). Android commands checked against their documented forms only, not on a phone.

## The predicted defect: confirmed from the code (theory; not run anywhere)

Chain, at `972b5fe3b`:

1. `watch` (downloader.js 590-598): no byte for `quietMs` (3 s, set only at `start`, line 782, doubled at each silence re-dial,
   never reset) while frames are owed calls `lost(true)`.
2. `resume` (634-655): `session = null`; up to `tries` (5) `connect()`, each failure followed by `sleep(redialMs)` (1 s); then
   "the session was lost and could not be re-dialled": every `wanted` and every on-wire record is `fail(i, reason, true)`.
3. The view (`controller.refused`, 405-416): a `lost` frame not in `#lostOnce` is added and `#askAgain` sends the want again.
4. That want reaches `command` -> `live()` (874-882): one `connect()`, **no retry**; it throws `DialError`, and the catch (962-967)
   fails **every index of the want** with `lost = true`.
5. Now in `#lostOnce`: `store.withhold(i)`. `store.withheld` is never deleted or cleared anywhere in `client/`: blank until reload.

Sharper than the page says: **the once-more ask is spent within milliseconds of the give-up**, not after any wait, so it guards
nothing during an outage. With dials failing at once (no network), the give-up is about 3 + 5 x (dial + 1 s) = ~8 s after the last
byte, and every frame owed in the want is withheld then. Scope corrections (minor, below): "every frame not yet arrived" is
"every frame owed in the want at the give-up" (the want stops at the window); a frame outside the window is asked later and arrives.
Exact (lossless) asks do not have this defect: `#fetchExact` on `err.lost` waits and re-asks every 1 s (`EXACT_RETRY_MS`).

**A V0 must for STABLE-V0-SWEEP: yes** (recommended). Any outage longer than ~8 s with view frames owed (a lift, a tunnel, a router
restart) blanks those slices for the session, with no path back but a reload; it is a correctness fault, not a tuning question,
and the page's own rule already calls it a must. Its fix is its own row with its review (SURVIVAL-KIT's brief); two shapes, not
built or compared: keep a lost view frame owed and re-asked while wanted, as Amendment 13 does for exact asks; or clear
`#lostOnce` when the downloader reports `resumed`. SURVIVAL-KIT's loopback O cell can show the defect before any phone.

## Blockers (fixed on the page, `5e3e7a78d`)

* **B1, cell O could pass for no reason.** It opened the view (23.2 MB, 50 frames, the want a window) and cut at the 10th frame;
  on a strong Wi-Fi the rest can arrive before `adb` turns the radios off, so nothing is owed, `watch` returns at once (line 593)
  and the run shows no defect. Fixed: O opens the exact series as H1 does, and **a run counts only with frames owed at t0** (fewer
  arrived than asked, one in the second before t0), else void and rerun; each run first sets both radios to its starting link.
* **B2, the false re-dial was read from a field that never moves.** "A resume while `closed` was still false": the page's
  `stats().closed` is consumer.js's `#closedReason` (line 194), the client's own closure, null through every resume; the session's
  closure lives in the worker and never reaches the page. So every resume read as false, and the rule on `stallMs` could not be
  applied. Fixed: a resume in a cell with no cut (S, I, L) and no network change in the 10 s before it.

## Should-fix and minor (not fixed: the brief allows fixes for blockers only)

* **S1, O's prediction rests on dials failing at once with no network** (theory, not read at Chromium's source). If a dial instead
  hangs until `dialMs`, which doubles on each `DialTimeoutError` (5, 10, 20, 40, 80 s), the give-up comes ~160 s after detection:
  O-10 and O-60 recover and only O-300 withholds. The page should state both branches; the record's dial times decide which.
* **m1**, O-60/300's "every frame not yet arrived" should read "every frame owed in the want at the give-up" (controller.want, the window).
* **m2**, the record's `inFlight` counts the consumer's `requestFrame` waiters (exact asks), not the view's want: zero during a view
  fill. B1's validity reads arrivals instead.
* **m3**, the data budget: H1-H3 and S are 19 runs; at "about 107 MB a run" that is 2.0 GB, not 1.5. Per cell (derived): H1 ~0.45,
  H2 0.1-0.5, H3 ~0.2, S ~0.65 GB, so 1.4-1.8 GB; O now on Wi-Fi uses no cellular data. The total stands as an upper bound only.
* **m4**, H2 and H3 depend on Android keeping or dropping the old network (lingering), unread; H3's 3, 6, 12, 24 s holds only if
  each handover is detected by silence, as the page says.

## Checked and true

Items 1-5 of §What the client does today against the code (the deadlines at line 29; `dialMs` reset in `adopt`; the triggers at
892-893 and consumer.js 256-263; `MAX_DIAL_MS` 120 s); 6.55 s n = 7, 3 016 ms [3 012-3 028], 3 of 7 false re-dials, 9.3 s, 0 PSKs in
216 dials, the 15 s ping and 30 s advertised idle timeout, all as cited; RFC 4787 REQ-5 and RFC 9002 §6.2.2 quoted verbatim; the
Doze commands as Android's "Test with Doze" documents them.

## For the owner, in plain words

The phone protocol is sound to build once two holes are closed, and I closed them on the page. First, the long-outage test could
have passed by accident: if the series finished downloading before the radios went off there was nothing to lose; now it uses the
large lossless series and a run only counts if frames were still coming. Second, the "false reconnect" count read a field that
never changes, so every reconnect would have looked false; it now counts reconnects only where nothing was cut. Reading the code
confirms the defect the protocol predicts (theory, not yet run): when the network is gone for more than about 8 seconds during a
download, the client gives up on the frames it was waiting for, tries each once more immediately, while the network is still
down, and then marks them unavailable for the rest of the session. Those slices stay blank until the page is reloaded, even after
the network comes back. The lossless button does not have this fault: it keeps retrying. I recommend treating this as a must-fix
for V0; the fix needs its own row and review.
