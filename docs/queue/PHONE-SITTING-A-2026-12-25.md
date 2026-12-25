state: running
started: 2026-12-25 16:37 UTC
heartbeat: 2026-12-25 17:31 UTC
by: a local run session (the owner's phone)
outputs: this file; docs/phone-rows/raw/2026-12-25/phone-sitting-a/

Sitting A of `docs/queue/PHONE-PLAN-NATIVE/page.md`, in the order A1, A2 (without W3), A3, A4; A5 waits for SHELL-SERVER-AT-LAUNCH's
kit. Data only: nothing decided here, no other row's state changed. No host name, address or serial.

## Resume

2026-12-25 17:31 UTC: A3 stopped with no result (§A3): it waits for a rebuilt kit and then starts again from round 1. A4's Chrome and web view
loads next, once the phone is at 35.0 °C or below. The adb wrapper (§A3) stays on for every load.
2026-12-25 17:06 UTC: A1 and A2 done, both probe apps uninstalled. A3's two UDP ports reach the laptop from the phone over Wi-Fi (3 of 3
datagrams each). Next: A3, which waits for a Chrome channel of its own on the phone.
2026-12-25 16:45 UTC: A1 done; A2's four loads done, its timed links running since 16:43 (about 25 min). Next: A3, which waits for a
Chrome channel of its own on the phone. The end must restore the phone's settings (`tools/end.sh`: stay-on, screen timeout, mobile
data back on) and uninstall the lab apps.

## The phone and the kit

Galaxy S23 (SM-S911B), Android 16, WebView 159.0.8154.107, on the laptop's USB and charging, home Wi-Fi, mobile data off. Set for the
sitting and read back: stay-on 7, the screen's timeout at its maximum.
Kit: run 51681425642's `phone-kit` (`50d3fc189`), every SHA-256 equal to the committed `SHA256SUMS`. Lab scripts and servers:
`claude/app-shell-phone-cell` `1a046b39a`, clean checkout. The laptop has no `openssl` or `node`: both run from the `node:22` image.

## A1. The viewer in the app shell

Protocol pushed before the run (`viewer-in-app-shell.md` §On a phone, last changed 2026-12-25 05:54 UTC). 16:38 to 16:40 UTC, 3 rounds,
9 visits, none missed, none void (each *first* and *return* visit has a relay session that carried frames: `sessions.txt`).
*Measured*, `verdict.py`, one phone, one web view, one series (`dbts_a1`, 56 frames, HTJ2K):

| pass | phone |
| --- | --- |
| first frame | 3 of 3 |
| fill, painted = decoded | 3 of 3: 56 of 56 exact; read-backs worst difference 0 |
| jump | 3 of 3 |
| scroll | 3 of 3 |
| second visit from the cache | 3 of 3: 56 read from the cache, none off the wire; read-backs worst difference 0 |
| back from the background, a frame asked | 3 of 3 |

Read-backs: 24 of 24 (6 check visits, 4 each) at worst difference 0, canvas 1080 × 1929, renderer Adreno 740. The page is cross-origin
isolated in this web view. *Limits:* this phone's density is 480 (3 device pixels a CSS pixel, a whole number), so a fractional ratio,
where the emulator gave 1, is still not tried on a phone's GPU; the frames crossed USB through the relay, so no time here is a network's.
One start before it stopped ahead of any visit (no `openssl` on the laptop); it recorded nothing.

## A2. The probe, repaired

APKs of run 51259735160, both SHA-256 as the run sheet gives them. **W3 not run:** it needs a page under a trusted name on the lab host,
which sitting A does not hold; it moves to B1's visit. So the rule "W1 and W3 failing makes the scheme or a message channel the
carrier" cannot be read whole here, and the carrier stays open.

*Measured*, one load each (`a2-app-shell-probe/`), all four ended `done`:

