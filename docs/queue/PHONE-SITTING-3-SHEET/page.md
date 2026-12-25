# The phone from here: one sheet, short sittings in order of importance

Written 2026-12-23 by PHONE-SITTING-3-SHEET (`docs/queue-measure-2026-12-22.md`). **Nothing here was run, on a phone or
anywhere.** It orders what is owed and points at the pages that already hold each protocol; it rewrites none of them.
Read at ledger `docs/queue/PHONE-SHORT-SITTING/page.md` (*the short-sitting page*, its §Every sitting: start and end
and its placeholders `$LAB`, `$SECOND`, `$LAB_SSH`, `$ADB`, `$OUT`, set only in the local shell), `PHONE-SITTING-PLAN/page.md`
(*the run sheet*), `PHONE-OWED-CELLS/page.md` and its review, `PHONE-SITTING-1-2026-12-22.md` and its read;
`claude/switch-best-designs` `5b6df4623` (`docs/transport/evidence/switch-designs.md`, *SD*); `claude/fetch-fill-phone-tools`
`6572aa4cc` (`docs/transport/evidence/frames-over-http3.md` §The phone cell, *FH*); `claude/release-v0` `d38be878b`;
`claude/release-gather-2` `9b067f95b` (in flight). Labels: *stated* (the cited page's words), *measured* (a row),
*derived* (arithmetic here), *theory*, *not checked*.

*Corrected in place 2026-12-23* by PHONE-SITTING-3-SHEET-FIX from `PHONE-SITTING-3-SHEET-REVIEW/findings.md`: B1, the
lab page's 1.6–2.7 s was given as a reader's wait; now what the product's viewer showed on 12-22, and D placed before H
(§Why this order). B2, D's step 3 on battery (the cable out, adb over Wi-Fi). M1, N's reader of `phone.py`'s rows is
missing, not *not checked*: row PHONE-ROWS-READER and its review appended. m1, R's GB 0.4 → 0.5 and the sums with it;
m2, H's minutes 75–90 → 75–100; m3, R's presets by `&preset=`; m4, the owed cells' waits under §Still owed.

## The sittings

| order | sitting | what it decides | minutes (*derived*) | mobile GB (*derived*, upper) | lab host |
| --- | --- | --- | --- | --- | --- |
| 1 | **R. The release over mobile data** | whether the gathered release has a fault a reader meets on a phone over mobile data | about 40 | 0.5 | no hold; the deploy up |
| 2 | **C. The server's congestion controller** (the short-sitting page §Sitting C) | which controller the server ships by default: `bbr`, `cubic-restart` or `bbr-bound` | about 90 | 3.5 | held |
| 3 | **D. Decode on Wi-Fi** (PHONE-OWED-CELLS §3) | whether `min(3, cores)` stays the phone's decoder count; whether the hardware view is built as the DBT view's path | 60–100 | 0 | none |
| 4 | **H. The fill by HTTP/3 `GET` against WebTransport's best re-dial** (*FH* §The phone cell) | whether a `GET` path is worth a second wire for the handover | 75–100 | 0.09 | held |
| 5 | **P. The probe, repaired** (the run sheet's steps 6 and 7) | which local link carries frames in an app shell: the WebSocket, or the scheme or a message channel | about 55 | 0.05 | none |
| 6 | **N. Native reconnect against migration** (the short-sitting page §Sitting 3, *SD* §7) | whether migration is worth building into a native client | about 95 | 2.4 | held |
| | **these six** | | **about 7–8 h** | **6.5** | |

Each sitting's minutes include its start and end (15–25 min) and, where it holds the host, the hold's setup.

**Why this order.** R first, as the brief says: it checks what readers will get. C next: the controller sits under every
reader's every fill on every link (the short-sitting page placed it second for that reason). D then: the decoder count
is a default every phone reader runs on every open, and Q14 a build the owner asked to try; Wi-Fi only, no hold.
H after D (*moved 2026-12-23*, B1). Its case was a wait of 1.6–2.7 s, but that is the lab page's against the server of
2026-12-10 (`network-change.md` at `6572aa4cc`, l. 144), not a reader's. The product's viewer across Wi-Fi lost on
2026-12-22 (*measured*, `PHONE-SITTING-1-READ/read.md` §1): *nearby*, the default, "10 of 10: longest wait 16–21 ms, none
unpainted"; *on demand* "frame 16 unpainted in every open; no painted wait reached 1 000 ms", and a second wait of
514–920 ms after Wi-Fi's return. Scope: one phone, reading pace, the release of 12-22, and in nine of ten *nearby* opens
the whole series most likely held before the loss (the read's §2 a), so a default reader whose series does not fit is
*unproven*, not shown to wait. H's gain is for a fill in flight at the loss (*on demand*, or a series past what is held):
0.1–0.5 s (*theory*, *FH*), which 8 rounds likely do not decide. So H still can change the browser product, for fewer
readers than the sheet said; it keeps its place ahead of P and N, which decide for an app that does not exist yet:
N last, since *SD* predicts a tie within about 0.1 s (*theory*) and its own changes (below) come first.

**Pairs that fit one evening** (*derived* from the minutes): R then P (about 1.5 h, no hold); D then P (2–2.5 h,
no hold). C, H and N each hold the host alone.

**Still owed after these, from the short-sitting page, unchanged:** sitting 2 (the browser's switch, measurements 1–3, 105 min,
0.3 GB), sitting 4 (the fill, decode E and memory M, W3, 100 min, 1.8 GB), sitting 5 (the viewer cells T, D, J on both
hosts, 105 min typical, 5.0 GB). Beyond them, waiting (PHONE-OWED-CELLS-REVIEW M2): Q31 on the owner (cells built,
shelved); N45 on an app's shape; C12 and C49 on a protocol, none written; R1, R2 and R13 on a row (netem, not a phone). Sitting 6 (HTTP/3 `fetch` across a switch): *proposed here, not checked against its
page*, H answers its question ("whether HTTP/3's `fetch` survives a switch on a phone", the short-sitting page) on the
product's own server, so sitting 6 is not run apart; the owner's to accept.

## Mobile data: the 25 GB

*Derived.* Sitting 1 used "at most 0.46 GB (20 opens of 23.2 MB, as if all crossed mobile); not metered"
(`PHONE-SITTING-1-2026-12-22.md`), and its probe and links under 0.05 GB: **at most 0.5 GB used, 24.5 GB left**. The
2026-12-21 arm A predates the owner's 25 GB (2026-12-22) and is not counted. These six sittings: 6.5 GB (6.54); the three still
owed: 7.1 GB; **13.6 GB in all**. One rerun of each but C and sitting 5 (their drivers rerun only what has no passing
row, inside their own `--most-mb`) adds 5.1 GB: **18.8 GB, 5.7 GB under what is left.** H at 23 rounds instead of 8 adds
about 0.16 GB (87 MB × 23 ⁄ 8 − 87 MB).

## Every sitting

Start and end exactly as the short-sitting page §Every sitting: start and end (the settings saved and read back,
`getprop persist.netmon.linger`, `phone_net.py` beside the sitting unless its driver starts its own, the battery's rule,
the hold taken and freed with `host.py hold|free PHONE-SITTING`). Rows are committed by a session with no host name,
address or serial in them. A sitting cut short keeps its rows and is run again whole, unless its driver reruns only what
has no passing row.

## R. The release over mobile data (about 40 min, at most 0.5 GB)

*Decides:* whether the gathered release has a fault on a phone over mobile data that the emulator check did not show. A
fault gets its fix row the same day (this file's rule); none, and the release's phone check passes for one phone and
one carrier.
*Ready when:* GATHER-READY-2-REVIEW passes `claude/release-gather-2` (in flight at `9b067f95b`); RELEASE-EMULATOR-CHECK
and its review done with no fault open; that commit deployed on `$LAB` by the release's deploy (not this sheet's to do).
*Tools:* `lab/phone/viewer_cells.py` from the same commit, a clean checkout.

1. The start; Wi-Fi off by hand; mobile data on.
2. **By hand, the product's viewer** (about 10 min): Chrome, `https://$LAB/?series=dbts_b1-q8-g8`, a cold open. In each
   of the four presets (`client/view/presets.js`: *on demand*, *nearby*, *wider*, *whole series*), each a fresh open
   with `&preset=on-demand`, `nearby`, `wider` or `whole-series` added to the address: read ten slices at
   about one a second, then jump to the last slice and back to the first. *Pass:* every picture appears and no error
   line shows. Anything else is written to `$OUT/release-notes.txt` with the clock time and the preset.
3. **The driver** (about 10 min): one pair of cell D (*view*, *exact*, *level*), the reports kept:
   ```bash
   python3 lab/phone/viewer_cells.py --origin lab=https://$LAB --out $OUT/release.jsonl --cells D --pairs 1 \
     --series dbts_b1-q8-g8 --most-mb 300 --adb "$ADB"
   python3 lab/phone/viewer_cells.py --read $OUT/release.jsonl
   ```
   *Pass:* the warm-ups and the three opens pass. A failed open is rerun once by the same command.
4. The end.

*Mobile data, derived:* the hand visit at most four fills of the 23.2 MB view and the jumps' exact frames, under 0.15
GB; the driver's opens stop past `--most-mb 300` (0.45 GB with the hand visit), and its counter misses page loads (the
driver's README): 0.5 GB upper.
*Limits:* one phone, one carrier, one place, one series; behaviour, no time quoted.

## C. The server's congestion controller (about 90 min, at most 3.5 GB)

Exactly the short-sitting page §Sitting C: its decision, predictions and rule (re-fixed 2026-12-22, δ = 0.05) as
pre-registered there; Wi-Fi first (0 GB), then mobile (`--most-mb 3500`).
*Ready when:* the tools at `claude/phone-controller-cell` `cd5b6c9e8` (PR 653, ready to merge by
PHONE-CONTROLLER-CELL-FIX-REVIEW; also in `claude/release-gather-2`); the server image B13 (run 51819942493 on `claude/release-v0` `9c7399ff8`,
with PR 803; the short-sitting page §Builds; *was* B5 to 2026-12-25); **the lab host's TCP and UDP 4435 and 4436 reachable from the phone's networks** (B12, not known; the
owner's to open; the cell's checks read it and stop without it).
*Steps:* §Sitting C's *On the host*, *Checks* and *Then*, in that order, then its read, one half at a time.

## H. The fill by HTTP/3 `GET` against WebTransport's best re-dial (75–100 min, at most 0.09 GB)

*Decides* (*FH*, stated): `holds` → (b) may be built behind a flag, Chromium on Android only, a second wire, the owner's
call; `refuted` (the fill died or fell back, or was not shorter than the best re-dial arm) → no build for the handover;
`not decided at this n` → no build on this evidence. Arms `built`, `built&change=redial`, `built&change=recycle`,
`fetch-fill`, 8 rounds in a Williams square, Wi-Fi off at 8 s and on at 20 s. The question is the transport's, so the
product's client and server run it on a synthetic 60 × 100 KiB series; no number from it is quoted as a reader's wait.
*Predicted* (*FH*, theory): the gain at the drop 0.1–0.5 s; 8 rounds resolve about 0.5 s, so "not decided" is likely.
*Ready when:* `claude/fetch-fill-phone-tools` `6572aa4cc` (PR 730, ready to merge by FETCH-FILL-PHONE-TOOLS-FIX-REVIEW; not
in the gathered release); a Rust toolchain on the host (`fetch_fill_server.sh` builds `series-server --features
telemetry,lab-get` itself); WebTransport on UDP 4434 (the deploy down) and the `GET` path on a second UDP port reachable
from the phone. *Proposed* (*derived*): `GET_PORT=4435`, so C's opening serves H too. **Before it, the owner's:** the one
Chrome flag for the `GET` path's origin (`--origin-to-force-quic-on`, set and removed by the script), or no run, since
"without flags" needs a TCP door with `Alt-Svc` that is not built; and 8 rounds (resolves about 0.5 s) or about 23
(about 0.3 s, roughly three times the minutes).
*Steps* (*FH* §The phone cell's commands): hold the host, the deploy down; on the host
`CERT=<pem> KEY=<pem> BIND=<address> GET_PORT=4435 lab/session-survival/fetch_fill_server.sh <out> <name>`; on the laptop, its
`transport.json` and `get-origin.txt` copied, `CLOCK_CMD=<the host's clock in ms> lab/session-survival/fetch_fill_phone.sh
$OUT/h transport.json "$(cat get-origin.txt)"`. The script stops before any round unless `mobile_data_always_on` reads
back 0, both wires deliver over mobile, and cellular goes within 90 s; a try that starts with cellular up names the app
holding it, to be force-stopped; three in a row end the rounds. Then `handover.py trial handover.jsonl path.jsonl
lab-get.jsonl --drops drops.jsonl`; the server stopped, the deploy back, the host freed, the end.
*Limits:* one phone, one carrier, home Wi-Fi; a synthetic series, no decode; the `GET` paced at 500 ms a 64 KiB part.

## D. Decode on Wi-Fi (60–100 min; with the screen lock, 105–150 min; 0 GB)

*Decides:* R135, whether `min(3, cores)` stays the phone's decoder count for HTJ2K (above 3: it rises; at 3: holds; below:
falls); Q14, whether the hardware view is fast and deep enough to build as the DBT view's path on phones that take it,
software kept as every phone's fallback (`decode/hardware.md` §23.2, stated). Both are benches beside the viewer, not
the viewer: their times are decode times, not a reader's wait.
*Ready when:* `claude/middle-phone-bench` `c73669770` (cell 1's static form, reviewed); `claude/hardware-table` `bc30ac817`
(§23.2 with §23.4's G 8 sets, its units built on the laptop by `make_dbt_units.py`).

1. The start, Wi-Fi on, mobile data off (0 GB by construction).
2. **Cell 1, static form** (about 15 min), on a cool phone, the battery's temperature before and after:
   `phone-rows/next-round.md` §4 as built (`lab/devices/README.md` §Cell 1 from static HTTPS). Its origin must send COOP
   and COEP. *Proposed, theory, not tried:* the laptop serves the static tree with both headers on `localhost` through
   `$ADB reverse`, a secure context, so no host is needed; `crossOriginIsolated` is read true on the page before the first
   arm, else the cell stops and is moved to the lab host's page origin.
3. **§23.2 with §23.4** (30–60 min, stated as theory), "on battery, after five minutes idle" (§23.2): the cable out
   and adb over Wi-Fi as §24.4's commands do it (paired once; `adb connect`, `ANDROID_SERIAL` set, then the cable out),
   `adb shell dumpsys battery` reading `status: 3` (discharging) before and after; then §23.2's commands as written,
   `collector.py` on the laptop through `adb reverse`. If the runner page does not open, `adb reverse` is not served
   over Wi-Fi (§24.4's stop): step 3 is not run, and not run on the charger.
4. **The screen lock** (R122), only once its driver is built and reviewed (a lock step in `viewer_cells.py`; no row holds
   it yet) and its page pushed with PHONE-OWED-CELLS-REVIEW's M1 in it: a hold clearly past the server's 60 s idle timeout
   (120–180 s) beside the 5 s one, re-dials read per try, the rule's "one re-dial" given in seconds; about 46–52 min with
   M1's +6 to +12 (*derived*). Without it, D is steps 1–3.
5. The end.

*Later and apart:* §24.4's energy cell D (about 60 min, cable out) only if step 3's speed holds. *Not on this sheet:* D14,
the WebGPU HTJ2K block decoder: its phone rule is stated (`decode/levers-protocol.md` L3: "a warm ask on a breast frame
from 931×2124 up, transfer included, is ≤ ×0.70 of the reference in ≥ 8 of 10 rounds, and a fill is no slower than
×1.01"), but no phone page names its commands (*not checked* further); it joins D when one does.

## P. The probe, repaired (about 55 min, at most 0.05 GB)

*Decides* (`native/evidence/app-shell-options.md` §9.4, stated): "W1 and W3 failing makes the scheme (S1) or a message
channel (M1) the carrier, a new file in the client." Sitting 1 could not apply W1, W2 or the WebSocket's bands: the
probe listened on `::1` (the read's table). The rest of step 6 and 7's checks ran then; they are rerun here beside it.
*Ready when:* the APKs of `claude/probe-loopback-fix` (PR 717, ready to merge by PROBE-LOOPBACK-FIX-REVIEW), CI run
51259735160, both SHA-256 as the run sheet's step 6 note gives them.
*Steps:* the start; the run sheet's step 6 (its 2026-12-23 note: uninstall, install both, the four loads, buttons by
touch), then its step 7 (the timed links, about 25 min; a red line at the top within 20 s means the WebSocket did not
open: stop and record it), the rows pulled; both apps uninstalled; the end. Verdict rule: `docs/queue/LOCAL-LINK-PROBE.md`
(2026-12-21 22:40 UTC). W3 stays in sitting 4.
*Limits:* one phone, its WebView; the links' times are this phone's, on the charger, frames paced at 940 ms.

## N. Native reconnect against migration (about 95 min, 1.6–2.4 GB)

The short-sitting page §Sitting 3 as written: arms D1 and E-os, conditions `pace-1`, `fill-1`, `pace-0`, 12 rounds,
`native-migration.md` §5.3's rule, provisional until I5–I8. *Predicted* (*SD* §7, theory): on `fill-1` a native reconnect
suffices at `dbts_a1`'s frame size; `pace-1` against `pace-0`, binding early does not pay; at Wi-Fi's return, a tie.
*Ready when:* the switch client B6 (`claude/native-switch-harness` `8cf66ed85`, run 51086969229, its SHA-256 on the
short-sitting page); `phone.py` with `--conditions` and `--arms` (in `claude/release-v0` since `524e57ed0`); the server
image B5 with `--raw-quic`.
*Owed before it is read, not before it runs:* row PHONE-ROWS-READER and its review (*corrected 2026-12-23*, M1). *SD*
§7's change 1, every wait timed from the frame's first ask, is the rule (`migration-arms-emulated.md` on
`claude/switch-wait-first-ask`, PR 714, reviewed with no blocker), but it is coded in `emulated_rows.py`, which reads run
directories holding `rows.tsv` and `switch.tsv`; `phone.py` writes `rounds.jsonl` and `rows/<cycle>-<ask>-<setting>-<arm>.tsv`
(*read*, code at the branch's tip of 12-23), so nothing reads N's rows by change 1. Change 3 (the part `f/F` of the frame
in flight at the loss, per `fill-1` round): the client's rows carry a frame's part only in a `broken` row, which a
reconnect arm writes and a moved session does not (*read*); the row gives it where they can. Change 2 (the linger read)
is in every start already.
*The owner's, before it:* whether a standby arm on cellular (*SD* §7 change 4, the one design predicted to win, not built)
is built and reviewed first; and whether *SD*'s smallest emulator run (one runner cell at `dbts_a1`'s full frame sizes,
no row holds it) goes first.
*Steps:* §Sitting 3's commands as written (hold, `up dbts_a1 --raw-quic`, push the client, `phone.py`, remove it, `down 3`,
the deploy back, the host freed, the end).

## For the owner, in plain words

Six short evenings are left on this sheet, about seven to eight hours and 6.5 GB of mobile data, and three more from the
earlier plan, for about 14 GB in all and about 19 GB with one rerun each: inside the 24.5 GB left after the first
sitting. First, forty minutes on mobile data with the new release, to check it works on your phone before anyone else's.
Then whether the server's sending pace should change, which touches every download; then the decode evening, Wi-Fi
only, which sets how every phone decodes. Then whether a plain HTTP/3 download keeps going when Wi-Fi drops. An earlier
version said readers wait 1.6–2.7 s at a drop; that came from a lab page, not the viewer. On your phone on 12-22 the
viewer's default showed no wait at the drop (under 0.03 s), likely because the whole series was already on the phone,
while *on demand* left one picture blank at the drop in every open and waited up to about a second after Wi-Fi came
back; so the HTTP/3 evening helps fewer readers than it said, and moved behind decode.
The probe and the native-app evenings matter only for an app we have not built, so they come last; the native one also
needs a small tool to read its results, now its own row.

Decisions for you, each before its sitting: open the lab host's ports 4435 and 4436 to the phone (C, and H if it shares
4435); for D, whether the screen-lock driver is built (with a lock longer than one minute); for H, one Chrome flag on the phone
or no run, and 8 rounds or about 23; for N, whether a standby connection is built first; and whether H stands in for
the separate HTTP/3 sitting. For D's decode test the phone is off the cable, adb over Wi-Fi, so it runs on battery.
