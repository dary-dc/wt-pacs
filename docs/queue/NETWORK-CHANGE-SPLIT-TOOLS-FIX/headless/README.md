One round per option, 2026-12-21, this container (one Linux host, loopback, headless Chromium as installed), the `cut` cell
(`lab/session-survival/cells.sh cut 1`, 87 frames of 428 KB random bytes, relay at 20 Mbit, cut after 12 frames, `--change`).
`off`, `redial` (`change=redial`), `recycle`, `always` (`follow=always`), `failure` (`change=redial&follow=failure`, a 7 s
blackout 1 ms after the cut). `off-first-attempt.out`: the first `off` round never reached 12 frames in 60 s (cause not found;
the retry ran). `refusal.txt`: unknown `change=`/`follow=` refused by name; `refusal-mutant.txt`: the check removed.
These rows show the rows exist and their order (`close` before `closed` where the downloader closes); they time nothing.
The cut cell has a fill owed at the change, so the idle redial (B1) is shown by the downloader's test, not here.