| check | load | outcome |
| --- | --- | --- |
| W1 | the three loads of the build that allows cleartext | opens; echo exact at 64 KiB, 256 KiB, 1 MiB and 4 MiB |
| W2 | the build with no cleartext config | opens; echo exact at the same sizes. Predicted refused below Android 17 (*theory*); on this Android 16 the platform reports cleartext to `127.0.0.1` permitted |
| I4 | the client's headers | not isolated |
| I1 | with `Document-Isolation-Policy` | isolated |
| I3 | the same, empty allowlist | not isolated |

The first try of W2's load tapped nothing (the other app was still in front) and wrote no row; run once more with both apps stopped.

**The timed links** (W1t, S1t, M1t), 16:43 to 17:02 UTC, one run as written: 5 rounds, 200 paced frames of 262 144 B and 5 fills of 34 078 720 B a
link, the page isolated, no red line. *Measured*, this phone on the charger; bands and rule of `LOCAL-LINK-PROBE.md` §Protocol restated,
applied by `tools/links_read.py` (`links-read.txt`):

| link | frame, median (p90) ms | band | fill, median (p90) ms | band |
| --- | --- | --- | --- | --- |
| WebSocket | 9.56 (11.11) | refuted: over 6.54 | 95.5 (102.7) | inside 27.3–224.1 |
| scheme | 10.98 (11.93) | refuted: over 2.78 | 299.5 (334.2) | inside 38.5–360.8 |
| reply proxy, idle | 3.29 (3.59) | refuted: over 0.87 | 62.0 (69.0) | inside 10.3–113.7 |
| reply proxy, busy | 13.83 (14.45) | refuted: over 10.87 | 1337.9 (1340.6) | none |
| message port | 3.49 (3.89) | none | 57.5 (66.8) | none |
| shared buffer | 1.29 (1.41) | none | 30.5 (34.0) | none |

"Refuted" is the study's predicted time for one paced frame, not the link. The five links also timed on 2026-12-22 give the same
medians within 6 % but the shared buffer's fill (27.8 ms then); the WebSocket's are the first on a phone.

## A3. The page's memory and processor inside an app: stopped, no result

Started 17:27 UTC on `dbts_a1`, stopped in round 2. **No ratio, nothing counted; no kill was seen.** The kit's two page-kept APKs dial
`ws://10.0.2.2:47100/` (`lab/viewer-shell/android` `Carrier.kt` l. 131, compiled in), the emulator's alias for its host, so on a phone
the app never reaches the relay: "failed to connect to /10.0.2.2 (port 47100)", no session at the relay. Round 1's page-kept visit is
void (no frame); its Chrome Beta and Compose visits were exact, 56 of 56, and are not counted. `client-cost-emulated.md` §On a phone
item 3 says these frames cross `adb reverse` "as on the emulator"; the emulator used the alias, so its dry run could not show this. The
rebuild is another row's; A3 then starts from round 1 with its three arms.

**The browser arm runs in Chrome Beta** (`CHROME=com.chrome.beta`), the owner's own Chrome left alone. Both run at once: the first started
holds the DevTools socket `chrome_devtools_remote`, the other's name ends in its pid, and `run.sh` and `bench.sh` forward the plain name,
which was the owner's. This sitting puts a wrapper in front of `adb` (`tools/adb-guard.sh`): it refuses every command that names
`com.android.chrome` and takes a DevTools socket only when it answers as `com.chrome.beta`. PHONE-CHROME-BY-PACKAGE is the lab's own fix.

## A4. The decoders' bench in Chrome and in the web view

*Written before its first load.* Protocol: `docs/native/evidence/decoders-in-app-shell.md` at `1a046b39a`, as written, order Chrome, web
view, Chrome, `REPS=3`, the bench tree made at `c73669770` from the kit's `dbts_b1` and `dbts_b1-q8-g8`. **The Chrome loads are Chrome
Beta 161.0.8219.7; the web view is 159.0.8154.107.** So a tie answers the cell; a gap is "Chrome Beta 161 against this web view 159", not
"Chrome against the web view", and is not attributed to the shell. Chrome Beta is not cleared; it opened once before with no tab of the owner's.
