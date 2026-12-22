# The phone sitting: one run sheet

Written 2026-12-22 by PHONE-SITTING-PLAN from the protocols as they stand on their branches; nothing here was run on a phone.
A local session follows it top to bottom. Every choice is made below; where a precondition is missing, the sheet says which
step is skipped and what the protocol already says happens then. Labels: *stated* (the protocol's own words, cited),
*derived* (computed here from what is stated), *theory*.

Placeholders, set only in the local shell, never written to the repository: `$LAB` the lab host's DNS name, `$SECOND` the
second viewer host's, `$ADB` = `adb -s <serial>`, `$OUT` a fresh directory outside the repository.

## Preconditions (each checked at step 0; a missing one skips what it names)

| # | what | status 2026-12-22 03:30 UTC | if missing at the sitting |
| --- | --- | --- | --- |
| P1 | The page's build: `claude/lab-tools` `0e3174c89` with PR 614 (`5b917b0dc`) and PR 602 (`ecd39bce5`) merged, nothing else (`network-change.md` §7 *The page's build*) | not merged; both reviews passed; the two merges are textually clean (`git merge-tree`, checked here) | reading cell and fill do not run |
| P2 | An HTTPS origin on the lab host for the lab page and its transport file: `server/dev-server.py` serves HTTP only (no TLS option at `0e3174c89`) | **open: a gap, named below (G1)** | §7's own rule: measurement 2 does not run, said; the reading cell runs its three-arm form (O, R, C, 12 rounds); the fill does not run; the decode and memory cells do not run |
| P3 | PHONE-DECODE-MEMORY-PROTOCOL-FIX-REVIEW done | fix pushed (`fc0254a88`), review not yet run | decode and memory cells do not run |
| P4 | The owner's decision on HTTP/3 fetch, after EMULATOR-SWITCH-ORDER | not taken; that row has not run | step 9 does not run |
| P5 | The builds below match their checksums on the laptop | — | the cell that uses the build does not run |

## Builds (CI, `claude/phone-sitting-builds` `301c21848`, workflow `phone-sitting-builds.yml`, run 50958338669, both jobs green)

| artifact | from | toolchain | SHA-256 |
| --- | --- | --- | --- |
| `probe-apks/app-cleartextAllowed-debug.apk` | `claude/app-shell-probe` `349dd3fed3900af025013217a9c58ff3f943e495` | JDK 17.0.21.1, Gradle 8.14.3, `platforms;android-37.0` | `f12e6ff68c96832f6759fd71009ac78ef2f82743b0b261eca543da87eaf4ed1d` |
| `probe-apks/app-cleartextDefault-debug.apk` | the same | the same | `a010273fa7d083b02a710f3a32d45cf0fd39b50083ce5728157deed58e84c028` |
| `switch-client-aarch64/switch-client` | `claude/native-switch-harness` `33756f7ccc0bce1d690518cf63afd43d29e3d6ac` | rustc 1.97.0, `ndk;27.2.12479018` (r27c), `aarch64-linux-android`, API 24 clang | `79c3b84b069c1aa07af396444056f29b8bb5d39dd63e0509cc5f35b9b2c5ad6b` |

