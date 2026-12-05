state: started
started: 2026-12-05 16:26 UTC
heartbeat: 2026-12-05 16:48 UTC
by: 2wovDXq5
outputs: (pending) findings here and in PR 493's body
## Resume
At abc59e2c7. Done: the small commits' mutants re-run (/home/user/mutants.txt, to be copied into RELEASE-1204-REVIEW/): 5f66c754a's line deleted fails its test (70/71); d3b0f4093's filter mutants [12]\d* and [0-2] each fail the new test. Gate whole on a fresh clone: GATE OK in 936 s, 5 skips by name (RELEASE-1204-REVIEW/gate-abc59e2c7.txt). Running: demo-series.sh dbts_b1 usb_cine and the deploy images. Data fetched: dbts_b1, usb_cine (in /home/user/mut/lab/av1/data). Next: scripts/demo-series.sh OUT dbts_b1 usb_cine; the deploy image (REGISTRY=mirror.gcr.io/library, BUILD_CA proxy CA, MEMLOCK=8388608 NOFILE=20000, EVERY_SERIES=1, VISIT_REPORTS on and off); the tour (own probe tour.mjs, to be pushed into RELEASE-1204-REVIEW/) desktop and Pixel 7, dbts_b1 and usb_cine; then findings into PR 493's body.
