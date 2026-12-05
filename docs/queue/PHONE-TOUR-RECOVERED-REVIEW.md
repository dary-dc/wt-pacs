state: done
started: 2026-12-05 20:14 UTC
heartbeat: 2026-12-05 20:10 UTC
by: JXoVybbr
outputs: these findings; `claude/phone-tour` read from `914c0b7bf` to `206502128`, one line added to its `docs/lines/client.md` (`8dfedf2f2`); not merged

## Result

**No blocker.** Read blind: the three recovered commits (`d2c407edb`, `ee87c80f4`, `206502128`) against `914c0b7bf`.

* **The raw rows match what is said of them** (checked, not measured again). Take 1's five first pictures and whole-series
  times in `take1-terminal.txt` (593, 492, 323, 429, 286 ms; 4062, 5025, 288 ms) and take 2's in `take2-results.json`
  (760, 430, 336, 469, 290 ms; 4228, 4959, 285 ms) round to the README's table; the bytes too (1.6, 23.5, 60.5 of 107.4, 0.3 MB).
  Every commit the README and `docs/lines/client.md` cite (`e54cb7bc8`, `28a61fe87`, `03a86502b`, `b1e7072bc`, `445a01d5e`,
  `c5b811b9b`) is on origin. Labelled *measured*, one phone, one run each, "nothing here is a comparison"; fixtures named
  (the phone, the Wi-Fi link, the series and encoder versions); limits named (Chrome's version not recorded; the dry run is
  headless Chromium with a fine pointer, so the desktop's bar). The lost take-1 `results.json`, the screenshots and the film
  outside the repository are each said so. The `docs/lines/client.md` correction keeps the old words and corrects in place.
* **Parts 3 and 4 bring the same 60,505,889 bytes in all three runs**, with 56 and 28 frames: checked, correct. A level series
  sends each slice as its level picture and its rest (`tour-page.js` `wholeSeries`, client/README.md §Deliveries), so the
  same 28 slices near the reader are 56 entries that add up to the 28 exact frames' bytes.
* **The scripts, run as far as this container allows** (no phone, no podman): `bash -n` and `shellcheck -S warning` clean on
  all four; comment budget ok. `film_sheets.sh` ran as committed on a synthetic 45 s 1080 x 2340 H.264 film: 23 frames, two
  sheets of 2700 x 1168, 4.3 s. `narrow_mockup.sh` ran with a stand-in `podman` that runs the container's own headless
  Chromium: a.png, b.png and ab.png of `client/viewer/list.html` at 360 px, the CSS change visible. `strip_cache_check.sh`
  ran against a stand-in `adb`: the six screenshots and their sheet, the touches in the order the README states (the
  downward swipe first). `tour_film.sh` ran against a stand-in `adb` and a stand-in `tour.sh` printing the real
  prompts: armed, the walk started on the recorder's appearance, Chrome closed once it stopped, exit 0. **What needs the
  phone**: every `adb` step of `tour_film.sh` and `strip_cache_check.sh` (the recorder, the swipes, the screenshots, the battery).
* **Nothing private or about a host** found in the diff (no address but 127.0.0.1, no path but `$HOME/opt` and the phone's
  own, no names but the phone's maker and model, which `main` already names as a fixture).

**Notes (none blocks; a lab tool, never merged)**

* N1. `strip_cache_check.sh`'s commands are not complete for a local run: it needs the viewer at the phone's
  `127.0.0.1:8765` with the series' sessions reachable, and neither the script nor the README says how. Likely, untested
  here (no phone): `DIAL=<the laptop's Wi-Fi address> scripts/demo-pair.sh demo-series dbts_b1-q8-g1`, then
  `adb reverse tcp:8765 tcp:8765` and the firewall line `tour.sh phone` prints for 4433 and 4434. One line in its README
  row would close it.
* N2. `film_sheets.sh` scales every frame to 270 x 584, the 1080 x 2340 phone's shape; another phone's film is stretched.
* N3. `narrow_mockup.sh` needs podman, not docker, and draws the page from `file://` with its scripts removed: a relative
  image, font or stylesheet does not load, and a page without an inline `<style>` gets no change, silently. The viewer's
  pages style inline, so it serves them.
* N4. `strip_cache_check.sh`'s swipes are in the pixels of a 1080 x 2340 screen (its comment says so); and the
  recorder `tour_film.sh` waits for is one maker's by default (`RECORDER=`, its README says so). Another phone needs both set.

**For the owner, in plain words.** The phone session of 12-04 left four small helper scripts and the numbers from its two
filmed walks; the coordinator saved them to `claude/phone-tour`. I checked them without a phone. The numbers written in
the notes are the ones the tools printed and saved, rounded correctly; the two walks were on the old screen, and the new
screen has only been walked in a headless browser on the laptop, which the notes say. The one odd-looking number (two
parts bringing exactly the same bytes) is right: the "preview first" part fetches the same slices in two pieces each.
Each script works as written when the phone is replaced by a stand-in, so what is left untested is the phone itself. The
only gap worth a line: the strip-and-cache check does not say how to serve the viewer to the phone before running it.
Nothing to merge; nothing for you to decide.

## Resume

Done. Nothing owed. N1's line can be added by whoever next touches `claude/phone-tour`.
