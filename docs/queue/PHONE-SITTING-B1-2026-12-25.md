state: running
started: 2026-12-25 20:35 UTC
heartbeat: 2026-12-25 21:34 UTC
by: a local run session (the owner's phone)
outputs: this file

B1 with B2 beside it, and A2's W3 in the same visit (`docs/queue/PHONE-PLAN-NATIVE/page.md` §B, §A2). Data only. No host name, address or serial.

## Resume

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
