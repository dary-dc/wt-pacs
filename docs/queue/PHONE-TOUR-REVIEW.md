state: done
started: 2026-12-03 23:06 UTC
heartbeat: 2026-12-03 23:18 UTC
by: VAUfNbLJ
outputs: findings here; line entry claude/phone-tour d7be3f383 (docs only, gate not run); read claude/phone-tour at c7980e2f1 (PHONE-TOUR-FIX 1bafd25e5 and FINGER-PHONE-CHECK on it); no blocker, no fix row; nothing pushed to the branch but its line entry
## Resume
Done. Nothing owed by this row.

## Result

**Verdict: no blocker.** The tour runs from a fresh clone by its own words, twice in a row, clean; five findings, none blocking, none appended as rows.

**How it was run** (*measured*; one 4-core cloud container, x86_64, no GPU, headless Chromium 1243 (Playwright's) through a two-line `CHROME=` wrapper as the README says for a host
without podman; loopback, no link shaping; SwiftShader): a fresh `git clone --branch claude/phone-tour`; `lab/av1/fetch_data.sh dbts_b1 uscine_crc1` (PYTHON=python3.11),
`ingest/tools.sh`, `lab/devices/feel/series.sh`, `scripts/demo-series.sh demo-series uscine_crc1`; then `lab/devices/tour.sh dry` twice, back to back.

| part | run 1 first picture | run 1 brought | run 2 first picture | run 2 brought |
| --- | --- | --- | --- | --- |
| light view | 1405 ms | whole in 5060 ms, 1.6 MB | 711 ms | whole in 4574 ms, 1.6 MB |
| fine view | 793 ms | whole in 5440 ms, 23.5 MB | 766 ms | whole in 5505 ms, 23.5 MB |
| preview first | 364 ms | near the reader 60.5 MB | 443 ms | near the reader 60.5 MB |
| lossless only | 546 ms | near the reader 60.5 MB | 634 ms | near the reader 60.5 MB |
| ultrasound clip | 271 ms | whole in 275 ms, 0.3 MB | 291 ms | whole in 134 ms, 0.3 MB |

Each walk about 59 s; no card or line ran off the screen (the walk's own check) in either run; every store emptied before its part; the second run needed nothing
removed by hand (the lock released, ports free, the dry profile made anew). A series removed from `demo-series/` is refused by name before anything starts
(tried: `dbts_b1-q24-g16`). The fixtures' limits: one DBT volume and one ultrasound clip, loopback only; no phone.

**The brief's questions.**

1. *Every number the open's own, by the page's clock*: yes. *First picture* is the view worker's paint time on `timeOrigin + now()` (`client/view/clock.js`: "comparable between
   the page and its workers") minus the frame page's `performance.timeOrigin`; *whole series* is the frame page's `performance.now()` when the arrivals count reached the series'
   entries, polled every 50 ms through the view worker, so it may be up to about one poll late (theory, from `tour-page.js`). Bytes are the arrivals the client counted;
   the cards' sizes are the files (`.sbnd`), so the card's 1.6 MB (1 628 174 B) and the line's 1.6 MB (1 626 800 B arrived) differ by the file's framing only.
2. *Every sentence true for the series shown*: re-read against the series built here: 50 slices and 21 frames (their metadata); 23.5 / 107.4 MB = 22 % (23 479 346 / 107 410 091);
   1.6 MB, 0.3 MB, 107.4 MB the files; 9.4 a second = `@106` (1000/106 = 9.43); the middle slice is 26 of 50 and `2-end.png` shows it *✓ Lossless* after the step away and back;
   "a liver biopsy" is `docs/FIXTURES.md`'s "ultrasound cine, B-mode liver (biopsy)"; "three times round" holds by the clock (3 × 21 frames at the page's cine rate), not by a count.
   PHONE-TOUR-FIX's citations stand. One sentence is loose (M2).
3. *A second run starts clean*: yes in the dry run (above). On the phone the store is emptied before every part the same way; Chrome's HTTP cache is not, which is the phone's normal state.
4. *What a real phone could stop that the dry run cannot see, and does the command say what to do*:
   * **Certificate warning**: none expected. The page comes over `adb reverse` from 127.0.0.1 (a secure context); WebTransport is pinned by the certificate's hash, 10 days long,
     renewed within a day of its end by `gen_dev_cert.sh --if-needed`. But the dry run also passes `--ignore-certificate-errors-spki-list`, so a pinning failure would not show dry;
     the same kit's path ran on the phone in VIEW-FEEL. Nothing to say to the reader.
   * **The recorder's bar and countdown**: step 3 says to start it and wait for its countdown; the full screen then covers the status bar. Said.
   * **The screen's sleep**: the kit sets *stay awake while plugged in* and the walk holds a wake lock; a locked phone is waited for with "unlock it". Handled, said.
   * **Notifications, power saving, VPN, tethering**: step 2. Said. **Heat**: no 25-a-second scroll; nothing else to do in one minute.
   * **Full screen refused**: printed, the walk goes on. **adb dropped**: waited for, "plug it in again". **Chrome closed at the end**: the last prompt says so.
   * Not said: see M4.

**Findings (none a blocker).**

* **M1, the first part is a colder open than the rest.** *Light view*'s first picture took 1405 ms in run 1 and 711 ms in run 2; every other part moved under 100 ms between runs, and the
  browser profile was new in both runs, so the browser's cache is not the cause; the host's is likely, *not shown*. The last card sets the five side by side, so the first part
  looks slower than it is. Either one untimed open before part 1, or a line on the last card that part 1 includes the first contact with the host.
* **M2, part 3's card says "No compressed view"**, but the half-size picture and the rest are compressed too, losslessly (107.4 MB against 852 MB of raw 16-bit pixels, *derived*:
  50 × 2560 × 3328 × 2 B). After parts 1 and 2 taught "compressed" as "small, approximate", the reader may take it right, but the sentence is not true as written: "No approximate
  view" says what is meant.
