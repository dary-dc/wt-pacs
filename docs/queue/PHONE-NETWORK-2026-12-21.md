state: done (arm A)
started: 2026-12-21 15:42 UTC
heartbeat: 2026-12-21 22:35 UTC
by: a local run session (the owner's phone)
outputs: claude/work-ledger docs/phone-rows/raw/2026-12-21/phone-network/a-migration/ (rows), docs/phone-rows/raw/2026-12-21/tools/ (cell-a.sh, handover_am_ctx.py, dial_probe.py)

## Resume

2026-12-21 17:01 UTC: arm A done, HOST-LOCK freed. Data only: nothing decided here, no other row's state changed. Nothing
of this row is left to do; the next phone arms are the lines' (`docs/lines/client.md` and `docs/lines/native.md`, §Open).

**Asked of this row at 17:20 UTC and not run**: cells T, D, J of the 12-10 card, interleaved on the lab host and the second
host. The kit's page, served from the laptop, is refused by a deployed server's origin rule (`docs/WIRE.md` §Which pages
may dial; *source*, not tried on the second host) unless the server lists it with `--allow-origin`, a server change; on the
second host only the deploy flow may make one, and the lab host alone would repeat 12-10 without the comparison asked. The
owner gave no word to run them; PHONE-VIEWER-DRIVER was queued instead.

## Arm C: the protocol gap (reported, not patched)

`h3-fetch.md` §The rule for the phone's cells with S asks, built and reviewed before the sitting: a fetch arm of
`lab/session-survival/index.html` (`?arm=fetch`), S on the lab host's 4434 with `worker_processes 1` and `error_log info`
swapped with W between blocks, and the outcome reader. H3-OUTAGE's result lists the page arm as owed; no branch carried any
of them on 2026-12-21 15:40 UTC. `lab/net-client/h3.mjs` is the runner's client for cell O, not a phone page. So C did not run.

## Arm A: the 2026-12-10 migration cell repeated

**What**: `claude/migration-official:docs/transport/evidence/connection-migration.md` §5 as the cellular sitting's step e ran it
(`docs/queue/PHONE-ROUND-SITTING-CELLULAR.md`), unchanged: `usb_cine` 64 frames at 937 ms, Wi-Fi off at 8 s and on at 20 s, 8
rounds, arm `built`. The page and client at `265ba3a7b`; `series-server` built from it with `--features telemetry` (the 12-10
build, the same binary, sha256 `7b416adcba32b403…`), on the lab host's UDP 4434 for the cell only, the host's CA certificate.

**The host**: the lab host (its ceiling about 53 Mbit/s, `host-ceiling.md`; nothing here is a rate), the release deployed at
`a3ac5c27e` in host mode, untouched; HOST-LOCK held 15:42-17:01 UTC; `lab-host/jobs` `0777571e4` at the start and the end
(`heads.txt`), so no runner job during the cell. The server copy and its `/tmp` files removed after.

**The phone**: the Galaxy S23, Android 16, **Chrome 159.0.8154.107** (12-10: 158.0.8127.107), on the laptop's USB charging,
Wi-Fi on, data on at the start of each round. Before (15:43): brightness auto, `stay_on` 0, timeout 30000, `low_power` 1, zen 0,
mobile data 0, Wi-Fi 1; set for the cell: timeout maximum, `stay_on` 7, `low_power` 0; put back after (mobile data off as
before). **Differences from 12-10**, said: DND not set and brightness left auto (12-10: DND on, brightness 1); no `watch.sh`
log; battery 37.3 °C at the start and 37.1 °C at the end (12-10: 30.8 / 31.0), charging from 47 % to 62 %; clocks phone − host
−1 352 ms (12-10: −721 ms; both within the 2 s).

| cell | start UTC | end UTC | commit | rows | battery °C start/end | repeat? |
| --- | --- | --- | --- | --- | --- | --- |
| A, try 1 | 16:38:35 | 16:38:54 | `265ba3a7b` | `a-migration/driver-try1.log` | 37.3 / — | yes, no round ran: the page server's `gen_dev_cert.sh --if-needed` renewed the local dev certificate and rewrote `client/dev-transport.json` to `127.0.0.1:4433` over the host's file (on 12-10 the certificate was fresh); and Chrome 159 answered the first evaluate "Cannot find default execution context" |
| A, try 2 | 16:39:30 | 16:40:18 | `265ba3a7b` | `a-migration/driver-try2.log` | 37.5 / — | yes, no round ran: "the page never dialled" (the same file, and try 1's tab left open: the driver took the first tab with the round's URL, a frozen background one) |
| A, try 3 | 16:43:35 | 16:44:24 | `265ba3a7b` | `a-migration/driver-try3.log` | — | yes, no round ran: the transport file fixed, the stale tabs not yet found; `dial_probe.py` then showed the stale tabs, closed over DevTools (only the cell's), and a fresh tab dialled 4434 `ready` |
| A | 16:48:53 | 16:59:52 | `265ba3a7b` | `a-migration/` (`handover.jsonl`, `path.jsonl` with every `remote` replaced by `remote-N` in order of first sight, 24 of them; `summary.txt`, `clocks.txt`, `driver.log`, `heads.txt`) | 37.3 / 37.1 | no: 8 rounds, each `done` on Wi-Fi at its start, none void |

**Harness changes between tries** (none changes what the cell measures; tools in `docs/phone-rows/raw/2026-12-21/tools/`):
`cell-a.sh` is 12-10's `cell-e.sh` with the rows in a new directory, `dev-server.py --transport` given a host file outside
`client/` (which also skips the certificate renewal), and `handover_am_ctx.py`: 12-10's `handover_am.py` plus a retry of an
evaluate answered "Cannot find default execution context", for up to 10 s.

**Result** (*measured*, the summary's own lines): every switch of every round `died`, one re-dial a switch, 0 moved sessions, 0
unclaimed moves, 0 failed. The reader's longest wait at the switch to mobile data **555-1 956 ms, median 1 699** (12-10:
1 625-2 668, median 1 697); back to Wi-Fi **411-528 ms, median 447** (12-10: 251-647, median 459). Round 5's 555 ms to mobile
is outside 12-10's range and the only such value; not read further here.

**Fixtures and limits**: one phone, one Chrome, the carrier at the owner's place, the home Wi-Fi, one host; `usb_cine` (64
frames, lossy-sourced: a function check, not the product's exact content); reading pace only, no fill in flight; 8 rounds;
the 12-10 instrument and page, not the V0 viewer. Nothing claimed past these.