Fetch: `gh run download 50958338669 -R dary-dc/wt-pacs -D $OUT/builds`, then `sha256sum -c SHA256SUMS` in each directory.
The artifacts expire 90 days after the run (GitHub's default); a rebuild is a push to the branch, and new checksums are
new builds. The APKs are debug builds signed with the runner's throwaway key: any copy of the probe already on the phone
is uninstalled first (Android refuses an update signed by another key: *theory*, not tried).

## Order, and why

| step | cell | phone network | host's UDP 4434 | time (derived unless cited) |
| --- | --- | --- | --- | --- |
| 0 | checks | Wi-Fi on, mobile on | taken (HOST-LOCK) | 20 min |
| 1 | browser switch, measurements 1–3 (reading cell) | switched by the driver | telemetry server, `usb_cine` | 80 min (50 tries × ~95 s); 57 min in the three-arm form |
| 2 | the fill, measurement 4 | switched by the driver | telemetry server, `dbts_a1` | 25 min (warm-up + 20 tries; the queue's "about 20") |
| 3 | native reconnect against migration (`native-migration.md` §5.3) | switched by the harness | the same server, `--raw-quic` added | about 3 h (*stated*, §5.3, theory) |
| — | **the one cut point** | | freed, the deploy put back | |
| 4 | the viewer cells on both hosts | **Wi-Fi off from here to step 7** | the deploy's own | up to 95 min (88 opens, 240 s cap each) |
| 5 | decode and memory (if P2, P3) | Wi-Fi off | — | 45 min (*stated*, the protocol §4) |
| 6 | the app-shell probe (I1, I3, I4, W2, W3) | Wi-Fi off | — | 10 min |
| 7 | the local links, timed | Wi-Fi off | — | 25 min (*stated*, probe README) |
| 8 | restore | as saved | — | 10 min |
| 9 | HTTP/3 fetch across a switch (if P4) | switched | nginx via `h3.sh`, under a new hold | not stated anywhere |

About 5 h for steps 0–3 and 3 h for 4–8 (derived), before reruns.

Why this order:
* **Checks first**: a failed check stops a cell before it has spent the phone's battery or the mobile data.
* **The browser cells before the native arms**: the native harness flips `mobile_data_always_on` per condition; §7 needs it
  0, written and read back by its driver, and its rows are the decision the sitting exists for. Run first, nothing before
  them has touched the setting.
* **The fill straight after the reading cell**: the same build, driver, page and server image; only the series changes.
* **The native arms last on 4434**: the same telemetry image with `--raw-quic` (a run-time flag of the product server at
  `0e3174c89`, `server/src/transport/server.rs:63-65`) serves them and writes the path rows §5.3 asks for, so the host
  changes one flag, not the server (derived). Their harness restores the setting and Wi-Fi on every exit (`phone.py`).
* **The cut after step 3**: everything before it needs the host's 4434 and the lock, the switch drivers and Wi-Fi; nothing
  after it does. At that point the lock is freed, the deploy is back, the phone's settings are restored, and both halves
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
first and last try of a cell (§7). In order:

1. Record the deploy's commit and mode; then `lab/host/deploy.sh <that commit> host` (a non-pair deploy removes the exact
   server from 4434, `deploy.sh` line 40), so 4434 is free. The deployed viewer keeps 4433.
2. Step 1: `serve 4434 bbr usb_cine` from `docs/phone-rows/run-env.sh` (the telemetry image, `--network host`, path and
   loss rows into `$RUN/srv-4434`). No `--websocket`, so TCP 4434 stays free for the page (G1).
3. Step 2: `stop srv-4434`, `serve 4434 bbr dbts_a1`. If the image's `demo-series` has no `dbts_a1`, keep `usb_cine` and
   scope measurement 4 to frames of at most 262 144 B (§7's own rule).
4. Step 3: `stop srv-4434`, then the same `serve` line with `--raw-quic` appended to the server's arguments (one edit to
   the `podman run` line's tail, `--port 4434 --congestion bbr --raw-quic`), series `dbts_a1`. Its banner's
   `cert_sha256=` is the harness's `--cert-sha256`.
5. At the cut: `stop srv-4434`; `lab/host/deploy.sh <recorded commit> <recorded mode ...>` puts the pair back on 4434.

Each start and stop is logged with its UTC time beside the rows. Step 9, if it runs, takes its own hold and swaps the
deploy off 4434 the same way for `h3.sh` (which refuses a taken 4434).

**Serving the lab page from the host's own HTTPS origin (G1).** §7 asks for the page and its transport file from the lab
host's HTTPS origin, not over `adb reverse` (which crosses USB, so measurement 2 would read the fixture). Decided: the tree
of P1 checked out on the host, clean (`git status --porcelain` empty, its hash written beside the rows), served on **TCP
4434** (open in the host's firewall, free while the transport server runs without `--websocket`) with the host's
public-authority certificate, the one its deploy uses (`$LAB` resolves to the host, so Chrome trusts it with no flag). The
transport file `{"wt_url":"https://$LAB:4434/","cert_sha256":"<banner's>"}` is written outside `client/` and passed as
`--transport`. `dev-server.py` has no TLS option, so this needs either a `--cert/--key` on it (the probe's `serve.py`
has the same ten lines) or a terminator; until one is reviewed P2 is open, and §7's own fallback applies.

**The probe's `serve.py` under a trusted name.** Step 6's typed URL (W3) needs a name the phone trusts and a port the
host's firewall opens; 8460 is not open, and 4434 is free only between `stop srv-4434` and the redeploy. Decided: W3 runs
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
does not read back stops step 0). Restored at the cut and at step 8: each key put back as read, `settings delete global
<k>` where it read `null`, each read back. `switches.py` writes `mobile_data_always_on` but never puts it back (its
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
4. Host: `host.py hold PHONE-SITTING`; the deploy recorded and moved off 4434; `serve 4434 bbr usb_cine`; the page tree's
   hash and clean status written to `$OUT/page-build.txt` (P1); `curl -sI https://$LAB:4434/wt/dev-transport.json` from the
   laptop returns 200 and the file equals `--transport` (P2; the driver also checks it).
5. §7's setup checks C1–C9 (`network-change.md` §7), each with the stop it names there. C9 is the operator's: mobile data
   and Wi-Fi turned off by hand once, the logcat line seen.
6. `python3 lab/devices/phone_net.py` left running into `$OUT/phone-net.jsonl` for steps 1–3 (both drivers take
   `--net-log`/run it themselves; one copy only).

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
python3 lab/switch-client/phone.py --out $OUT/native --url https://$LAB:4434/ --cert-sha256 <banner's> \
  --seed 20261222 --pace-frames 0-35 --fill-frames 0-55 --adb "$ADB" --rounds 12
```
Run from `claude/native-switch-harness` `33756f7cc` (the binary's commit). Seed 20261222 is fixed here, before any run.
`--fill-frames 0-55` because `dbts_a1` has 56 frames (§5.3's example's `0-63` presumes 64). 192 cycles in 48 rounds; the
harness skips (not reruns) a cycle whose Wi-Fi did not return within 60 s, reruns once a fill that did not straddle the
switch, and restores the setting and Wi-Fi on any exit (*stated*, §5.3 and the README). The `svc` the client spawns at
the switch is not in its `cpu` rows and competes for the phone's CPU in the switch's second (the harness review's n1): a
reading of the switch's second names it. I5–I8 have no mode in `phone.py` (G5).

### The cut
`stop srv-4434`; the probe APKs installed (step 6's first line); W3 served and loaded (above); `serve.py` stopped; the deploy put back on 4434;
`host.py free PHONE-SITTING "<cells run>"`; settings restored and read back; `$ADB shell rm /data/local/tmp/switch-client`.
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
(E with `--pairs 4`, then M with `--pairs 6`, each by the cell name its driver uses at that commit, both with
`--seed 20261222`). The T1 loss mix has no cell: it is read
from the telemetry server's loss rows of steps 1–3.

### 6. The app-shell probe (APKs above)
`$ADB uninstall net.wtpacs.appshellprobe; $ADB uninstall net.wtpacs.appshellprobe.cleartextdefault` (no error if absent),
then `$ADB install -r` each APK (done at the cut, for W3). In *App shell probe*, one load per launch, the app relaunched between: "App page, the
client's headers" (I4), "+ Document-Isolation-Policy" (I1), "+ Document-Isolation-Policy, empty allowlist" (I3); in
*App shell probe, cleartext default*: "+ Document-Isolation-Policy" (W2). Each ends with `done`; a load without `done` is
loaded once more, then recorded as failed. W3 ran at the cut.

### 7. The local links, timed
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

1. Time: about 8 hours with the phone on USB and the charger, in two halves of about 5 h and 3 h; the break between them may be a night.
2. Mobile data: about 7 GB at most (derived: the viewer cells about 4.5 GB, the fill and decode cells about 2 GB, the switches the rest); the phone switches between Wi-Fi and mobile hundreds of times in the first half and stays on mobile in the second.
3. Installed, then removed at the end: the two probe test apps and one test program in the phone's temporary folder; nothing from a store.
4. Cleared: the viewer sites' saved data in Chrome before each open, and the two test apps' data when they are removed; nothing else of yours.
5. Changed and put back: the "mobile data always active" and "stay awake while charging" settings, and Wi-Fi; the sitting waits on two code reviews and one fix (the page's secure serving) before its first half can run in full.