* **M3, the clip's whole series can be on the line before its first picture** (run 2: whole in 134 ms, first picture 291 ms): true, the bytes came before the decode and the paint, but
  a viewer may read it as an error. A clause in README §The tour (*whole* counts bytes, *first picture* counts the paint) would do.
* **M4, the full-screen message can blame the wrong thing.** `fullscreen()` returns False on any error reaching DevTools, so if the laptop's port 9222 is already held (a desktop
  Chrome with remote debugging, say), `adb forward` fails quietly and the line printed is "the browser said no". Harmless to the walk; the message could say "or DevTools not reached".
* **M5, outside the tour: the clip plays at 10 frames a second, not its 32.** Neither `uscine_crc1`'s nor its view's metadata carries `frameTimeMs` or `cineRate`, so the viewer's
  cine falls back to 100 ms a frame (`client/viewer/viewer.js`, `cineFps`); `docs/FIXTURES.md` lists the clip at 32 frames/s. The tour shows what the viewer does, so it is faithful;
  but the recording will show the clip about three times slower than it was acquired. For the ingest or the next queue, not this tool.

**For the owner, in plain words.** I took the tour's branch as a stranger would, built every series it needs from nothing, and ran the dry tour twice in a row. Both runs went end
to end in about a minute, nothing ran off the screen, and the second run needed no cleaning up. Every time on the thin line is measured inside that very open, by the page's own
clock, and every sentence on the cards matches the series it introduces. The phone-only risks (the recorder, the screen going to sleep, notifications, a locked phone, a cable
pulled) are each either handled by the command or told to you before the start. Five small things are worth knowing, none stopping the tour: the first part looks slower than
the others because it is the first contact with the server; one card says "no compressed view" where it means "nothing approximate"; the clip's bytes can arrive before its
first picture, which is right but can look odd; a busy port on the laptop would be reported as the phone refusing full screen; and the ultrasound clip plays at 10 frames a
second rather than its recorded 32, because its files do not say its speed. That last one is the viewer's, not the tour's, and worth a row of its own.
