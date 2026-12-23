# The phone sitting: one run sheet

Written 2026-12-22 by PHONE-SITTING-PLAN from the protocols as they stand on their branches; nothing here was run on a phone.
A local session follows it top to bottom. Every choice is made below; where a precondition is missing, the sheet says which
step is skipped and what the protocol already says happens then. Labels: *stated* (the protocol's own words, cited),
*derived* (computed here from what is stated), *theory*. Corrected in place 2026-12-22 by PHONE-SITTING-PLAN-FIX from the
review's findings (`docs/queue/PHONE-SITTING-PLAN-REVIEW/findings.md`: B1, B2, m1–m6, n1), and again by PHONE-SITTING-PLAN-FIX-2
from its review's (`docs/queue/PHONE-SITTING-PLAN-FIX-REVIEW/findings.md`: B1, m1, m2, n1).

Placeholders, set only in the local shell, never written to the repository: `$LAB` the lab host's DNS name, `$SECOND` the
second viewer host's, `$ADB` = `adb -s <serial>`, `$OUT` a fresh directory outside the repository.

## Preconditions (each checked at step 0; a missing one skips what it names)

| # | what | status 2026-12-22 03:30 UTC | if missing at the sitting |
| --- | --- | --- | --- |
| P1 | The page's build: `claude/lab-tools` `0e3174c89` with PR 614 (`5b917b0dc`) and PR 602 (`ecd39bce5`) merged, nothing else (`network-change.md` §7 *The page's build*) | not merged; both reviews passed; the two merges are textually clean (`git merge-tree`, checked here) | reading cell and fill do not run |
| P2 | An HTTPS origin on the lab host for the lab page and its transport file: `server/dev-server.py` serves HTTP only (no TLS option at `0e3174c89`) | **open: a gap, named below (G1)** | §7's own rule: measurement 2 does not run, said; the reading cell runs its three-arm form (O, R, C, 12 rounds); the fill does not run; the decode and memory cells do not run |
| P3 | PHONE-DECODE-MEMORY-PROTOCOL-FIX-REVIEW done | fix pushed (`fc0254a88`), review not yet run | decode and memory cells do not run |
| P4 | The owner's decision on HTTP/3 fetch, after EMULATOR-SWITCH-ORDER | not taken; that row has not run | step 9 does not run |
| P5 | The builds below match their checksums on the laptop, and the server image's on the host | — | the cell that uses the build does not run |

## Builds (CI, `claude/phone-sitting-builds` `301c21848`, workflow `phone-sitting-builds.yml`, run 50958338669, both jobs green)

| artifact | from | toolchain | SHA-256 |
| --- | --- | --- | --- |
| `probe-apks/app-cleartextAllowed-debug.apk` | `claude/app-shell-probe` `349dd3fed3900af025013217a9c58ff3f943e495` | JDK 17.0.21.1, Gradle 8.14.3, `platforms;android-37.0` | `f12e6ff68c96832f6759fd71009ac78ef2f82743b0b261eca543da87eaf4ed1d` |
| `probe-apks/app-cleartextDefault-debug.apk` | the same | the same | `a010273fa7d083b02a710f3a32d45cf0fd39b50083ce5728157deed58e84c028` |
| `switch-client-aarch64/switch-client` | `claude/native-switch-harness` `33756f7ccc0bce1d690518cf63afd43d29e3d6ac` | rustc 1.97.0, `ndk;27.2.12479018` (r27c), `aarch64-linux-android`, API 24 clang | `79c3b84b069c1aa07af396444056f29b8bb5d39dd63e0509cc5f35b9b2c5ad6b` |

