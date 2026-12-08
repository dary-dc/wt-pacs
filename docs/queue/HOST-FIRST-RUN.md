state: done
started: 2026-12-08 18:16 UTC
heartbeat: 2026-12-08 18:57 UTC
by: 2oAcdZDi
outputs: lab-host/jobs (new orphan branch, three jobs at claude/release-v0 4c45b8e42); claude/net-check 830e1319f and 07b266f58 (fast-forwarded to 4c45b8e42, then ask.json only); net-check runs 48128825358 and 48130011169; rows and job answers in docs/queue/HOST-FIRST-RUN/. No PR, nothing merged.
## Resume
Done. No line doc written: the transport line doc lives on the product branches, and claude/net-check is kept a fast-forward of
claude/release-v0 plus ask.json; HOST-FIRST-RUN-REVIEW or RELEASE-V0-GATHER-3 records this row there.
## Result
* **Image workflow**: it had already run by push on `claude/release-v0` at 30a70d337 (run 48117576814) and 4c45b8e42
  (48117600540), both success, before this row (**measured**, GitHub's run records).
* **Runner's first jobs**, answered on `lab-host/results` within about a minute of the push, all exit 0 (copies in
  `HOST-FIRST-RUN/job-*.txt`): `deploy.sh 4c45b8e42` pulled both public images and came up healthy in 40 s; `health.sh`:
  the page over 443 with COEP and HSTS, the series list `dbts_b1-q8-g8, dbts_b1, usb_cine`, the transport file naming
  `:4433`, both containers healthy at about 5 MiB each; `kernel.sh`: cubic, rmem/wmem_max 7 500 000, defaults 1 048 576, GSO
  and GRO on, `tx-udp-segmentation off [fixed]`, kernel 6.17.0, 2 CPUs, 977 100 kB. No host value in any answer (checked).
* **GitHub-hosted check, run 1** (dbts_b1, HTJ2K, 6 rounds × ts/wasm/ws; one Azure centralus runner, SwiftShader GL, TCP
  connect about 143 ms): **18 of 18 failed, every one at 15 of 50 frames**, all 15 exact, no error, fill 7.2-14.1 s, first
  exact picture 2.7-5.1 s. So UDP 4433 **was reached** (the ts and wasm arms received frames over WebTransport) and the
  WebSocket too; 4434 was not exercised (no pair profile on the host). Why the page stops at 15 is **not found**: the same 15
  on all three transports points at the page or the series, not the link (**theory**).
* **Run 2** (series null, so the host's FIRST `dbts_b1-q8-g8`, `--decoder htj2k` as `deploy/README.md` §The checks from
  outside writes it; 2 rounds; westus2, 180 ms): **6 of 6 "no result in 300 s"**: the page never reported. Possibly the
  README's check line names the wrong decoder for that series, **not checked**.
* **T6 and T7** (`docs/queue/V0-INVENTORY.md`): nothing decided. T7: UDP from an off-host client reaches the host-network
  deploy, frames arrive exact; no rate claimed. T6: no comparison, the check fails before any fill completes.
* Fixtures and limits: one host (2 vCPU, about 1 GB, about 50 Mbit/s, not measured here), two GitHub-hosted runners in two
  Azure regions, headless Chromium on software GL, one series each run; the host's ceiling was never approached.
* **For the owner, in plain words**: the lab host works end to end: a push asks it to deploy, it deploys the release in
  40 seconds and answers, with nothing about the host leaking. A browser on GitHub's machines then opened the deployed viewer
  over the real internet and got exact pictures over all three transports, so the ports are open. But the viewer stopped
  after 15 of the 50 slices every time, and on the default series it never finished at all. That is the next thing to fix
  before any transport number from this host means anything; a row to diagnose both is suggested to the coordinator.
