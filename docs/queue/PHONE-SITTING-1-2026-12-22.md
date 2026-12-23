state: running
started: 2026-12-22 22:07 UTC
heartbeat: 2026-12-23 01:05 UTC
by: a local run session (the owner's phone)
outputs: this file; docs/phone-rows/raw/2026-12-22/phone-sitting-1/

Sitting 1 of `docs/queue/PHONE-SHORT-SITTING/page.md`, read at ledger `d63efa482e864506317abe1c9f24eeb523405e74`, with steps 6
and 7 of `docs/queue/PHONE-SITTING-PLAN/page.md` at the same commit. Tools: `claude/release-v0` `524e57ed05534d57c1c5f82d4d1b84da93056928`,
a clean checkout. Data only: nothing decided here, no other row's state changed. No host name, address or serial.

## Resume

2026-12-23 01:05 UTC: step 4 done; step 5 (the timed links) running since 01:01 UTC, about 25 min. Then the end, which must restore
`stay_on_while_plugged_in` to 0 and uninstall both probe apps.
2026-12-23 00:58 UTC: steps 1 to 3 done, the host freed; the probe APKs arrived. Next: step 4 (the probe), step 5 (the links) if the
owner has the time, then the end, which must restore `stay_on_while_plugged_in` to 0 and uninstall both probe apps.
2026-12-23 00:36 UTC: steps 1 and 2 done; step 3 (cell S) stopped before any switch, the lab host's deploy older than the driver
needs (below), asked of the coordinating session. Steps 4 and 5 wait on the probe APKs. The phone is attached, its Wi-Fi on.
2026-12-23 00:16 UTC: no phone attached yet and no APK artifact; nothing has run on the phone. Watching for it again.
2026-12-22 22:10 UTC: checkouts and drivers ready (`viewer_cells_test.py`, `devtools_test.py`, `phone_net_test.py` pass); the lab host's
deploy serves the viewer with the presets. Waiting on the owner: the probe APKs' artifact (it needs a signed-in download) and the phone.

## The phone

Galaxy S23 (SM-S911B), Android 16, Chrome 159.0.8154.112, WebView 159.0.8154.107, on the laptop's USB, home Wi-Fi, one carrier (LTE). As
found: `mobile_data_always_on` 0, `stay_on_while_plugged_in` 0, Wi-Fi 1, mobile data 1, battery saver 1. Set: `stay_on` 7, read
back. The owner turned battery saver off by hand and closed 19 tabs after step 2 and before step 3.

## Step 2: the cellular network after Wi-Fi returns (measured, one switch)

`checks/cellular-after-wifi.jsonl`, addresses removed; seconds from the `svc wifi disable` command, on the laptop's clock.

| event | s |
| --- | --- |
| Wi-Fi's IPv4 address removed | 0.40 |
| the cellular interface's IPv4 address added | 0.56 |
| `svc wifi enable` | 20.09 |
| Wi-Fi's IPv4 address added | 24.77 |
| `CALLBACK_LOST` for the cellular network | 27.62 |
| the cellular interface's IPv4 address removed | 27.70 |

**2.9 s from Wi-Fi's address added to the cellular address removed**, with the setting at 0. Predicted: about 30 s; the third
reading allowed for was 5.4-5.5 s: neither was seen. `conn-1.txt`, taken 90 s after `wifi enable`, still lists one cellular network, the
carrier's IMS one, which `conn-0.txt` lists too; the internet one is gone. This switch: battery saver on, and 19 background tabs open in Chrome, against the sheet's "no other tab".

**The same reading over the whole sitting** (`phone-net-events.jsonl`, this switch and cell S's 20, the 20 with battery saver
off and no other tab): Wi-Fi's IPv4 address added to the cellular one removed, **2.23 to 2.93 s in 21 of 21**; Wi-Fi's address removed to
the cellular one added, 0.03 to 0.17 s.

## Step 3: cell S, try 1 (did not measure)

`viewer-switch-try1.jsonl`: 4 opens of 4 failed (two warm-ups, one *nearby*, one *on-demand*), "Cannot read properties of undefined
(reading 'length')", and the driver stopped by its rule. No Wi-Fi switch ran inside an open. The driver reads the report's
`steps`, which entered the client with schema 4 (`ad53d83f7`, in the release since `0318beb2d`, PR 574); the lab host serves client
files equal to the release's between `9eaecd509` and `b6b19c4e4`, whose report has none (read from the served files). B1's
status, "as the run sheet", did not name a version. Neither the driver nor the host was changed.

## Step 3: cell S, counted (build `0318beb2d`)

Between try 1 and this the coordinating session deployed `0318beb2d` on the lab host (job 20261223-0034-phone-deploy). Checked before
counting: five served client files equal to that commit's, `telemetry.js` among them, and the first open that passed reported schema 4 with its steps. The home
page's list of series was not checked. The page's command, the driver unchanged, on a fresh `--out` so no file mixes builds: `viewer-switch-0318beb2d.jsonl`, 00:36 to
00:54 UTC. **20 opens of 20 passed.** Every counted row is build `0318beb2d`; try 1's four rows are not counted.

| from Wi-Fi off to the walk's end | *nearby*, 10 opens | *on-demand*, 10 opens |
| --- | --- | --- |
| longest wait, ms: median, range | 17, 16-21 | 759, 625-920 |
| opens with a step over 100 ms or unpainted | 0 | 10 |
| opens with a step over 1 000 ms or unpainted | 0 | 10, each by an unpainted step; no painted wait reached 1 000 ms |
| steps passed by unpainted, an open | 0 | 1 (8 opens), 2 (2 opens) |
| longest wait before the switch, ms: median, range | 18.5, 16-32 | 216, 188-775 |
| errors in the report | 0 | 0 |

Against the predictions, as counts: *nearby* no step over 100 ms or unpainted in 10 of 10; "frames held" read 40 of 40 in each. *On-demand*
a step unpainted in 10 of 10, never a painted one over 1 000 ms. The decision rule is not applied here.

What the rows also show, for whoever reads them:
* *Nearby*'s 40 is the steps painted after Wi-Fi off, not frames already on the phone (the page's m3). At the fill it had
  fetched 10 frames (`fillFrames`), 7.4 MB of the 23.2 MB; the rest came during the walk. `report.view.decodedAhead` is read at the last frame, so it is 0 and
  says nothing of the frames ahead at Wi-Fi off.
