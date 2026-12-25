state: done
started: 2026-12-25 20:35 UTC
heartbeat: 2026-12-25 23:38 UTC
by: a local run session (the owner's phone)
outputs: this file; docs/phone-rows/raw/2026-12-25/phone-sitting-b1/

B1 with B2 beside it, and A2's W3 in the same visit (`docs/queue/PHONE-PLAN-NATIVE/page.md` §B, §A2). Data only. No host name, address or serial.

## Resume

2026-12-25 23:38 UTC, what the phone waits for, as told by the two coordinating sessions (nothing tonight):
* **B3 is held**: `D1` leaves a frame on the dead connection until its idle timeout (`native-transport-arms.md` §12.6). Not before RECONNECT-KEEPS-DEAD-WIFI and its review.
* **LINK-TOTAL-COST**: one visit with RING-FEWER-NOTICES' arms, after CARRIER-ASK-WAIT; commit, run and command to come.
* **Sitting C is held** until CONTROLLER-DECISION, which may change its arms: no time and no ports asked of the owner.
* **W3**: on any visit, after HOST-SERVES-THE-PROBE-PAGE and its review.
* B1's recovery and B2's `D_os` are not quoted before SITTING-B1-READING's review.

2026-12-25 22:02 UTC: B1 and B2 done, §Result; the phone and the host given back, the lock free. Left: W3, on a later visit.
2026-12-25 21:34 UTC: `f238db911` deployed (job `20261225-2128-phone-deploy`); the uncounted pair read GO (at least 6 frames owed at *nearby*'s loss); the counted
run going since 21:33. The phone holds two things to take away: `/data/local/tmp/chrome-command-line` and the debug app (Beta), and B2's app
`net.wtpacs.networkcallbacks`; settings as in `out/settings-before.txt`. W3 not run: it needs a shell on the host (`PHONE-SITTING-PLAN/page.md` l. 192).
2026-12-25 21:28 UTC: started; the host lock taken; next: the image, the settings, the uncounted pair.
Prepared on the laptop, nothing run on the phone or the host. The images of `f238db911` are ready (the coordinator, 20:49 UTC). Waits only for the owner's time
(asked by the coordinator). At the start: take `docs/queue/HOST-LOCK.md`; get Chrome Beta past its welcome screens; read the three log properties B2 asks for.

The host, once the time is set and the lock is held: a job on `lab-host/jobs`, script `deploy.sh`, args `f238db911…` (40 hex) and `published`, then
`health.sh`, as 12-22's sitting did (`20261223-0034-phone-deploy`, 30 s). After the visit the same job with `f893d7743…`, the version last deployed
that way (`20261223-1632-deploy`), then health, then the lock freed.

## Set before the run

* **Commits.** Server images `f238db911`. Driver `claude/phone-chrome-by-package-fix` `0863c6284`, `--package com.chrome.beta`: `f238db911` names the
  owner's everyday Chrome. No difference between the two in `server`, `client`, `common`, `carrier`; in the lab, the browser by package only.
  B2's app: run 51667972224 (`c66b292ba`, its sources equal `f238db911`'s); its reader from `f238db911`.
  B2's kit is on the laptop: the zip's SHA-256 equals GitHub's digest of artifact 17802032861, the APK `055c17ee…` its own `SHA256SUMS`. The committed
  `network-callback-times/SHA256SUMS` (`83c24a14…`) is the first run's (51665989757, `8605873c5`); the app's sources are the same in both.
* **Browser.** Chrome Beta 161.0.8219.7. Cell S's rows (12-22) were taken in stable Chrome 159.0.8154.112 (their start line): both stated, no ratio.
* **One uncounted pair first**, agreed with the coordinator: cell O, `--pairs 1`, seed `20261225-trial`, a file of its own, never in the counted rows.
  It is read by `tools/trial_read.py` for one thing, whether frames were owed at *nearby*'s loss by the driver's own rule; it shows no wait and no
  recovery. **GO**: the counted run follows as pre-registered (`frames-owed-at-a-network-loss.md` §4), driver and page unedited. **STOP**
  (no frame surely owed): no counted run, the numbers to the coordinator. **ASK** (the open failed, or is void for another reason): the same, by reason.
* **Mobile data.** At most 0.65 GB counted (`--most-mb 650`) and about 0.05 GB for the uncounted pair.

## Result

25 December, 21:33 to 21:58 UTC. *Measured* on one phone (Galaxy S23, Android 16, SDK 36), Chrome Beta 161.0.8219.7, one series (`dbts_b1-q8-g8`), home Wi-Fi
to LTE (RSRP −93 to −95 dBm), one place, one evening; the battery 34.4 to 36.8 °C. Server images `f238db911`, driver `0863c6284`. Rows:
`docs/phone-rows/raw/2026-12-25/phone-sitting-b1/`, addresses masked; the driver's reader gives the same output on them.

### B1

**The uncounted pair**: GO, at least 6 frames owed at *nearby*'s loss; on demand had none surely owed. In no figure below.

**The counted run**, 14 pairs, 28 opens, none failed, none missed (`read-o.txt`, the driver's own reading):

| arm | valid | void | by the rule |
| --- | --- | --- | --- |
| *nearby* | 14 | 0 | **rides out the loss: 10 of 10** of its first 10 counted; no step over 100 ms or unpainted across the loss in any of the 14 |
| *on demand* | 10 | 4, no frame surely owed | reported, no verdict asked: longest wait across the loss 777 ms (678–897); a step unpainted in 3 of 10 |

Medians (range) over the valid opens:

| | *nearby* | *on demand* |
| --- | --- | --- |
| frames owed at the loss, at least | 5.5 (3–13) | 1 (1–5) |
| longest wait across the loss, ms | 24 (14–31) | 777 (678–897) |
| the loss after the first picture, ms | 251 (204–318) | 6883 (6826–6916) |
| frames decoded ahead at the loss (*decoded only*, a lower bound of the margin) | 1 (0–1), at most 0.94 s of reading | 0 |
| frames arrived at the poll before the loss (`linkFrames`), beside it | 5 (1–10) | 8 |
| **recovery**: first rise of `view.bytes` read 0.2 s or more past the loss, ms | **1552 (863–3662)** | 1560 (1016–2782) |

* **The recovery's definition is this session's, set after seeing the rows, not pre-registered.** `PHONE-PLAN-NATIVE/page.md` asks for "the time from the loss to the
  first rise of `view.bytes` after it". Taken to the letter (the driver's line "bytes again after the loss, at most") it is 56 ms (5–90) in *nearby*: in 24 of 24
  valid opens bytes rise once more within 0.2 s of the loss, before or about when Android names mobile data the default (B2). Those bytes are
  most likely what the phone already held (*theory*; the cell's own drain allowance is the same 0.2 s). The table skips them and takes the next rise, read by polls about 125 ms apart.
* Which frames had arrived is not in the report, so the margin by arrival is not given.
* *Nearby* in the first 10 counted opens decided the rule; the run went to 14 pairs because on demand reached 10 counted only there.
* Cell S (12-22) ran in stable Chrome 159.0.8154.112: no ratio against it.

### B2

28 Wi-Fi losses and 28 returns in the counted run, the app in its foreground service behind Chrome. Reader `callback_times.py` of `f238db911`, unchanged.

| log | verdict of the reader |
| --- | --- |
| as recorded (`b2-untouched.jsonl`) | 84 switches, all void: "app neither in front nor in its service" |
| the same with the app's start lines before it (`b2-with-start.jsonl`) | 84 switches, none void; `D_os` away from Wi-Fi **0.018 s (0.011–0.049)**, 28 values; **`k` = 1** |

* **The added lines**: the app's 11 first event lines, `service.start` among them at 21:30:30.053 UTC (`wall_ms` 1798234230053), read from the phone's own `logcat` buffer at
  about 21:34 and kept with their original stamps (`app-start-rows.jsonl`). The driver starts its log with the run, after the app. The service was seen in the foreground (`dumpsys`) before and during the run.
* **The 28 "unheard"** are switches "to 52" that come 0.130 s (0.100–0.212) before each move to LTE. In the raw log their request is one kept for
  some other apps by number, not the phone's own default request; network 52 is most likely Android's "no network" placeholder (*theory*). Counted from that earlier line, the app hears
  of LTE after **0.152 s (0.118–0.227)**: the 0.19 s limit between `k` 1 and 2 falls inside that range. The reader's anchor is the later line, as registered for "the first decision"; which one is right is not decided here.
  One loss's five lines in full, masked: `os-switch-lines-masked.txt`. Over the run, all 56 lines to 52 are other apps' requests; the phone's own request (`callbackRequest: 1`)
  moves only to a real network, 56 of 56.
* The app's first word is the loss, not the new network: its default `onLost` comes 0.012 s (0.003–0.042) before that earlier line, and LTE's `onAvailable` 0.164 s (0.131–0.233) after `onLost`.
* Wi-Fi's return: `D_os` 0.024 s (0.016–0.077), 28 values.
* The published phone logs are filtered (`tools/net_filter.py`: no address, name or other app); the reader's output on them is byte for byte the same. The raw ones stay on the laptop.

### W3, and what else to know

* **W3 not run**: its page must be served on the lab host itself; HOST-SERVES-THE-PROBE-PAGE is queued for it.
* Chrome Beta ran with `--disable-fre --no-default-browser-check --no-first-run` from a flag file: its welcome screen offers an account or terms that are the owner's to accept.
* **Data**: 673 MB on the wire in the counted run, over Wi-Fi and mobile together, against `--most-mb 650` (it stops new opens past the mark, so the last went over), and 69 MB in the
  uncounted pair. Of that about 170 MB came between a loss and Wi-Fi's return, so on mobile, by the page's count (*derived*; what mobile carried just after Wi-Fi's return is not in it).
* **Given back**: phone RESTORED (each setting read back), flag file, debug app and B2's app gone, Chrome Beta left installed. The host runs `f893d7743` again, as before the visit, healthy; the lock is free.
