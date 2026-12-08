State: done
started: 2026-12-08T18:50Z
heartbeat: 2026-12-08T21:30Z
outputs: claude/work-ledger:docs/phone-rows/raw/2026-12-08/sitting-2/ (cell-5-copies-uscine_crc1, cell-P, cell-F, cell-M, cell-2-g8, cell-GPU; void-M-1955, void-M-2010, C3-not-run); tools in docs/phone-rows/raw/2026-12-08/tools/
## Resume
Sitting 2 of Amendment 27: `docs/phone-rows/run-card-2026-12.md` as PHONE-CARD-COMPLETE (`09bcc4cc5`) and its review (no blocker)
left it, §The sittings' sitting 2: **b** cell 5 on `uscine_crc1` with the software arm; **c** P, F, M; **d** 2 at G 8 on battery;
**e** GPU; **f** C3 only if 15 min are left. Data only: no decision, no row's state changed here. The kit's two defects
(PHONE-KIT-FIX) are worked around as in sitting 1 (`docs/phone-rows/raw/2026-12-08/tools/`), not fixed here.

**Where it stands**: **done**, 21:27. Steps b–e ran whole (5 on `uscine_crc1`, P, F, M, 2 at G 8, GPU), each planted fault caught. **f, C3, did not run** (below): left whole to the next sitting. The phone's settings are put back (as before the sitting) and adb is on USB only. Nothing decided here: the data only.

## Setup