* *On-demand*'s waits fall on every eighth frame, the first of a group. The first one asked after Wi-Fi off came 6.0 s after it,
  frame 16, unpainted in all ten, then frame 17 waited 426-854 ms: the switch was met 6 s late, not as it happened. The next group (frame 24, at 13.5 s,
  Wi-Fi back on since 12 s) waited 189-283 ms; frame 32 (at 21.0 s) waited 514-920 ms or went unpainted; later groups 156-301 ms.
* The first warm-up failed ("Uncaught (in promise)", cause not found), the WebSocket one passed; neither is counted. One start before it
  opened nothing: Chrome was in the background and its DevTools did not answer; it was brought to the front.

Mobile data: at most 0.46 GB (20 opens of 23.2 MB, as if all crossed mobile); not metered. Battery 35.3 to 37.5 °C, never paused.
Limits: one phone, one home Wi-Fi, one carrier (LTE), one evening; one series of 50 frames in groups of 8, its view delivery.

## Step 4: the app-shell probe (run 50958338669's APKs, both checksums as the run sheet's)

`app-shell-probe/*.json`, one row a load; WebView 159.0.8154.107, `sdkInt` 36, `targetSdk` 37, a relaunch before each load. Expectations:
`docs/native/evidence/app-shell-options.md`'s table.

| check | load | read | expected there |
| --- | --- | --- | --- |
| I4 | the client's headers, allowlist set | `crossOriginIsolated` false, no `SharedArrayBuffer` | false |
| I1 | + Document-Isolation-Policy, allowlist set | true; `SharedArrayBuffer`, a shared WebAssembly memory, and `Atomics.wait` in a worker | true |
| I3 | the same, empty allowlist | false | false |
| W2 | the default build, + Document-Isolation-Policy | the WebSocket did not open: "closed before open: code 1006"; the platform reports cleartext to 127.0.0.1 permitted; isolated | "opens on Android 17+, refused below (theory)" |
| W1 | the three loads of the cleartext-allowed build | the WebSocket did not open in any, the same code; cleartext reported permitted | "opens"; refuted by "refused or no `open`" |
| S1 | every load | the first chunk at 7-21 ms, the body's end at 1 528-1 575 ms | chunks before the end |
| M1 | every load | byte-exact at 64 KiB to 4 MiB; median round trip 0.54-0.70 ms at 64 KiB, 11.0-12.4 ms at 4 MiB | exact |

The message port was byte-exact too: 1.1-3.1 ms at 64 KiB, 13.4-21.1 ms at 4 MiB. `WEB_MESSAGE_SHARED_ARRAY_BUFFER` is offered.
**W1's cause is not known**: the same build opened its WebSocket on the emulator (WebView 162.0.8232.0, PR 618), so its rows do not carry over to this phone on that point. I2 and
M2 are not asked by the probe; W3 is sitting 4's.

**How the buttons were pressed**: the probe draws its first two buttons under the title bar on this Android 16 phone (edge to edge,
target 37), where no finger reaches them. They were focused with Tab, the focus read back from the activity's view tree, and pressed
with Enter (`tools/probe.py`): the same click handler, the app unchanged. Two tries before that saved no row: a tap that landed on the title bar, and
W2's button not found because a failed layout dump left the previous app's behind. Each row names its own page and build. An overlay app of the owner's (a screen dimmer) was running.