The server of steps 1–3 (§The lab host), workflow `phone-sitting-server.yml` on the same branch at `7c0c06083`, run
50968218403, both jobs green; `docker compose -f deploy/compose.yml build server` with `SERVER_FEATURES="telemetry lab-levers
lab-classify lab-frame-cache"` (`image.yml`'s dev set), one runner per platform, `docker save | gzip -n`:

| artifact | from | image id (`build.txt`) | SHA-256 |
| --- | --- | --- | --- |
| `server-dev-image-amd64/wt-pacs-server-dev-amd64.tar.gz` | `claude/lab-tools` `0e3174c896317c770c3e8779ad699c26646902d0`, tag `wt-pacs-server:0e3174c896317c770c3e8779ad699c26646902d0-dev` | `sha256:a3fa273b0c7a8909d6419fef64d4b1f37e73c3c8fcab143e6c1abc2c2bb07ffd` | `21f22a480bc206c4b2166f0694743409b4ba956121595985d30c9e1146bd6484` |
| `server-dev-image-arm64/wt-pacs-server-dev-arm64.tar.gz` | the same | `sha256:7291e9a309dad0374dcf8bccf725e72b7fb63dbbe1d906df7524e6ac8492a129` | `284fa43bcb919b4ebc4b503cd94dd8bb41483cf1a4137e24a60d9d348f2fe369` |

Checked (*measured*, 2026-12-22): both jobs' logs print `39:    pub remote: String,` from `path.rs` at the built commit;
both artifacts downloaded here pass `sha256sum -c`; the amd64 image's `series-server`, taken from its layer, lists
`--raw-quic` in `--help` and carries `remote` among the path row's field names. The arm64 binary was not run here. Not
loaded or run under docker here; on the host, the loaded image's id is compared with `build.txt`'s.

Fetch: `gh run download 50958338669 -R dary-dc/wt-pacs -D $OUT/builds` and `gh run download 50968218403 -R dary-dc/wt-pacs
-D $OUT/builds`, then `sha256sum -c SHA256SUMS` in each directory.
The artifacts expire 90 days after the run (GitHub's default); a rebuild is a push to the branch, and new checksums are
new builds. The APKs are debug builds signed with the runner's throwaway key: any copy of the probe already on the phone
is uninstalled first (Android refuses an update signed by another key: *theory*, not tried).

## Order, and why

| step | cell | phone network | host's UDP 4434 | time (derived unless cited) | mobile data (derived, below) |
| --- | --- | --- | --- | --- | --- |
| 0 | checks | Wi-Fi on, mobile on | taken (HOST-LOCK) | 20 min | under 0.05 GB |
| 1 | browser switch, measurements 1–3 (reading cell) | switched by the driver | the dev server, `usb_cine` | 80 min (50 tries × ~95 s); 57 min in the three-arm form | 0.05–0.22 GB |
| 2 | the fill, measurement 4 | switched by the driver | the dev server, `dbts_a1` | 25 min (warm-up + 20 tries; the queue's "about 20") | about 0.8 GB, + 41 MB a rerun |
| 3 | native reconnect against migration (`native-migration.md` §5.3) | switched by the harness | the same server, `--raw-quic` added | about 3 h (*stated*, §5.3, theory) | 4.8–6.5 GB, + 34 MB a fill rerun |
| — | **the one cut point** | | freed, the deploy put back | | |
| 4 | the viewer cells on both hosts | **Wi-Fi off from here to step 7** | the deploy's own | about 95 min typical; at most 5.9 h (88 opens × the 240 s cap) | 4.2–4.5 GB |
| 5 | decode and memory (if P2, P3) | Wi-Fi off | — | 45 min (*stated*, the protocol §4) | about 0.9 GB (*stated*, the protocol §4) |
| 6 | the app-shell probe (I1, I3, I4, W2, W3) | Wi-Fi off | — | 10 min | about 0 (W3 ran at the cut, on Wi-Fi) |
| 7 | the local links, timed | Wi-Fi off | — | 25 min (*stated*, probe README) | about 0: on the phone (*theory*) |
| 8 | restore | as saved | — | 10 min | — |
| 9 | HTTP/3 fetch across a switch (if P4) | switched | nginx via `h3.sh`, under a new hold | not stated anywhere | not derived |

About 5 h for steps 0–3; steps 4–8 typically 3 h, at most about 7.5 h (the viewer cells' cap), before reruns (derived).
Mobile data about 5.6–7.5 GB in the first half and 5.1–5.4 GB in the second: **about 11–13 GB in all** (derived).

**Mobile data, derived from the series' sizes.** Bytes over the radio are those asked after Wi-Fi goes off; the upper end
counts every later frame on mobile, the lower end only those asked before Wi-Fi is back. Sizes: `usb_cine` 64 frames,
4 992 262 B HTJ2K, 78 kB a frame (`docs/av1/groups.md`); `dbts_a1` 56 frames, ≈ 69 MB, 1.23 MB a frame
(`docs/htj2k-tiles.md`).
* Step 1: Wi-Fi off at 8 s + `o_r` of a 60 s try at 937 ms an ask: 13 (back at 20 s) to 56 of 64 frames, 1.0–4.4 MB a try;
  50 tries 0.05–0.22 GB (36 in the three-arm form, 0.04–0.16).
* Step 2: off at 0.4 W of a fill, about 60 % of `dbts_a1` after it, 41 MB a try; 20 tries 0.83 GB; the warm-up on Wi-Fi.
* Step 3: 192 cycles, half pace, half fill (§5.3). A pace cycle (frames 0–35, off at 8 s, on at 20 s) carries 13 to 27
  frames, 16–33 MB; a fill cycle (switch at its middle frame) 28 frames, 34 MB: 96 × 16–33 + 96 × 34 = 4.8–6.5 GB.
* Step 4: D 238 + T 46 + J 51 MB a pair a host (`round-3-mobile.md` at `5c98c4978`) × 6 pairs × 2 hosts = 4.0 GB, and four
  warm-ups of about 46 MB; `--most-mb 4500` stops it at 4.5 GB, page loads and failed opens included only by margin.
* Step 5: cell E ~0.6 GB, cell M ~0.3 GB (the protocol's own), and its two warm-ups.

**Where a smaller allowance cuts**, in this order; the reading cell (step 1, at most 0.22 GB) is never cut, its rows are
the decision the sitting exists for:
1. Under about 13 GB: step 3 with `--rounds 6`, §5.3's floor (6 rounds a cell): 96 cycles, 2.4–3.3 GB, the total about
   8–10 GB. Its decision counts are written for 12 rounds ("9 of 12"), so that verdict is reported **provisional**.
2. Under about 10 GB: step 4's `--most-mb` set to what is left; the cell stops at its budget and a later run with the same
   `--out` opens only what has no passing row, so it finishes on the next allowance.
3. Under about 6 GB: step 5 (0.9 GB) waits for the next allowance; it runs only with P2 and P3 in any case.

Why this order:
* **Checks first**: a failed check stops a cell before it has spent the phone's battery or the mobile data.
* **The browser cells before the native arms**: the native harness flips `mobile_data_always_on` per condition; §7 needs it
  0, written and read back by its driver, and its rows are the decision the sitting exists for. Run first, nothing before
  them has touched the setting.
* **The fill straight after the reading cell**: the same build, driver, page and server image; only the series changes.
* **The native arms last on 4434**: the same dev image with `--raw-quic` (a run-time flag of the product server at
  `0e3174c89`, `server/src/transport/server.rs:63-65`) serves them and writes the path rows §5.3 asks for, so the host
  changes one flag, not the server (derived). Their harness restores the setting and Wi-Fi on every exit (`phone.py`).
* **The cut after step 3**: everything before it needs the host's 4434 and the lock, the switch drivers and Wi-Fi; nothing
  after it does. At that point the lock is freed, the deploy is started again, the phone's settings are restored, and both halves
  start from the same saved state. A cut anywhere else splits a cell or holds the host overnight.
* **Wi-Fi off from 4 to 7**: the viewer cells refuse Wi-Fi (`viewer_cells.py`, unless `--wifi`), decode and memory use the
  radio by design; the probe and the links do not care, so they ride on the same state and Wi-Fi is turned once.
* **The local links after the isolation loads** (*stated*, the probe README's order): the timed run wants nothing else open.
* **HTTP/3 last**: a dead HTTP/3 connection makes Chromium mark the alternative service broken: "Disable alternative
  services for this request and retry it. If the retry succeeds, then the alternative service will be marked as broken
  then." (Chromium, quoted in `h3-fetch.md`), skipped for 300 s and doubling on each repeat
  (`kDefaultBrokenAlternativeProtocolDelay`, `broken_alternative_services.cc`, as `h3-fetch.md` cites). Run earlier, it
  could carry that state into another cell; run last, it touches nothing after it.

## The lab host: one hold, the swaps on UDP 4434

One hold covers steps 0–3: `host.py hold PHONE-SITTING` before step 0's host check, beaten at least every 30 minutes
(`host.py hold PHONE-SITTING` again), `host.py free PHONE-SITTING "<what ran>"` at the cut. No runner job between the
first and last try of a cell (§7).

**The server of steps 1–3: the dev image of P1's server, `claude/lab-tools` `0e3174c896317c770c3e8779ad699c26646902d0`,
built on CI** (§Builds, `wt-pacs-server:0e3174c896317c770c3e8779ad699c26646902d0-dev`), with `image.yml`'s dev features
`telemetry lab-levers lab-classify lab-frame-cache`. P1's server is needed, not the release's: over `aa8e4958e`,
`claude/lab-tools` adds `9d1c98fe4` (the client's address and wall clock in each path row) and its test `29ed6b663`, then
the server test `c6766faef`; `lab/server-telemetry/src/path.rs` has `pub remote: String` at `0e3174c89` (line 39) and no
`remote` at `aa8e4958e`, so the registry's `aa8e4958e-dev` would leave C5, measurement 3's address clause and §5.3's I1
and I2 unscored (read). PRs 614 and 602 touch no `server/`, `lab/server-telemetry/`, `deploy/` or Cargo file, so P1's
server is `0e3174c89`'s (read, `git diff --stat`). A registry image of a `claude/release-v0` commit holding `9d1c98fe4`
was the other way; no row pushes to that branch, so the sitting would wait on a merge nobody is scheduled to make. The
host cannot build (`docs/design/lab-host.md`), so it loads the image and runs it under docker, as `lab/host/deploy.sh`
runs the registry's. One `docker run` does what
`docs/phone-rows/run-env.sh`'s `serve` does on the laptop: the host's network, the loss and path row variables, `--port 4434
--congestion bbr`, and the same seccomp profile and limits; its entrypoint (`deploy/server-start.sh`) mints a hash-pinned
certificate and writes the transport file. On the host, `$LAB_NAME` and `$LAB_SRC` as `deploy.sh` has them:

```bash
# first, from the laptop: scp $OUT/builds/server-dev-image-<arch>/* "$LAB_SSH:sitting/" (<arch> the host's, by uname -m)
img=wt-pacs-server:0e3174c896317c770c3e8779ad699c26646902d0-dev
mkdir -p ~/sitting && (cd ~/sitting && sha256sum -c SHA256SUMS) && gunzip -c ~/sitting/wt-pacs-server-dev-<arch>.tar.gz | docker load
docker image inspect -f '{{.Id}}' $img   # equals build.txt's image id
git -C "$LAB_SRC" fetch -q origin claude/lab-tools
git -C "$LAB_SRC" show 0e3174c896317c770c3e8779ad699c26646902d0:deploy/seccomp-uring.json > ~/sitting/seccomp-uring.json
studies=$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/studies"}}{{.Source}}{{end}}{{end}}' wt-pacs-server-1)
ls "$studies"/usb_cine.sbnd "$studies"/dbts_a1.sbnd
up() {  # up <series> [--raw-quic]
  docker run -d --name srv-4434 --network host --security-opt seccomp=$HOME/sitting/seccomp-uring.json \
    --ulimit memlock=8388608:8388608 --ulimit nofile=65535:65535 -e SERIES="$1" -e WT_URL="https://$LAB_NAME:4434/" \
    -e WTPACS_LOSS_TRACE=/run/wt-pacs/loss.jsonl -e WTPACS_PATH_TELEMETRY=1 -e WTPACS_PATH_TELEMETRY_MS=250 \
    -e WTPACS_PATH_TELEMETRY_PATH=/run/wt-pacs/path.jsonl -v "$studies:/studies:ro" $img --port 4434 --congestion bbr "${@:2}"
  until docker exec srv-4434 test -s /run/wt-pacs/dev-transport.json; do sleep 1; done
  docker exec srv-4434 cat /run/wt-pacs/dev-transport.json > ~/sitting/transport.json
}
down() {  # down <step>: the rows out of the container, then it goes
  docker stop srv-4434 && docker cp srv-4434:/run/wt-pacs/. ~/sitting/step$1/ &&
    docker logs srv-4434 > ~/sitting/step$1/server.log 2>&1 && docker rm srv-4434
}
```

**Where the rows land and how they leave.** The loss and path rows are written inside the container, in `/run/wt-pacs`
(owned by the image's user, so nothing on the host is chowned); `down` copies them with the server's log and transport
file to `~/sitting/step<N>/` on the host before removing the container. At the cut, from the laptop, `scp -r
"$LAB_SSH:sitting/step*" $OUT/server/` (`$LAB_SSH` the operator's ssh destination, set only in the local shell), the
files' `sha256sum` compared on both ends, then `rm -r ~/sitting` on the host. The path rows' `remote` addresses are
replaced by labels before any row is committed (step 8). A missing `.sbnd` in `$studies` is copied from the laptop's
`demo-series/` (the file `serve` mounts) into `~/sitting/studies/` with the other one, and `studies` set to that directory.

Each start mints a new certificate, so each swap writes a new `~/sitting/transport.json`: the page server (G1) is
restarted with it, and it is copied to the laptop as `$OUT/transport.json` before the cell's first try. In order:

1. The deploy taken down for the hold (§7: the server alone on the host): `docker ps --filter
   label=com.docker.compose.project=wt-pacs --format '{{.Names}} {{.Image}} {{.Status}}' > ~/sitting/deploy-before.txt`, then
   `docker stop $(docker ps -q --filter label=com.docker.compose.project=wt-pacs)`. Its containers are kept, stopped, as they were.
2. Step 1: `up usb_cine`. No `--websocket`, so TCP 4434 stays free for the page (G1).
3. Step 2: `down 1; up dbts_a1`. If `dbts_a1.sbnd` cannot be had, `up usb_cine` and measurement 4 is scoped to frames of at
   most 262 144 B (§7's own rule).
4. Step 3: `down 2; up dbts_a1 --raw-quic`. The transport file's `cert_sha256` is the harness's `--cert-sha256`.
5. At the cut: `down 3`; W3's `serve.py` on 4434 (below); then `docker start $(docker ps -aq --filter
   label=com.docker.compose.project=wt-pacs)` puts back the containers stopped at 1, and `docker ps` is compared with
   `~/sitting/deploy-before.txt`.

Each start and stop is logged with its UTC time beside the rows. The `docker stop` and `docker start` of the compose
project's containers by its label are *theory*, not tried on the host: Docker's `unless-stopped` keeps a stopped container
stopped until started. Step 9, if it runs, takes its own hold and stops the deploy the same way for `h3.sh` (which refuses
a taken 4434).

**Serving the lab page from the host's own HTTPS origin (G1).** §7 asks for the page and its transport file from the lab
host's HTTPS origin, not over `adb reverse` (which crosses USB, so measurement 2 would read the fixture). Decided: the tree
of P1 checked out on the host, clean (`git status --porcelain` empty, its hash written beside the rows), served on **TCP
4434** (a port the host already serves, free while the transport server runs without `--websocket`) with the host's
public-authority certificate, the one its deploy uses (`$LAB` resolves to the host, so Chrome trusts it with no flag). The
server's own transport file, `~/sitting/transport.json` (above: `wt_url` `https://$LAB:4434/` and the certificate's
`cert_sha256`), is outside `client/` and passed as `--transport`. `dev-server.py` has no TLS option, so this needs either a `--cert/--key` on it (the probe's `serve.py`
has the same ten lines) or a terminator; until one is reviewed P2 is open, and §7's own fallback applies.

**The probe's `serve.py` under a trusted name.** Step 6's typed URL (W3) needs a name the phone trusts and a port the
host already serves; 8460 is not one, and 4434 is free only between `down 3` and the deploy's restart. Decided: W3 runs
at the cut, in that gap: `python3 lab/devices/app-shell-probe/serve.py --bind 0.0.0.0 --port 4434 --cert <the deploy's
fullchain> --key <its key>` on the host (the probe's tree, `349dd3fed`), `https://$LAB:4434/dip/index.html` typed into
*App shell probe* → "Page from this URL" (one load, about a minute), then `serve.py` stopped. The probe APKs are therefore
installed at the cut. W3 asks isolation, not timing, so the network it rides on does not enter it (theory).

## Phone settings: saved, then restored

At step 0, into `$OUT/settings-before.txt`:
```bash
for k in mobile_data_always_on stay_on_while_plugged_in wifi_on mobile_data; do
  echo "$k=$($ADB shell settings get global $k | tr -d '\r')"; done > $OUT/settings-before.txt
$ADB shell dumpsys battery | grep -E 'level|temperature' >> $OUT/settings-before.txt
```
Then `$ADB shell settings put global stay_on_while_plugged_in 7` and read it back (`next-round.md`'s way; a `put` that
does not read back stops step 0). Restored at the cut and at step 8: `mobile_data_always_on` and `stay_on_while_plugged_in` put back as read, `settings delete global
<k>` where it read `null`, each read back. `wifi_on` and `mobile_data` record the radios' state and are not put: the radios
are restored by command, `$ADB shell svc wifi enable|disable` and `$ADB shell svc data enable|disable` as each key read at
step 0, and the two keys then read back against `settings-before.txt` (*theory*, not tried). `switches.py` writes `mobile_data_always_on` but never puts it back (its
code at `5b917b0dc`); `phone.py` puts it back on every exit; the sheet's restore covers both.

**Battery temperature at each cell's start**: `$ADB shell dumpsys battery | grep temperature` (tenths of °C), appended
with the UTC time and the step to `$OUT/battery.txt`. Over 40.0 °C at a cell's start: wait, the phone on the charger and
the screen on, until under 38.0 °C, re-read every 30 s and logged (the decode protocol's rule, applied to every cell
here). `viewer_cells.py` applies it per pair itself; `switches.py` and `phone.py` record none per try (G4).

## The steps

### 0. Checks (stop rule: any failure stops the cells it names, per the precondition table)
1. Phone on USB and on the charger, Chrome open once with no other tab, Wi-Fi on, mobile data on, nothing else running.
2. Settings saved (above); battery logged.
3. Builds fetched and `sha256sum -c` passes (P5).
4. Host: `host.py hold PHONE-SITTING`; the deploy taken down (§The lab host, 1); `up usb_cine`; the page tree's
   hash and clean status written to `$OUT/page-build.txt` (P1); `curl -sI https://$LAB:4434/wt/dev-transport.json` from the
   laptop returns 200 and the file equals `--transport` (P2; the driver also checks it).
5. §7's setup checks C1–C9 (`network-change.md` §7), each with the stop it names there, by the lines below. `$SW` stands
   for step 1's command up to `--adb "$ADB"`, without its `--out` and its `--net-log`; each check gives its own of both
   under `$OUT/checks/`, so a check's rows, net rows included, are not counted.
   The drivers start their own `phone_net.py` (`switches.py --net-log`, `phone.py`'s `DIR/phone-net.jsonl`); none is
   started by hand for steps 1–3.
   * C1: `python3 lab/devices/phone_net.py --out $OUT/checks/c1-net.jsonl --adb "$ADB"` running, no page open; `$ADB shell
     svc wifi disable`, 20 s, `$ADB shell svc wifi enable`, 20 s; stopped. `grep -c 'Switching to new default network for:'`
     on its rows is at least 2, and its `ip monitor` rows show the Wi-Fi address removed and added.
   * C2: `$SW --out $OUT/checks/c2.jsonl --net-log $OUT/checks/c2-net.jsonl --arm O= --order O` (the driver's default switches, off at 8 s, on at 20 s,
     `switches.py` line 339): its rows hold a `change` whose `type` differs from the one before within 5 s of each OS line.
   * C3: on the host, `sha256sum client/dev-transport.json` in the page tree before the page server starts and after step 2;
     the two equal. The page loads and dials from `https://$LAB:4434` (item 4 and C7).
   * C4: `curl -s localhost:9222/json/list` (the driver's forward) lists no tab before step 1 and after each cell; the driver
     refuses a stale tab at its start (`switches.py` line 270) and takes only its own tab by nonce (line 173).
   * C5: `$SW --out $OUT/checks/c5-wifi.jsonl --net-log $OUT/checks/c5-wifi-net.jsonl --arm O= --order O --switch wifi-on@1`;
     `$ADB shell svc wifi disable`; `$SW --out $OUT/checks/c5-mobile.jsonl --net-log $OUT/checks/c5-mobile-net.jsonl --arm O=
     --order O --switch wifi-off@1`; `$ADB shell svc wifi enable`. On the
     host, `docker exec srv-4434 cat /run/wt-pacs/path.jsonl | jq -r .remote | sort -u | wc -l` is at least 2 (no address leaves the host).
   * C6: the first and last `clock` rows of each cell's net log (`grep clock <net log> | sed -n '1p;$p'`): phone minus host
     within 2 s, spread under 0.1 s.
   * C7: before step 1, `$SW --out $OUT/checks/c7-reading.jsonl --net-log $OUT/checks/c7-net.jsonl --arm O= --order O --pace
     937 --switch wifi-on@1` (a no-op switch: Wi-Fi is on; with no `--switch` the driver switches at 8 s and 20 s); every
     frame arrives. `--pace 937` because `$SW` carries none and the driver's default is 0, a fill (`switches.py` line 316):
     the warm-up asks as the cell does. Step 2's warm-up is its own C7.
   * C8: step 2's warm-up.
   * C9: `$ADB shell svc data disable`, then `$SW --out $OUT/checks/c9.jsonl --net-log $OUT/checks/c9-net.jsonl --arm A=follow=always --order A --switch
     wifi-off@8 --switch wifi-on@20`, then `$ADB shell svc data enable`: its `fetch` row after the switch ends in
     `fetch-failed`, not `fetch-done`.

   These lines are the sheet's reading of §7's interventions (*theory*, not tried).

### 1. The reading cell, measurements 1–3 (build P1; server `usb_cine`)
```bash
python3 lab/session-survival/switches.py --base https://$LAB:4434 --transport $OUT/transport.json \
  --out $OUT/reading.jsonl --net-log $OUT/phone-net.jsonl --mobile-data-always-on 0 --adb "$ADB" \
  --arm O= --arm R=change=redial --arm F=follow=failure --arm A=follow=always --arm C=change=recycle \
  --order 'O,R,C,F,A;A,F,C,R,O;R,F,O,A,C;C,A,O,F,R;F,A,R,C,O;O,C,R,A,F;A,C,F,O,R;R,O,F,C,A;C,O,A,R,F;F,R,A,O,C' \
  --seed 20261221 --pace 937 --fill 64 --settle 30 --switch wifi-off@8 --switch wifi-on@20
```
The order is §7's Williams square, transcribed from `network-change.md` §7 at `5b917b0dc`: the local session compares it
with the file once before the run and runs the file's if they differ. `--settle 30` is given because the driver's default
is 20. **Three-arm form** (P2 missing, or C3 or C9 failed): arms O, R, C; `--order 'O,R,C;C,R,O;R,C,O;O,C,R;C,O,R;R,O,C;O,R,C;C,R,O;R,C,O;O,C,R;C,O,R;R,O,C'`.
**Void and rerun** (*stated*, §7): a void try is run once more just before its arm's slot in the next round,
`switches.py ... --order <arm> --offsets <its o_r>` (the void list, not the row's `round`, pairs it: the fix review's n3);
three voids in one arm stop the cell.

### 2. The fill, measurement 4 (build P1; server `dbts_a1`)
Warm-up, not counted, gives W: the same command with `--arm off= --order off --fill 56 --pace 0 --switch wifi-on@1`
(a no-op switch: Wi-Fi is on) into `$OUT/fill-warmup.jsonl`; W = its fill's duration. C8: W < 2 s, measurement 4 does
not run. Then:
```bash
python3 lab/session-survival/switches.py --base https://$LAB:4434 --transport $OUT/transport.json \
  --out $OUT/fill.jsonl --net-log $OUT/phone-net.jsonl --mobile-data-always-on 0 --adb "$ADB" \
  --arm off= --arm redial=change=redial \
  --order 'off,redial;redial,off;off,redial;redial,off;off,redial;redial,off;off,redial;redial,off;off,redial;redial,off' \
  --pace 0 --fill 56 --settle 30 --switch wifi-off@<0.4·W, s> --switch wifi-on@20
```
`--fill 56` is `dbts_a1`'s frame count (README), 64 on the `usb_cine` fallback (`--fill 0` would mean the page's 80).
The driver switches Wi-Fi on at a fixed 20 s even after the fill is done and marks it `after_done`; that is the protocol's
"on after the fill is done" read at its later end. A try whose fill ended before the switch is void (§7).

### 3. Native reconnect against migration (switch client `79c3b84b…`; server with `--raw-quic`, `dbts_a1`)
```bash
$ADB push $OUT/builds/switch-client-aarch64/switch-client /data/local/tmp/switch-client
$ADB shell chmod 755 /data/local/tmp/switch-client
python3 lab/switch-client/phone.py --out $OUT/native --url https://$LAB:4434/ --cert-sha256 <cert_sha256 of $OUT/transport.json> \
  --seed 20261222 --pace-frames 0-35 --fill-frames 0-55 --adb "$ADB" --rounds 12
```
Run from `claude/native-switch-harness` `33756f7cc` (the binary's commit). Seed 20261222 is fixed here, before any run.
`--fill-frames 0-55` because `dbts_a1` has 56 frames (§5.3's example's `0-63` presumes 64). 192 cycles in 48 rounds; the
harness skips (not reruns) a cycle whose Wi-Fi did not return within 60 s, reruns once a fill that did not straddle the
switch, and restores the setting and Wi-Fi on any exit (*stated*, §5.3 and the README). The `svc` the client spawns at
the switch is not in its `cpu` rows and competes for the phone's CPU in the switch's second (the harness review's n1): a
reading of the switch's second names it. I5–I8 have no mode in `phone.py` (G5).

### The cut
`down 3` and the server rows copied off the host (§The lab host); the probe APKs installed (step 6's first line); W3 served and
loaded (above); `serve.py` stopped; the deploy's containers started again; `host.py free PHONE-SITTING "<cells run>"`; settings restored and read back; `$ADB shell rm /data/local/tmp/switch-client`.
Resuming later starts at step 0's items 1–3, then step 4.

### 4. The viewer cells on both hosts (`claude/phone-viewer-driver` `a684cfa5a`)
Wi-Fi off by hand. Then:
```bash
python3 lab/phone/viewer_cells.py --origin lab=https://$LAB --origin second=https://$SECOND \
  --out $OUT/viewer.jsonl --cells T,D,J --pairs 6 --series dbts_b1 --most-mb 4500 --adb "$ADB"
python3 lab/phone/viewer_cells.py --read $OUT/viewer.jsonl
```
`--most-mb 4500`: six pairs on two hosts is about 4 GB from the round's own per-pair sizes (derived; the driver's default
2000 would stop it near half); the budget undercounts page loads and failed opens (its README), so the SIM's allowance
needs a margin over 4.5 GB. Stops: 4 failed opens in a row, the budget, the battery pause; rerun with the same `--out`
opens only what has no passing row.

### 5. Decode and memory (only if P2 and P3; `claude/phone-decode-memory` at the commit its fix review passes)
The protocol's own commands and counts, as written (`docs/client/evidence/exact-decode-and-frame-memory-on-a-phone.md`
§3–§4): cell E 4 pairs, cell M 6 pairs, two warm-ups; `--pairs` is one value per run, so E and M are two invocations
(E with `--pairs 4`, then M with `--pairs 6`, each by the cell name its driver uses at that commit). No `--seed`: the
protocol draws its seed at the start and writes it in the rows' first line. The T1 loss mix has no cell: it is read
from the dev server's loss rows of steps 1–3.

### 6. The app-shell probe (APKs above)
**For the next sitting (2026-12-23, PROBE-LOOPBACK-FIX):** the probe APKs are those of `claude/probe-loopback-fix` `c369e52a9`, CI run 51259735160 (workflow
`android-probe-loopback-fix.yml`, artifact `probe-loopback-fix`, `apks/`; JDK 17.0.21.1, Gradle 8.14.3, `platforms;android-37.0`):
`app-cleartextAllowed-debug.apk` `bd0c21ee6d497b95bafa110d031783abe2dde10b256d1e81ddddd3955684da94`,
`app-cleartextDefault-debug.apk` `8fd93eb642e27f000433a510dec8556e9c3a46efbb56f8c728373b59bce77364`. The echo listens on `127.0.0.1`
(the first sitting's listened on `::1`), and the buttons sit below the app's name, not under a title bar: press them by touch. These replace the table's two probe rows.
`$ADB uninstall net.wtpacs.appshellprobe; $ADB uninstall net.wtpacs.appshellprobe.cleartextdefault` (no error if absent),
then `$ADB install -r` each APK (done at the cut, for W3). In *App shell probe*, one load per launch, the app relaunched between: "App page, the
client's headers" (I4), "+ Document-Isolation-Policy" (I1), "+ Document-Isolation-Policy, empty allowlist" (I3); in
*App shell probe, cleartext default*: "+ Document-Isolation-Policy" (W2). Each ends with `done`; a load without `done` is
loaded once more, then recorded as failed. W3 ran at the cut.

### 7. The local links, timed
**For the next sitting (2026-12-23):** the APKs of step 6's note. It repeats W1, W2, W1t and the timed WebSocket beside one other link. Before
any timed visit the page opens the WebSocket once; if it cannot, a red line at the top says so within 20 s and the run leaves it out: stop there and record the line.
Phone on the charger, screen on, nothing else in front: *App shell probe* → "Local links, timed (about 25 min)", no
query parameters. Then:
```bash
$ADB pull /sdcard/Android/data/net.wtpacs.appshellprobe/files/rows/ $OUT/rows-cleartext-allowed/
$ADB pull /sdcard/Android/data/net.wtpacs.appshellprobe.cleartextdefault/files/rows/ $OUT/rows-cleartext-default/
```
Verdict rule: the restated one (`docs/queue/LOCAL-LINK-PROBE.md` on this branch, 2026-12-21 22:40 UTC).

### 8. Restore
Both probe apps uninstalled (their rows already pulled; uninstalling deletes their data); settings put back and read back;
Wi-Fi as saved; `adb forward --remove-all`; the battery logged; the rows committed by a session, never a host name,
address or serial in them (the drivers name hosts by `--origin` name only).

### 9. HTTP/3 fetch across a switch (only on the owner's word, P4)
As `h3-fetch.md` §The rule for the phone's cells with S and `lab/session-survival/README.md` write it (`handover.py run
--arms fetch`, blocks W S S W, `h3.sh phone <seconds> 1 <series>` swapped onto 4434 under a new hold). *Theory*
(`h3-fetch.md`): with stock nginx it reads `died` at every switch, Chromium's client issuing no connection ID for a new
path.

## Gaps: closed here, or named

* **G1 — the lab page's HTTPS origin.** Not closed: `dev-server.py` serves HTTP only. The route is decided (TCP 4434, the
  host's certificate); the code is a reviewed `--cert/--key` on `dev-server.py`, outside this row. Without it §7 runs its
  three-arm form and the fill and decode cells do not run.
* **I2 — no load answers it.** Named, not closed: the probe has no button serving the allowlisted page without the
  isolation header; a fourth button is a probe change, outside this row. The sitting reports I2 as not asked.
* **M2 — not probed.** Named: the links' `sharedBuffer` copies into a buffer posted once and has no ring, so it cannot show
  the app's later writes seen without a message. The row's feature flag (`WEB_MESSAGE_SHARED_ARRAY_BUFFER` offered or not)
  is recorded and reported; the claim stays open.
* **W1r — needs a net log outside the probe.** Named: the read sizes are the network service's and reach neither the page
  nor the app. No net log is taken in this sitting; W1r stays unanswered.
* **G4 — battery temperature per try.** §7 wants it at each try's start; `switches.py` records none. The sheet logs it at
  each cell's start only, and says so beside the rows.
* **G5 — native interventions I5–I8.** §5.3 counts timed rounds only after I5–I8 pass; `phone.py` has no mode for them.
  The rounds run and are kept; their verdict waits on I5–I8 and is written provisional until then.
* **The switch client's `chmod`** is not in its README; added at step 3.
* **`mobile_data_always_on` restore** is not in `switches.py`; the sheet's restore covers it.

## For the owner, in five lines

1. Time: about 8 hours with the phone on USB and the charger, in two halves of about 5 h and typically 3 h (up to about 7.5 h if the viewer pages load slowly); the break between them may be a night.
2. Mobile data: about 11–13 GB (derived: the native switches 4.8–6.5 GB, the viewer cells 4.2–4.5, the fill and decode cells about 1.7, the browser switches 0.2); with less, the native rounds are halved first (to about 8–10 GB in all), then the viewer cells finish on a later allowance; the phone switches between Wi-Fi and mobile hundreds of times in the first half and stays on mobile in the second.
3. Installed, then removed at the end: the two probe test apps and one test program in the phone's temporary folder; nothing from a store.
4. Cleared: the viewer sites' saved data in Chrome before each open, and the two test apps' data when they are removed; nothing else of yours.
5. Changed and put back: the "mobile data always active" and "stay awake while charging" settings, and Wi-Fi; the sitting waits on two code reviews and one fix (the page's secure serving) before its first half can run in full.