* **Step a, the card's §Before sitting 2** (18:39–18:43 UTC, 210 s): `wt-us-element` at `fb73ee025`, `wt-hardware-table` at
  `bff4f67a0` (the DBT units remade: G 1 and G 8, full and crop), `wt-window-size-trade` at `72819d6cd`; C3's forms in `$R/range-forms`.
  `uscine_crc1` was already fetched by sitting 1 (the review's finding 1 does not stop this laptop).
* **Tools as sitting 1**: the `wt-demo-series` image through `tools/in.sh`, nice 19, ionice idle, 2 CPUs; the four builds `cargo -j2`
  under `taskset -c 2,3`. The image has no `openssl`: `gen_dev_cert.sh` runs on the host with `OPENSSL` = the local `rust`
  image's (its own `OPENSSL=` switch).
* **The scripts' prompts**: cells 5, P, F, M and GPU run as their scripts' own lines (`tools/sitting2.sh`), stdin `/dev/null`,
  each planted fault first and stopping where its script would.

* **The builds** (18:48–19:07): revisit-cost 67 s, held-writes 65 s, window-size-trade 66 s, preview-vs-preview (`--features
  telemetry`) 1202 s, each `cargo -j2` on `taskset -c 2,3`. **The dev certificates' hashes first came out as SHA-256 of nothing**
  (`e3b0c442…`): `gen_dev_cert.sh` pipes the certificate to `openssl`, and the container ran without `-i`. Redone with `-i`;
  each `client/dev-transport.json`'s `cert_sha256` checked against the certificate's own digest (three of three equal). The
  certificates expire in about 10 days (sitting 4 is not scheduled).
* **A device log compressed at `xz -9` tripped the term scanner** (`.local/hooks/scan.py`, P's `drop/logcat.txt.xz`): the token was
  not in the log's text (grep, case folded: none); recompressed at `xz -5`, which passes. Not bypassed.
* **The owner's Chrome tabs were closed by the harness** (correction, 20:20): `hwclip.py`'s `close()` closes every DevTools page
  target before each force-stop, by design ("so a restarted Chrome restores none"; also `phone_play.py` and `phone_step.py`,
  which use it). The owner's 26 tabs were loaded targets on 12-08 17:08 (sitting 1's count) and Chrome shows one tab at 20:20:
  they were closed during sitting 1's cells 4 and 6 or this sitting's 5, P, F. Sitting 1's status said they were left alone; that
  held only until cell 4. Recoverable from Chrome's Recent tabs / History; not restored here (it would load pages mid-sitting).
  The card's lesson "close every other tab before sitting 2" assumed it; the owner was not asked first.
* **The phone at the start** (19:09, the owner plugged it in and unlocked it): Chrome 158.0.8127.107, 100 %, 30.6 °C; before:
  brightness auto 154, `stay_on` 0, timeout 30000, `low_power` 1, zen 0, mobile data 1; set for the sitting as sitting 1 (timeout
  maximum, `stay_on` 7, `low_power` 0, DND on, brightness 1 manual, mobile data off, background processes ended). Chrome's
  HTTP cache cleared once over DevTools (`Network.clearBrowserCache`, and cache storage for the round's localhost origins;
  `tools/cdp-clear-cache.mjs`), the card's "cached site data cleared" after the worktrees moved.

## Cells

| cell | start UTC | end UTC | commit | rows | battery °C start/end | machine before | repeat? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| a, before sitting 2 | 18:39 | 18:43 | (each cell's) | `~/phone-round-2026-12/` | — | — | no |
| b, 5: cell C on `uscine_crc1` with the software arm | 19:09:54 | 19:39:53 | `fb73ee025` | `docs/phone-rows/raw/2026-12-08/sitting-2/cell-5-copies-uscine_crc1/` (`copies-mutate/`, `copies/` with rows, `copies.json`, device log; `run.log`, session) | 31.7 / 34.5 | load 1.14 (the builds just ended); charger (laptop USB), DND | no: `?mutate=draw` PASS (every L frame of every arm not exact, no page error); then 3 rounds, 21 runs begun and ended, PASS every draw ran, PASS every arm recorded. The summary's `codec` lines are arm differences (the codec service measured, ~23 MB PSS a mark), read as ties |
| rest | 19:39:53 | 19:50:00 | | | 34.5 / 33.0 | | |
| c, P: the element's frames over three loops | 19:50:10 | 19:53:13 | `fb73ee025` | `sitting-2/cell-P/` (`drop/`, `run/`; `run.log`, session) | 33.0 / 34.9 | load 0.86; charger, DND | no: the planted drop **showed on the phone** (no open of E420-drop reads without dropped frames: P counts, the card's "P refuses" case did not arise); then 10 opens a form, every open ran with no page error and reported; opens at 33.0–34.9 °C |
| c, F: the first picture, element against W | 19:53:13 | 19:54:53 | `fb73ee025` | `sitting-2/cell-F/` (`run/`, `delay/`; `run.log`, session) | 34.9 / 38.6 | load 0.85; charger, DND | no: 10 rounds, every open ran and reported; the planted 100 ms delay on E moved E − W by 123.5 ms (at least 100 less both A/A spreads: PASS). The counted opens ran at 34.9–37.9 °C (none ≥ 38); 2 of the delay check's 8 opens at 38.1–38.6 °C. **The phone rose 33 → 38.6 °C in 5 min** (a fresh Chrome an open, on the charger) |
| c, M (first start) | 19:54:53 | 19:55:12 | `fb73ee025` | `sitting-2/void-M-1955/` | 38.6 / — | | **yes**: stopped during its idle check, before any counted round: the phone at 38.6 °C, the card's heat rule (≥ 38 °C decodes slower) against 30 min of CPU readings; restarted whole once ≤ 33 °C. The card has no rest between F and M; this one is added for the heat |
| c, M (second start) | 20:10:06 | 20:20:00 | `fb73ee025` | `sitting-2/void-M-2010/` (idle rows, the device log, a screenshot) | 33.0 / 32.1 | load 0.52 | **yes**: the idle check's page opened behind a tab restored from the void start at 19:55 (Chrome brings back the last active tab after a force-stop, and an unloaded restored tab is no DevTools target, so the harness could not close it); the hidden page never posted its end; the stall watcher stopped at 20:17:28 (no growth for 420 s). Fixed: both round tabs closed while loaded, Chrome restarted on `about:blank` with one tab (screenshot), then M again |
| c, M: 90 s of looping, E, W and S | 20:20:47 | 20:50:23 | `fb73ee025` | `sitting-2/cell-M/` (`idle/`, `run/`; `run.log`, session) | 32.1 / 33.3 | load 0.67; charger, DND; Chrome one tab | no: the idle check PASS (the renderer's CPU of an attached, never-played clip below a playing run's, every round; no page error); then 3 rounds, 72 rows at 32.5–33.4 °C, PASS every run ran, PASS the page reported every open |
| d, the switch | 20:50:23 | 20:56:58 | | | 33.3 / 31.5 | | adb to Wi-Fi (`adb tcpip 5555`, `adb connect 192.168.1.2:5555`, a 1 s link loss while adbd restarted); the owner unplugged at 20:51:48 (notified 20:51); 5 min idle on battery |
| d, 2 at G 8 (`hwdbt.html?rounds=8&g=8`) | 20:57:06 | 21:07:15 | `bff4f67a0` | `sitting-2/cell-2-g8/` (rows, session, the device log streamed, `hwdbt_log.py`'s output) | 31.5 / 34.8 | load 0.66; on battery, adb over Wi-Fi, 5 min idle | no: 8 of 8 rounds, summary, no error row; 416 runs a round, every one on the G 8 units (`full G 8`, `crop G 8`), hardware `RGBA`; units 153 MB (G 1 and G 8) served 200. The device log: hardware `c2.qti.av1.decoder` in 96 of 96 runs; software none in 44 and the hardware name in 52, read by hand: every line is the previous hardware run's teardown (`Releasing`, `state->set(RELEASING/RELEASED)`, `Deleting component`, `Deallocated component`, `destructing`, buffers discarded, `setting surface generation`), 0.000–0.172 s after the run's start, as at G 1. The card's G 8 over G 1 reading is by hand against sitting 1's cell 2 rows, not done here |
| charger on, rest | 21:07:15 | 21:18:41 | | | 34.8 / 32.2 | | the owner plugged the phone in at 21:08:41; the Wi-Fi adb link dropped (`adb disconnect`), USB only |
| e, GPU: WebGPU's external texture on a 10-bit frame | 21:18:54 | 21:19:17 | `fb73ee025` | `sitting-2/cell-GPU/` (`plant/`, `run/`; `run.log`, session) | 32.5 / 33.3 | load 0.75; charger, DND | no: the planted run (512 read as 511) failed the planes control, as it must (PASS); then 2 rounds, planes control held; no "no WebGPU adapter" line (every clip has WebGPU frames). As the rows read: `r10_400` on `prefer-hardware` refused every time (`EncodingError: Decoding error.` in the plant, `Error during flush.` in both rounds); `r10_420` on the hardware decoder `copyTo` gives RGBA, its load and sample read levels 256 of 1024, 0/8 frames exact, not grey 8; software planes 1024 of 1024, 8/8 exact; `r8_420` 8/8 exact on every path. 23 s against the card's ~10 min (*theory*) |
| f, C3: the 10-bit limited form's cost | 21:20:57 | 21:24:35 | `fb73ee025` | `sitting-2/C3-not-run/` (the device log, a screenshot) | 33.0 / 32.1 | load 0.69; charger, DND; Chrome closed first | **not run; for the next sitting**: Playwright's `_android` started Chrome (`about:blank`, the screenshot) and never took it: it writes its switches, its DevTools socket name among them, to `/data/local/tmp/chrome-command-line`, which Chrome on an unrooted phone reads only with `chrome://flags` "Enable command line on non-rooted devices" on; that flag is off on this phone, so the socket Playwright waits on never opens and no row landed (the stall watcher at 180 s). Needs the owner's word to turn the flag on (C1–C3 all use `_android`); the file was removed after. The card's "Playwright's `_android` on this phone" was listed as only checkable on the phone: this is that check |

## For the next sitting (what this one learned; the data's reading is not here)

* **Counted phone time**: 5 30 min; P 3 min; F 2 min; M 30 min; 2 at G 8 10 min; GPU 23 s (the card: 30 + 40 + 15–30 + 10). The wall time,
  19:09–21:27, went to the rests' cooling and two void M starts.
* **Heat on the charger**: F (a fresh Chrome an open) took the phone 33 → 38.6 °C in 5 min; give F its own rest before M.
* **The harness closes every Chrome tab** (`hwclip.py` `close()`): the owner's tabs went; ask before a personal Chrome.
* **A run stopped mid-way leaves its page restored** after a force-stop, not a DevTools target until loaded; it can take the
  front and hide the next page (M's second start). Close the round's tabs while loaded before any force-stop.
* **C1–C3 need the Chrome flag above**; the rest of the card's cells do not.
* **Fixtures and limits**: one phone (S23, Android 16, Chrome 158.0.8127.107), this laptop, the home Wi-Fi (adb only in 2 at G 8;
  no cell here timed the network); `uscine_crc1` alone for 5, P, F, M (552 × 421, 25 frames; the card's sitting 3 has the other
  two); `dbts_b1` at G 8 (one DBT volume, 50 slices) for 2·G8; GPU's synthetic clips (`r8_420`, `r10_420`, `r10_400`, 128 px).
  Brightness at 1 throughout; 2·G8 on battery, the rest on the laptop's USB charge.
