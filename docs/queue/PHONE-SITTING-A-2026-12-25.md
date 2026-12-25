state: running
started: 2026-12-25 16:37 UTC
heartbeat: 2026-12-25 16:45 UTC
by: a local run session (the owner's phone)
outputs: this file; docs/phone-rows/raw/2026-12-25/phone-sitting-a/

Sitting A of `docs/queue/PHONE-PLAN-NATIVE/page.md`, in the order A1, A2 (without W3), A3, A4; A5 waits for SHELL-SERVER-AT-LAUNCH's
kit. Data only: nothing decided here, no other row's state changed. No host name, address or serial.

## Resume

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
The timed links: running.
