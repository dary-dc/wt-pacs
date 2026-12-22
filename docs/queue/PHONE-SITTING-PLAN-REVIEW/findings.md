# PHONE-SITTING-PLAN-REVIEW: findings

Blind review, 2026-12-22, of `docs/queue/PHONE-SITTING-PLAN/page.md` (ledger `1a0dcdd4c`) and `claude/phone-sitting-builds`
`301c21848` (CI run 50958338669), against PHONE-SITTING-PLAN's brief and §Reviews of `docs/queue-measure-2026-12-22.md`.
The reviewer wrote none of the work. Nothing ran on a phone or on the lab host. Labels: *read* (the cited code or doc
at the cited commit), *measured* (run here), *derived*, *theory*.

## Checked and holding

* **Builds** (*measured*, this container): both artifacts of run 50958338669 downloaded; `sha256sum -c SHA256SUMS` OK in each;
  their `build.txt` name `349dd3fed3900af0…` (JDK 17.0.21.1, gradle-8.14.3) and `33756f7ccc0bce1d…` (rustc 1.97.0,
  `ndk;27.2.12479018`, an aarch64 PIE for `/system/bin/linker64`). The three SHA-256s equal the page's. The run is a `push` on
  `claude/phone-sitting-builds` at `301c21848`, green.
* **The workflow** obeys the file's CI rules (*read*): new file only (`git diff --stat` from `claude/release-v0`: one file), triggered
  by a push to its own branch, `permissions: contents: read`, no secret, `checkout` and `upload-artifact` pinned by commit
  (checkout's pin is `gate.yml`'s).
* **The reading cell's order** equals §7's Williams table at `5b917b0dc`, and the three-arm order its six rounds twice; `o_r`
  recomputed (`random.Random(20261221).randrange(937)` ×12 = 48, 694, 72, 698, 457, 574, 68, 239, 241, 134, 767, 55) equals §7's.
  `--order` overrides `--rounds` in `round_order` (*read*), so the default 4 rounds does not cut the run.
* **Flags exist as spelled** (*read*): `switches.py` at `5b917b0dc` (`--base --transport --out --arm --order --seed --offsets
  --fill --pace --settle --switch --net-log --mobile-data-always-on --adb`); `phone.py` at `33756f7cc`; `viewer_cells.py` at
  `a684cfa5a` (`--origin --out --cells --pairs --series --most-mb --adb --read --wifi`); `serve.py` at `349dd3fed`
  (`--bind --port --cert --key`); the probe's packages, button labels and rows paths; `--raw-quic` at
  `server/src/transport/server.rs:63-65`; `deploy.sh` line 40 removes the exact server on a non-pair deploy.
* **P1** (*measured*): `0e3174c89` + `5b917b0dc` + `ecd39bce5` merge without conflict (`6b03f0d4e`, local, not pushed), and the
  merged page offers `change=redial|recycle` and `follow=always|failure`. PR 602's head has moved on to `90e692e50`, a line-doc
  commit over `ecd39bce5`; the page's pin, the reviewed commit, is the right one.
* **G1 is real** (*read*): `server/dev-server.py` at `0e3174c89` has no TLS argument, and the dev web image copies only
  `lab/viewer` and `lab/frame-clock` (`deploy/Containerfile` 85–86), so the deploy cannot serve `lab/session-survival/` either.
* **The viewer cells' numbers** (*derived* from `round-3-mobile.md` at `5c98c4978`): D 238 + T 46 + J 51 MB a pair a host, two
  hosts, six pairs = 4.0 GB; 7 arms × 2 hosts × 6 pairs + 4 warm-ups = 88 opens. Both as the page says.
