state: done
started: 2026-12-22 03:47 UTC
heartbeat: 2026-12-22 03:53 UTC
by: vefuHh12
outputs: docs/queue/PHONE-SITTING-PLAN/page.md (f1a6045ee)

## Resume

2026-12-22 03:53 UTC: page.md corrected and pushed (B1, B2, m1-m6, n1); next: self-check flags at cited commits, line doc, ledger.py done
2026-12-22 03:49 UTC: B1 facts read: dev image aa8e4958e (image run 50850980886 green; lab-tools adds only server tests); next: B2 data derivation, then edit page.md in /tmp/wt-ledger
2026-12-22 03:47 UTC: claimed 03:50; reading B1 sources (run-env.sh serve, image.yml, deploy.sh); next: edit docs/queue/PHONE-SITTING-PLAN/page.md in /tmp/wt-ledger
2026-12-22 03:47 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. `docs/queue/PHONE-SITTING-PLAN/page.md` corrected in place (ledger `f1a6045ee`); nothing run on a phone or the lab host; the commands are read, not tried.
B1: steps 1–3's server is `ghcr.io/dary-dc/wt-pacs-server:<aa8e4958e…>-dev` (release-v0 `aa8e4958e`, image run 50850980886 green, features `telemetry lab-levers lab-classify lab-frame-cache`). The page build adds only server tests over it (`c6766faef`). One `docker run` (`up`) does what `serve` does: host network, the loss and path row variables, the seccomp profile at that commit, `--port 4434 --congestion bbr`, and `--raw-quic` for step 3. The rows stay inside the container; `down` copies them out with the log to `~/sitting/step<N>/`, and at the cut they go to the laptop by `scp` with checksums. Each start mints a new certificate, so each swap writes a new transport file.
B2 (*derived* from the series' sizes): step 1 0.05–0.22 GB, the fill 0.8, native 4.8–6.5, viewer 4.2–4.5, decode 0.9: **about 11–13 GB**, not 7. A smaller allowance cuts first the native rounds (`--rounds 6`, verdict provisional, about 8–10 GB in all), then the viewer cell (it resumes on a later allowance), then decode. The reading cell is never cut.
m1: step 4 takes about 95 min typically, at most 5.9 h; the second half typically 3 h, at most about 7.5 h. m2: the hand-started `phone_net.py` is dropped. m3: the radios are restored with `svc wifi`/`svc data` and the keys read back (*theory*). m4: no `--seed` on decode. m5: the deploy is stopped by its compose label for the hold and started again at the cut (*theory*, not tried on the host). m6: a command or operator line for each of C1–C9, C7 included. n1: no firewall wording.
Line doc: `docs/lines/transport.md` on `claude/phone-sitting-builds` still points at the page and stays true; it was not pushed, because a push there reruns the builds.
For the owner: the sitting needs about 11 to 13 GB of mobile data, not 7. If your allowance is smaller, the sheet says what gets cut first. The lab host runs a ready-made server image from the registry under docker and builds nothing.
