state: running
started: 2026-12-22 22:07 UTC
heartbeat: 2026-12-23 00:36 UTC
by: a local run session (the owner's phone)
outputs: this file; docs/phone-rows/raw/2026-12-22/phone-sitting-1/

Sitting 1 of `docs/queue/PHONE-SHORT-SITTING/page.md`, read at ledger `d63efa482e864506317abe1c9f24eeb523405e74`, with steps 6
and 7 of `docs/queue/PHONE-SITTING-PLAN/page.md` at the same commit. Tools: `claude/release-v0` `524e57ed05534d57c1c5f82d4d1b84da93056928`,
a clean checkout. Data only: nothing decided here, no other row's state changed. No host name, address or serial.

## Resume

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
carrier's IMS one, which `conn-0.txt` lists too; the internet one is gone. Limits: one switch; battery saver on, and 19
background tabs open in Chrome, against the sheet's "no other tab".

## Step 3: cell S, try 1 (did not measure)

`viewer-switch-try1.jsonl`: 4 opens of 4 failed (two warm-ups, one *nearby*, one *on-demand*), "Cannot read properties of undefined
(reading 'length')", and the driver stopped by its rule. No Wi-Fi switch ran inside an open. The driver reads the report's
`steps`, which entered the client with schema 4 (`ad53d83f7`, in the release since `0318beb2d`, PR 574); the lab host serves client
files equal to the release's between `9eaecd509` and `b6b19c4e4`, whose report has none (read from the served files). B1's
status, "as the run sheet", did not name a version. Neither the driver nor the host was changed.