* Times for steps 1–3 recompute (50 × ~95 s ≈ 79 min; 36 tries ≈ 57 min; native 3 h is §5.3's own *theory*).
* No host name, address or serial in the page; placeholders only.

## Blockers

**B1. The server for steps 1–3 has no build and no route on the lab host.** The page runs `serve 4434 bbr usb_cine` from
`docs/phone-rows/run-env.sh` on the host. That function is the laptop's recipe (`docs/devices.md` §7: podman, rootless
`podman unshare`, `$PWD/deploy/seccomp-uring.json`) and runs `IMAGE=wt-pacs-server-telemetry`, an image built locally
"at the run commit, once" with `podman build -f deploy/Containerfile --target server --build-arg FEATURES=telemetry …`
(`docs/devices.md`, *read*). The lab host "cannot build: the deploy images need more than 1 GB" (`docs/design/lab-host.md`)
and runs docker with registry images (`lab/host/deploy.sh`; `image.yml`'s `-dev` tag carries `telemetry`). The page names
no commit for the server, does not show podman or that image exists on the host, and leaves the local session to decide
which server it runs: the brief asks each cell's build. Fix: name the server's image and commit (e.g. the registry's
`wt-pacs-server:<commit>-dev`), write the one `docker run` line that does what `serve` does (host network, the loss and path
row variables, `--port 4434 --congestion bbr`, and `--raw-quic` for step 3), where its rows land and how they leave the
host; or show the telemetry image on the host and its commit.

**B2. The mobile data is not "at most about 7 GB".** The native arms alone send most of 192 cycles over the radio: `dbts_a1`
is 56 frames, about 69 MB, 1.23 MB a frame (`docs/htj2k-tiles.md`, `docs/client/evidence/navigation-memory.md`, *read*); a
pace cycle (frames 0–35, Wi-Fi off at 8 s, back at 20 s) carries about 17–33 MB after the switch, a fill cycle about 34 MB
after its middle frame, so 96 + 96 cycles are about 5–6.5 GB on mobile (*derived*, before fill reruns). With the viewer
cells' 4.0–4.5 GB, the fill cell's ~0.8 GB (20 fills, 60 % after the switch at 0.4 W) and decode's ~0.9 GB (its protocol's
own 0.6 + 0.3), the sitting is about 11–13 GB (*derived*), not 7. The owner's SIM allowance is the number the five lines
exist for; a sitting that runs out mid-cell loses that cell. Fix: per-step data in the order table, the total, and where a
smaller allowance cuts (e.g. the native rounds' `--rounds`, which §5.3 floors at 6 a cell).

## Minor

* **m1.** Step 4's "up to 95 min (88 opens, 240 s cap each)": the cap bounds it at 88 × 240 s ≈ 5.9 h; 95 min is a typical
  value, so the second half's "3 h" is not a bound. Say typical, and the bound.
* **m2.** Step 0 item 6 says `phone_net.py` is "left running … for steps 1–3", and in the same line that both drivers run it
  themselves, "one copy only". `switches.py --net-log` starts its own (`phone_net.start`, *read*) and `phone.py` writes its own
  `DIR/phone-net.jsonl` (its README). Drop the hand-started copy.
* **m3.** The restore puts `wifi_on` and `mobile_data` back with `settings put global`. Those keys record the radios' state;
  the radios are switched by `cmd wifi set-wifi-enabled` / `svc wifi` and `svc data` (*theory*, not tried). Record them, restore
  by the commands, read back.
* **m4.** Step 5 fixes `--seed 20261222`; the decode protocol says "The seed is drawn at the start and written in the rows'
  first line" (*read*, at `fc0254a88`). An existing protocol runs as written: drop the flag.
* **m5.** §7: the server is "alone on the host". The sheet keeps the deploy's 4433 server and web up through steps 1–3 without
  saying how that is alone. Take the deploy down for the hold (it is put back at the cut anyway) or state the reading.
* **m6.** C1–C9 have no commands; C7's warm-up of the reading cell has none (the fill's has). Write the C7 line
  (`--arm O= --order O --switch wifi-on@1`: with no `--switch` the driver defaults to Wi-Fi off at 8 s and on at 20 s,
  `switches.py` line 339, *read*) and the operator's line for each hand check.
* **n1.** "open in the host's firewall" / "8460 is not open" describe a deployment host's firewall in a public file; say
  "a port the host already serves" instead.
