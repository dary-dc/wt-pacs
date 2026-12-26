# The phone in short sittings

Written 2026-12-22 by PHONE-SHORT-SITTING, from the one-sitting run sheet `docs/queue/PHONE-SITTING-PLAN/page.md` (ledger
`0b47cdb92`, cited below as *the run sheet*) and the owner's word of 2026-12-22, corrected 14:40: no artificial limit on time,
several short sittings, **at most 25 GB of mobile data for everything**, page loads and reruns counted. **Nothing here was run
on a phone.** Labels: *source* (quoted verbatim, pinned), *measured* (a row, named), *derived* (arithmetic on those), *theory*.
This page is the pre-registration of sitting 1's viewer cell (§Sitting 1): pushed before any of its rows, its commit cited
by the rows.

Placeholders, set only in the local shell, never written to the repository: `$LAB` the lab host's DNS name, `$SECOND` the
second viewer host's, `$LAB_SSH` the ssh destination of the lab host, `$ADB` = `adb -s <serial>`, `$OUT` a fresh directory
outside the repository, one per sitting.

## The sittings

| sitting | minutes (derived) | mobile GB (derived, upper) | what it decides |
| --- | --- | --- | --- |
| 1. Checks; the product's viewer across Wi-Fi lost and back, *nearby* against *on demand*; the app-shell probe and the local links | 90 | 0.6 | whether a reader on the default preset sees a network switch at reading pace, and what *on demand* pays for it; whether the phone keeps mobile up beside Wi-Fi (which every later switch cell's reading rests on); the app shell's isolation and local links (as the run sheet) |
| 2. The browser's switch, measurements 1–3 (`network-change.md` §7, the reading cell) | 105 | 0.3 | the page's re-dial policy at a switch: which of `change=redial`, `change=recycle`, `follow=failure`, `follow=always` the product takes |
| 3. Native reconnect against migration, cut to its deciding conditions | 95 | 2.4 | whether migration is worth building into a native client, or a native reconnect suffices; make-before-break at Wi-Fi's return |
| 4. The fill across a switch (measurement 4); decode and memory (cells E, M); the probe's typed URL (W3) | 100 | 1.8 | a fill's longest silence at a switch; which links bind the exact series on the wire and which on the phone's decode; whether the shared frame path is removed |
| 5. The viewer cells on both hosts (T, D, J) | 105 typical, up to 6 h | 5.0 | which delivery is the default on a mobile network; whether an ask during the fill needs its own lane there |
| 6. HTTP/3 fetch across a switch, only if HTTP3-SWITCH-EMULATED keeps it | 60 | 0.3 | whether HTTP/3's `fetch` survives a switch on a phone |
| C. The server's congestion controller, Wi-Fi then mobile (added 2026-12-22, §Sitting C; *replaced 2026-12-26* by the row below, not run, not in the total) | 90 | 3.5 | which controller the server ships as its default: `bbr`, `cubic-restart` or `bbr-bound` |
| C, *replaced 2026-12-26* by `../PHONE-SITTING-C.md`: `cubic-restart` alone, mobile then Wi-Fi | 60, at most 75 | 1.4 | the three facts of the phone's links (loss mix, rate falls, quiet-time delay noise) |
| **all seven** | **about 10.3 h** (*corrected 2026-12-26*: 10.8 − 1.5 + 1.0, D) | **11.8** (*corrected 2026-12-26*: 13.9 − 3.5 + 1.4, D) | |

**The 25 GB, derived.** *Corrected 2026-12-22 (PHONE-CONTROLLER-CELL):* with sitting C the seven sum to 13.9 GB; its
own rerun opens only what has no passing row, inside its `--most-mb`; with the reruns below, about 19.3 GB, under the 25.
*Corrected 2026-12-26 (PHONE-SITTING-C-RESTATED-FIX):* with C replaced the seven sum to 11.8 GB, with the reruns about
17.2 (D: 11.8 + 5.4).
As first written: the six sittings' upper ends sum to 10.4 GB. One rerun of each sitting but 5 adds 5.4 GB; sitting 5
reruns only what has no passing row, inside its own `--most-mb`. That is about 16 GB, 9 GB under the allowance, which also
holds STAND-IN-AUDIT's case 1 (`bbr` against `cubic-restart` on the phone, about 0.8 GB of mobile by its review's m1) if the
owner adds it. Each sitting's figure counts its page loads; the viewer cells' budget undercounts them (the driver's README),
hence 5.0 GB over its `--most-mb 4500`.

**Order.** Sitting 1 first, as the owner asked, and because its check of `mobile_data_always_on` and of the cellular
network's life after Wi-Fi returns is the premise of 2, 3, 4 and 6. Then the run sheet's order and its reasons (the run
sheet §Order, and why): the browser's switch before the native arms; decode and memory; the viewer cells; HTTP/3 last,
since Chromium marks a broken alternative service and carries it (the run sheet quotes it). The local links and the
probe moved into sitting 1: they need no host and no Wi-Fi state (the run sheet's step 6 and 7), and fill its time. The fill
(measurement 4) moved to sitting 4, beside the other cell that needs the lab page's HTTPS origin and `dbts_a1`.

**Sitting C** (added 2026-12-22) runs second, after sitting 1 and before 2, by importance (its section): it needs no
reading of sitting 1, holds the host as sitting 2 does, and its Wi-Fi half spends no mobile data.

**Each sitting is complete by itself**: its own checks, its own hold of the lab host if it needs one, freed at its end,
the deploy put back, the phone's settings restored. A sitting cut short keeps its rows and is rerun whole; sitting 5's
driver reruns only what has no passing row.

## What theory and the emulator already say, per cell

| cell | theory predicts | already shown off the phone | what result would change a decision | kept? |
| --- | --- | --- | --- | --- |
| Viewer, *nearby*, Wi-Fi lost and back | no wait: the frames held ahead at Wi-Fi off (at least 17 of `dbts_b1`, derived below) outlast the 12 s without Wi-Fi at 937 ms a step | nothing: no driver read the viewer across a switch until this row's cell S | a wait over 100 ms in more than 1 of 10 opens: the default reader sees switches, and KEEP-AHEAD-DEPTH and sitting 2 gain a real-switch case | yes, sitting 1 |
| Viewer, *on demand*, the same | a wait at Wi-Fi off of the browser's switch, 1.6–2.7 s on this phone (*measured*, the 2026-12-10 rows, `native-migration.md` §For the owner) | nothing | no wait over 1 000 ms in 9 of 10: the preset's text ("each step waits on the link") overstates its price at a switch | yes, sitting 1 |
| `mobile_data_always_on`, and the cellular network after Wi-Fi returns | read as the phone has it; AOSP's default is on: `ConnectivitySettingsManager.MOBILE_DATA_ALWAYS_ON, true /* defaultValue */`; with it off, the cellular network lingers then goes: `private static final int DEFAULT_LINGER_DELAY_MS = 30_000;` (*source*, `packages/modules/Connectivity` `service/src/com/android/server/ConnectivityService.java` at `2519a78731526d2eb20ae8812acdcab6ef7a09b6`) | the emulator with the setting at 0: the session died at Wi-Fi's return when the cellular network was torn down "at the end of its linger, about 30 s" (EMULATOR-DATA-OFF, PR 626, behaviour only) | the phone's own value, and the cellular network's end after Wi-Fi returns: §7's rows saw the mobile session die 5.4–5.5 s after Wi-Fi back, the emulator about 30 s; which holds sets when a return's death falls in every switch cell | yes, sitting 1's checks |
| Browser switch, event order at Wi-Fi lost (measurement 1's order clauses) | `change` before `closed` | `change` before `closed` in 20 of 20 switches each way; no `online` in 80 (EMULATOR-DATA-OFF, behaviour only) | the phone's order is confirmed by its own rows at no extra try; its **times** (S, the dial over R) are the phone's alone (the queue's *Behaviour or time*) | yes, sitting 2, as written |
| Browser switch, connect first at Wi-Fi's return (measurement 3) | the return's wait falls to the pre-switch median | 17 of 20 as pre-registered; 3 rounds dialled over cellular on a `change` still naming it (EMULATOR-DATA-OFF) | the phone's wait at the return, which the emulator cannot time | yes, sitting 2 |
| Native, all four arms × four conditions, 12 rounds (192 cycles) | migration ties or loses on pace; on the fill it gains the half-received frame, `ΔX̂`, less up to one R | C0 dies during a fill 78 of 80; no bound arm moved passively, 0 of 720 (NATIVE-SWITCH-EMULATED, PR 613, namespaces, no phone time) | only D1 against E-os, with mobile up, enters the decision rule (below) | cut to 72 cycles, sitting 3 |
| Fill, measurement 4 | the longest silence `S + D + 2.1R + X(F_partial)` | none on a phone | a silence over 3 s plus the dial while `S + D` stays under 3 s refutes it | yes, sitting 4 |
| Decode E (Q1) | the crossover goodput of `dbts_b1` places each link profile as wire- or decode-bound | the cloud's ratio only | outcome (a), (b) or (c) of the protocol §1 moves which profiles the transport rows can help | yes, as written (4 pairs) |
| Memory M (Q2) | shared lowers the renderer's peak | none on a phone | the protocol's rule removes the shared path unless it wins in every pair; six pairs is its floor | yes, as written (6 pairs) |
| App-shell probe, local links | the run sheet's | LOCAL-LINK-ANDROID-EMULATOR (PR 618): behaviour on the emulator | timing is the phone's alone | yes, sitting 1 (W3 in sitting 4) |
| Viewer cells T, D, J | `round-3-mobile.md`'s | none on a mobile network | its rule; six pairs is its floor ("a band with under six pairs decides nothing") | yes, as written, sitting 5 |
| HTTP/3 fetch across a switch | with stock nginx `died` at every switch (`h3-fetch.md`) | not run on the emulator: it needs an HTTP/3 server that accepts a moved connection (EMULATOR-DATA-OFF's question 3) | HTTP3-SWITCH-EMULATED: "*No* closes HTTP/3's phone cell; *yes* keeps it, with its smallest form" | only on its yes, sitting 6 |

No cell was dropped whole: each has an outcome that changes a decision. The cut is inside the native cell.

**Native: the fewest rounds that still decide** (*derived* from `native-migration.md` §5.3's rule, unchanged). The rule
reads D1 − E-os only: on the fill with mobile up ("migration is worth building ... if the median of D1 − E-os on the fill
exceeds 0.15 s, is positive in at least 9 of 12 rounds, and the pace median D1 − E-os is above −0.15 s"), at Wi-Fi's return
on pace ("E-os − D1 is ≥ 0 in at least 9 of 12 pace rounds"), and D1 with mobile up against down ("Binding to mobile early
pays"). So C0 and E-err enter no rule (they test §5.1's I7 and I8, which NATIVE-SWITCH-EMULATED already scored on namespaces),
and the fill with the setting at 0 enters none (the fill rule is "Wi-Fi lost, mobile up"; NATIVE-SWITCH-EMULATED-FIX's M1
already struck C0's fill). Kept: conditions pace-1, fill-1, pace-0; arms D1, E-os; 12 rounds, the rule's own count:
`--conditions pace-1,fill-1,pace-0 --arms D1,E-os --rounds 12`, 72 cycles of §5.3's 192. Why the fill cannot be dropped
(*derived*): a half-received `dbts_a1` frame of 1.23 MB (`docs/htj2k-tiles.md`) is about 0.6 MB; at 30 Mbit/s of mobile
goodput `ΔX̂` is about 0.16 s, and §4's band `[ΔX̂ − R, ΔX̂]` with R up to about 0.1 s straddles the rule's 0.15 s: theory
does not settle it. What the cut loses: a phone's reading of I7 and I8 (C0 surviving, a bound arm moving passively), and
E-os − E-err; the verdict says so. G5 of the run sheet stands: I5–I8 have no mode in `phone.py`, so the verdict is
**provisional** until they pass.

## Builds and preconditions

| # | what | status 2026-12-22 15:00 UTC | if missing |
| --- | --- | --- | --- |
| B1 | The deploy on `$LAB` and on `$SECOND` (sittings 1, 5), serving `dbts_b1-q8-g8` with its exact and level series, as `round-3-mobile.md` lists them | as the run sheet | the viewer cell does not run |
| B2 | Cell S: `lab/phone/viewer_cells.py` on `claude/phone-short-sitting` (this row's draft PR), at the commit its review passes | built, tested, not reviewed | sitting 1's viewer cell waits |
| B3 | The lab page's HTTPS origin (the run sheet's G1): `server/dev-server.py --cert --key` on `claude/phone-short-sitting` | built, tested here with a self-signed certificate, not reviewed, not tried on the host | sittings 2 and 4 run §7's own fallback: the reading cell in its three-arm form, measurement 2 not run; the fill, E and M not run |
| B4 | The page's tree: `claude/phone-short-sitting` at its reviewed commit (it is over `claude/release-gather-studies`, which holds the page's build: GATHER-STUDIES) | GATHER-STUDIES-REVIEW running | sittings 2 and 4 wait |
| B5 | The server image of sittings 2–4: the run sheet's §Builds, run 50968218403 (`0e3174c89`, dev features). *Was* sitting C's too, to 2026-12-25: `0e3174c89` predates PR 803 (the loss bound's round fix), so sitting C uses B13. Sittings 2–4 keep B5: they run `--congestion bbr` only, and `loss_bound.rs` is built only for `bbr-bound` (`tuning.rs`'s `Congestion::BbrBound`) | built, checksums in the run sheet | sittings 2–4 wait |
| B6 | The switch client with the close fix: `claude/native-switch-harness` `8cf66ed85` (NATIVE-HARNESS-CLOSE-FIX), CI run 51086969229, SHA-256 `e96136e54dfcdffeef325c09e7991f0885ac90e060b3001fa232a6d6e7a9a5e1` | built; its review NATIVE-HARNESS-CLOSE-FIX-REVIEW running. The run sheet's binary `79c3b84b…` closes before it dials and is **not** used. *Superseded 2026-12-24 (NATIVE-FIRST-VERSION-PHONE-ARM, review pending):* `8cf66ed85` pauses the reader for make-before-break's dial; sitting 3 uses `claude/native-first-version-phone-arm` `09deceb9c`, CI run 51666172183, SHA-256 `23bf891b90e4a115dfc351f4550039bc27f254facc19f6d887456474f383303a`. *Superseded 2026-12-24 (NATIVE-KEEP-ALIVE-ARM, review pending):* that build has no `--keep-alive-ms`; sitting 3 uses `claude/native-keep-alive-arm` `a8dd1c378` (D1 and E-os as `09deceb9c`'s, and E-os-ka), CI run 51673069305, SHA-256 `7a3616ad74da107d6079c2ddd3e538c69e41a665222fdfd48886b8dada027ea9` | sitting 3 waits |
| B7 | `phone.py --conditions --arms` on `claude/phone-short-sitting` | built, tested, not reviewed | sitting 3 runs §5.3 whole (about 3 h, 4.8–6.5 GB) as two sittings of 24 rounds each, by seed |
| B8 | The probe APKs (the run sheet's §Builds) | built | the probe and links do not run |
| B9 | `claude/phone-decode-memory` `23048eb7b` (PR 606, ready to merge by its review) | ready | E and M wait |
| B10 | HTTP3-SWITCH-EMULATED done, saying *yes* | running | sitting 6 does not run |
| B11 | Cell C and `lab/phone/controllers.py` on `claude/phone-controller-cell` (PHONE-CONTROLLER-CELL's draft PR), at the commit its review passes | built, tested, not reviewed | sitting C waits |
| B13 | The server image of sitting C (2026-12-25, SITTING-C-IMAGE-AFTER-BOUND-FIX): the release's own `image.yml`, run 51819942493 on `claude/release-v0` `9c7399ff8cb266d24881b6a4f29b3b06b59ee5c2` (holds PR 803's merge `3165cea92`), dev set (`SERVER_FEATURES="telemetry lab-levers lab-classify lab-frame-cache"`, as B5's); `ghcr.io/dary-dc/wt-pacs-server:9c7399ff8cb266d24881b6a4f29b3b06b59ee5c2-dev`, index `sha256:a1a907dd92e3a5d68e4974d3c73a7f2e6456a2f9bf7220246380c55dfadab6b2`; image id amd64 `sha256:788c1798a6a317b22b6ddc4cde3f8adfa08b9c76be5771acaa0bdf0242dee3de`, arm64 `sha256:21c0d359cdbcb0349e04501b79decfe33177e7f14b8c706ba2100a13c7d860f0` | built, all four jobs green; checked below | sitting C waits |
| B12 | The lab host's TCP and UDP ports 4435 and 4436 reachable from the phone's networks, as 4434 is | not known; sitting C's checks read it | sitting C waits on the owner opening them |

B13 checked (*measured*, 2026-12-25, from a cloud container, not the host): the run's build logs print `writing image` with
B13's two image ids, and each platform manifest under the index names that id as its config; the registry served the index to an
anonymous pull. The amd64 `series-server`, taken from its layer (SHA-256
`83ac21f76e9fa38a9c20b412d00efa0a6f856cb5bd50f9c3610e46503d9e850a`), lists `bbr`, `cubic-restart` and `bbr-bound` under
`--congestion` and carries both path-row and loss-trace variable names; the arm64 binary was not run; neither image was run under docker here.
`deploy/seccomp-uring.json` is the same at `0e3174c89` and `9c7399ff8` (`git diff --stat`: empty); `deploy/server-start.sh`
adds only `VISIT_REPORTS`, off unless set. On the host: `docker pull` B13's tag, then `docker image inspect -f '{{.Id}}'` equals its image id for the host's arch.

Fetch, check, and install exactly as the run sheet §Builds says (`gh run download ... && sha256sum -c SHA256SUMS`), and for
B6 `gh run download 51673069305 -R dary-dc/wt-pacs -D $OUT/builds` with `sha256sum` of the binary compared with B6's line (the run superseding it, corrected 2026-12-24).

## Every sitting: start and end

**Start** (10–15 min): phone on USB and the charger, Chrome open once with no other tab, nothing else running; Wi-Fi on,
mobile data on. Then, into `$OUT/settings-before.txt`, the run sheet §Phone settings' block; `$ADB shell settings put global
stay_on_while_plugged_in 7`, read back (a `put` that does not read back stops the sitting). Battery logged at each cell's
start into `$OUT/battery.txt`, and the run sheet's rule: over 40.0 °C, wait on the charger until under 38.0 °C.
`$ADB shell getprop persist.netmon.linger >> $OUT/settings-before.txt` (*added 2026-12-23*, [`PHONE-SITTING-1-READ/read.md`](../PHONE-SITTING-1-READ/read.md) §3: the phone's linger, read once).
`python3 lab/devices/phone_net.py --out $OUT/phone-net.jsonl --adb "$ADB" &` runs the whole sitting (`switches.py` and
`phone.py` start their own instead, so sittings 2–4 do not start this one).

**End** (5–10 min): the run sheet §Phone settings' restore (each key put back as read, `null` deleted, each read back;
Wi-Fi and data by `svc` as saved); `$ADB forward --remove-all`; the battery logged; a sitting that held the lab host frees
it (below). Rows are committed by a session, with no host name, address or serial in them.

**A sitting that holds the lab host** (2, 3, 4, 6): `host.py hold PHONE-SITTING` before its first host command, again at
least every 30 minutes, `host.py free PHONE-SITTING "<what ran>"` at its end; the deploy stopped and started again by its
compose label, `up` and `down` as the run sheet §The lab host writes them, the rows copied off the host and their
`sha256sum` compared before `rm -r ~/sitting`. Each `up` writes a new `~/sitting/transport.json`, copied to
`$OUT/transport.json` before the cell's first try.

**The page server** (sittings 2 and 4, B3, B4), on the host, from the page's tree checked out clean (`git status
--porcelain` empty, its hash into `$OUT/page-build.txt`), the deploy's certificate and key copied into `~/sitting/` readable
by the operator and removed at the end:

```bash
python3 server/dev-server.py --bind "$(ip -4 route get 1.1.1.1 | awk '{for(i=1;i<NF;i++) if($i=="src") print $(i+1)}')" \
  --port 4434 --cert ~/sitting/fullchain.pem --key ~/sitting/privkey.pem --transport ~/sitting/transport.json &
```

restarted after each `up` (a new transport file). From the laptop, `curl -s https://$LAB:4434/wt/dev-transport.json` equals
`$OUT/transport.json` (the run sheet's P2 check).

## Sitting 1: checks, the reader across a switch, the probe and the links (about 90 min, at most 0.6 GB)

No lab-host hold; the deploys as they run.

1. **The start** above. `mobile_data_always_on` is read and **not changed** in this sitting: the reader meets the phone
   as it is.
2. **The cellular network after Wi-Fi returns** (5 min). With `phone_net.py` running: `$ADB shell dumpsys connectivity >
   $OUT/conn-0.txt`; `$ADB shell svc wifi disable`; wait 20 s; `$ADB shell svc wifi enable`; wait 90 s, then `$ADB shell
   dumpsys connectivity > $OUT/conn-1.txt`. Read: from `phone-net.jsonl`, the seconds from Wi-Fi's address added to the
   cellular interface's address removed (its `ip monitor` rows) and the `ConnectivityService` lines between; `CELLULAR` in
   `conn-1.txt` or not. *Predicted* (source above): with the setting at 0, cellular goes about 30 s after Wi-Fi is the
   default again; at 1 (AOSP's default), it stays. A third reading (5.4–5.5 s as in §7's rows, or none) is reported as found.
   *Read 2026-12-23* ([`PHONE-SITTING-1-READ/read.md`](../PHONE-SITTING-1-READ/read.md) §3): **refuted**, the cellular network went 1.70–2.08 s after the default moved back to Wi-Fi,
   2.23–2.93 s after Wi-Fi's address, 21 of 21; measured from `svc wifi enable` that is 7.6 s in this step (*measured*)
   and 5.7–6.1 s in cell S (*derived*): the third reading is **not seen** as written; that 2026-12-10's 5.4–5.5 s was this
   event is *derived*, consistent with both evenings (*corrected in place 2026-12-23*, the read's review B2).
3. **The viewer across Wi-Fi lost and back** (25 min), cell S, on the lab host's deploy:

   ```bash
   python3 lab/phone/viewer_cells.py --origin lab=https://$LAB --out $OUT/viewer-switch.jsonl --cells S --pairs 10 \
     --series dbts_b1-q8-g8 --seed 20261222 --wifi --adb "$ADB"
   python3 lab/phone/viewer_cells.py --read $OUT/viewer-switch.jsonl
   ```

   Two warm-ups lead (the driver's, on Wi-Fi, no switch); then 10 pairs, each *nearby* and *on-demand* once, the order of
   each block of two pairs drawn from the seed. Each open: the viewer opened on Wi-Fi, wiped, every slice of `dbts_b1-q8-g8` (50)
   read one every 937 ms from the fill (*nearby*) or the first picture (*on-demand*), Wi-Fi off 8 s and on 20 s into the
   steps, then on again at the open's end whatever happened. A failed open is rerun by rerunning the same command (it
   opens only what has no passing row); four failures in a row stop it, and the sitting goes on to 4.

   **Predictions** (*theory*, written before any row):
   * *nearby*: frames held at Wi-Fi off at least 13 in every open (the steps of the 12 s without Wi-Fi; *derived*: about
     27 frames of `dbts_b1` are held, KEEP-AHEAD-DEPTH's brief, the reader is near frame 9 at the switch, so at least 17 are
     ahead); no step from Wi-Fi off to the walk's end over 100 ms or unpainted.
   * *on-demand*: at Wi-Fi off, a step over 1 000 ms or unpainted (the browser's 1.6–2.7 s switch on this phone); a second
     one after Wi-Fi's return if the session dies inside the walk, which ends 26 s after the return (step 2 says whether
     it can: 5.4 s does, 30 s does not).
   *Read 2026-12-23* ([`PHONE-SITTING-1-READ/read.md`](../PHONE-SITTING-1-READ/read.md)): *nearby* 10 of 10 without a wait over 21 ms, but the whole series was most likely on the phone
   before Wi-Fi off in 9 of 10 (§2 a); *on-demand* paid at frame 16, its first ask 6 s after the loss (§2 b), and again at frame 32
   after the return, 10 of 10.
   * Before the switch, both: the longest wait under 100 ms for *nearby*; *on-demand*'s each step waiting on the link.

   **Decision rule, fixed now.** *The default reader does not see a switch* if, in at least 9 of 10 *nearby* opens, no step
   from Wi-Fi off to the walk's end waited over 100 ms or went unpainted; *it does* if that holds in at most 1 of 10; between,
   "not decided at 10 pairs", and sitting 5's slack takes 10 more. *On demand pays the switch* if in at least 9 of 10
   *on-demand* opens a step across it waited over 1 000 ms or went unpainted.
   * Does not see: the browser's switch (sitting 2) matters to *on demand* and to a reader who scrolls or jumps, not to the
     default reader at reading pace; KEEP-AHEAD-DEPTH needs no switch case for a K above 0 at reading pace.
   * Sees: STAND-IN-AUDIT's case 3 holds on the product (a real switch costs the default reader a wait); KEEP-AHEAD-DEPTH
     takes the measured wait as its silence; sitting 2's verdict weighs for the default.
   * Refuted: a *nearby* wait at Wi-Fi off with frames held under 13 says the window holds fewer frames ahead than derived;
     the rows' `report.view.decodedAhead` at the end and `held` are read before any other cause is named.
4. **The app-shell probe** (10 min): the run sheet's step 6, the APKs installed first as its line says (I1, I3, I4, W2;
   W3 is in sitting 4).
5. **The local links, timed** (25 min): the run sheet's step 7, its commands and verdict rule.
6. **The end**, above; both probe apps uninstalled after their rows are pulled (the run sheet's step 8).

*Mobile data, derived:* `dbts_b1`'s view is 23.2 MB for 50 frames (`round-3-mobile.md`); at most the whole series crosses
mobile per open, 20 opens 0.46 GB; the warm-ups and page loads are on Wi-Fi; step 2 and the links under 0.05 GB.
*Limits:* one phone, one home Wi-Fi, one carrier, one evening; the deploy's viewer on one series; the switches' times are on
the steps' clock to within one DevTools round trip over USB (the driver's README); battery temperature at each cell's start
only (the run sheet's G4).

*Corrected 2026-12-22 (PHONE-CONTROLLER-CELL), PHONE-SHORT-SITTING-REVIEW's minor findings, on
`claude/phone-controller-cell`:* **m1** `phone_test.py`'s `a_cut_run` runs `phone.py` with `--conditions pace-1 --arms D1`
and checks the one cycle it plans (the mutant that drops them now fails), so sitting 3's cut rests on a tested line. **m2**
each Wi-Fi switch in cell S's rows keeps `issued` beside `s`: the command's own time bounds where the phone lost Wi-Fi, and
a wait asked inside it is counted after the switch. **m3** the measure sitting 1's prediction reads is now named "steps
painted after Wi-Fi off": with no wait it is every remaining step, not the frames held, which `report.view.decodedAhead`
gives; the prediction ("at least 13") and the rule are unchanged.

## Sitting C: the server's congestion controller on the phone (about 90 min, at most 3.5 GB)

**Replaced 2026-12-26** by [`../PHONE-SITTING-C.md`](../PHONE-SITTING-C.md) (PHONE-SITTING-C-RESTATED): the release starts with
`cubic-restart` on the evidence on file (CONTROLLER-DECISION), so this section's choice of three decides nothing; it is kept as written below, not run.

*Added 2026-12-22 by PHONE-CONTROLLER-CELL, from STAND-IN-AUDIT's case 1; this section is its pre-registration, pushed
before any of its rows, its commit cited by them. Placed second by importance: the controller is under every reader's
every fill on every link, where sittings 2 to 6 decide what happens at a switch or in one cell.*

**The decision.** Which controller the server ships as its default: `bbr` (the default since 2026-12-11), `cubic-restart`
(the default before it) or `bbr-bound` (the option SENT-BYTES measured halving the bytes sent). `bbr` was chosen on the
relay's five forms, whose loss is random or a shallow tail-drop (STAND-IN-AUDIT case 1); the one real link said the other.

**What is already known.**
* *Source*, `docs/transport/transport-conclusions.md` §1: "**Congestive** (queue overflow is the only loss) — Cubic wins,
  and the margin is at high RTT"; "BBR also drops 30–100× more packets at the bottleneck"; "**Exogenous** (1 % radio loss,
  queue never drops) — BBR wins by roughly half at both RTTs"; "5G, satellite and WiFi have both kinds."
* *Measured*, one phone, one evening, AV1 view series, server on the laptop wired to the home router, before ranked
  streams (`docs/phone-rows/README.md`): on Wi-Fi "**`cubic-restart` faster**: 9 of 10 above 1, median 1.084"; on the
  tether "no difference shown at n = 11"; both Wi-Fi failures under `bbr`.
* *Measured*, GitHub runners, headless Chrome, `dbts_b1` HTJ2K, 20 Mbit/s, 150 ms, tail-drop 100 ms, no random loss
  (`docs/transport/evidence/sent-bytes.md` §9 on `claude/sent-bytes`, PR 633): through a kernel qdisc, `bbr` (WT) sent
  2.05 × the bytes needed, `bbr-bound` 1.12; fill 15.25 s against 15.53 s; the jump's wait 2.66 s against 2.01 s. At 40 ms,
  4–6 of 20 visits overflowed. Not a phone, not a radio.
* *Stand-in*, LTE-good with CoDel: "16 of 21 visits `VOID`, every `bbr` and `bbr-bound` visit" (`transport-conclusions.md`,
  Cell 1): the risk this cell may see `bbr` fail, which is read as a result, not interference.

**The cell.** The product's viewer (`lab/phone/viewer_cells.py` cell C, README §Cell C, on `claude/phone-controller-cell`)
on `dbts_a1`'s exact series (56 frames, ≈ 69 MB, 1.23 MB a frame: `docs/htj2k-tiles.md`), each open asking slice 40 the
moment the first picture shows, then filling. Three servers on the lab host, one image (B13; *was* B5 to 2026-12-25, which predates PR 803's loss-bound fix), one series, alone on the host,
each started with its own `--congestion`, each with its own page origin; one open of each a pair, 12 pairs, each block of six
pairs every order of the three once, the block's orders drawn from the seed. **Wi-Fi first** (`--wifi`, seed 20261222, no
mobile data), **then mobile** (Wi-Fi off by hand, seed 20261223). Three warm-ups a half, one a server, not counted.

**Measures** (`lab/phone/controllers.py`): per open F, the fill from the session's start (`report.fillMs`); J, slice 40's
wait to paint; R, the server's IP bytes sent (its path rows) over the page's bytes received (`report.view.bytes`); lost ÷
sent. Each candidate against `bbr` within each pair: *lower* or *higher* when 10 of 12 pairs agree (one-sided sign test,
2.5 %), else *no difference shown*. `viewer_cells.py --read` gives each open's goodput beside them.

**Predictions** (*theory*, written before any row):
* P1, Wi-Fi, F: `cubic-restart` *lower* than `bbr` (the 2026-11-11 reading; the path to the lab host is longer than that
  run's LAN, and §1 puts Cubic's margin at high RTT). Refuted by *higher*, or by *no difference* with a median ratio ≥ 1.
* P2, R: `bbr`'s median above 1.10 and `bbr-bound`'s *lower* on each link (sent-bytes §9). Refuted on a link where `bbr`'s
  median R is under 1.05: no overflow there, and `bbr-bound`'s case rests on server CPU alone.
* P3, J: `bbr-bound` *lower* than `bbr` (sent-bytes §9); `cubic-restart` *higher* where the queue is deep (a Wi-Fi access
  point's or a cell's buffer: Cubic fills it, and slice 40 waits behind what is queued). Refuted by `cubic-restart` *lower*.
* P4, mobile, F: *not derived*; a cell's scheduler and its link-layer retransmission hide most radio loss, so neither
  regime of §1 is predicted. Reported as found.
* P5, lost ÷ sent: `bbr`'s at least ten times `cubic-restart`'s on a link whose loss is congestive (§1's 30–100×).
  Whether a link's loss is congestive is T1's reading of the same path rows (`rtt_us`, `min_rtt_us` before each loss),
  not this cell's.

**Decision rule, fixed now** (bound re-fixed 2026-12-22 by PHONE-CONTROLLER-CELL-FIX, before any row, from
PHONE-CONTROLLER-CELL-REVIEW's B1). The rule the owner set, in sent-bytes.md's words to the owner: "a change must not be
slower on any of the times". A sign test that fails to show *higher* is not evidence of *not slower*: 12 pairs rarely
show a small slowdown. So the times are bounded as well as tested. A candidate is **proposed as the default** when, on
both links, for each of F and J its median ratio against `bbr` is at most **1 + δ, δ = 0.05**, and neither is *higher*;
its failed opens are no more than `bbr`'s plus one; and at least one of F, J or R is *lower* on at least one link.
* *Why δ = 0.05* (*derived*): it is the median's own noise. On 2026-11-11 the per-pair `bbr` / `cubic-restart` fill
  ratios spread with a standard deviation of 0.10 (Wi-Fi) to 0.12 (tether) in log (`lab/phone/rows.py` on that night's
  rows, `4e492c92`), so a median of 12 pairs moves by about 0.04 from noise alone (1.25 σ ⁄ √12). δ is above that, and
  below the one real link's measured difference (median 1.084), the size this cell exists to see.
* *On a true tie* (*derived*, a simulation of 12 log-normal pairs at σ = 0.11; J's spread on a phone is not measured,
  and at σ = 0.2 the figures move to those in brackets): one reading passes the bound 90 % of the time (76 %); F and J
  on two links together, about two times in three (one in three). A candidate truly 5 % slower passes one reading half
  the time; 8 % slower, 22 % (34 %). With δ = 0 a tie would pass each reading half the time, all four about 6 %.
* *Not adopted:* also refusing a candidate slower in more than half the pairs on F or J. On a true tie that refuses
  39 % of readings (P(7 or more of 12 above 1)), about 86 % over the four: a candidate that ties on time and halves the
  bytes (P2's `bbr-bound`) would almost never be proposed, which is a loss to the reader's data without a gain in time.
* `controllers.py` reports what the rule reads: per reading the pairs above and below 1, the median ratio, whether it is
  within 1 + δ, the sign test's verdict, and each controller's failed opens.
* Only `cubic-restart` proposed: the default goes back to it; a fix row changes it and `transport/design.md` §Decided.
* Only `bbr-bound` proposed: the default becomes it, the same way.
* Both: the one with more *lower* verdicts over the six readings (F, J, R on two links); a tie is the owner's, with both
  tables.
* A candidate *lower* on one time and *higher* on another (P1 and P3 together predict this for `cubic-restart`): not
  proposed; the trade, with its medians, is put to the owner.
* Neither: `bbr` stays, and STAND-IN-AUDIT's case 1 is closed for this phone's links: the stand-in's choice holds.
A failed open is rerun by rerunning the command; a pair with a failed open is left out of the sign counts and the misses
are reported per controller. Fewer than 10 complete pairs on a link: that link's verdicts read "not decided", and the
rule is applied to the other link alone, marked **provisional**.

**On the host** (holds it; the deploy down as sitting 2's; the run sheet's §The lab host for `$img`, `$studies`,
`$LAB_NAME` and the seccomp file, but `$img` is B13; `$ADDR` the page server's bind address as §The page server writes it):

```bash
img=ghcr.io/dary-dc/wt-pacs-server:9c7399ff8cb266d24881b6a4f29b3b06b59ee5c2-dev
docker pull $img && docker image inspect -f '{{.Id}}' $img   # B13's image id for the host's arch, else stop
upc() {  # upc <port> <controller>
  docker run -d --name srv-$1 --network host --security-opt seccomp=$HOME/sitting/seccomp-uring.json \
    --ulimit memlock=8388608:8388608 --ulimit nofile=65535:65535 -e SERIES=dbts_a1 -e WT_URL="https://$LAB_NAME:$1/" \
    -e WTPACS_LOSS_TRACE=/run/wt-pacs/loss.jsonl -e WTPACS_PATH_TELEMETRY=1 -e WTPACS_PATH_TELEMETRY_MS=250 \
    -e WTPACS_PATH_TELEMETRY_PATH=/run/wt-pacs/path.jsonl -v "$studies:/studies:ro" $img --port $1 --congestion $2
  until docker exec srv-$1 test -s /run/wt-pacs/dev-transport.json; do sleep 1; done
  docker exec srv-$1 cat /run/wt-pacs/dev-transport.json > ~/sitting/transport-$1.json
}
upc 4434 bbr; upc 4435 cubic-restart; upc 4436 bbr-bound
docker inspect -f '{{.Name}} {{.Args}}' srv-4434 srv-4435 srv-4436 > ~/sitting/servers.txt
for p in 4434 4435 4436; do
  python3 server/dev-server.py --bind "$ADDR" --port $p --cert ~/sitting/fullchain.pem --key ~/sitting/privkey.pem \
    --transport ~/sitting/transport-$p.json &
done
```

*Checks*, from the laptop, each stopping the cell: each `curl -s https://$LAB:<port>/wt/dev-transport.json` equals its
`transport-<port>.json` (the three TCP ports reachable); `servers.txt` names each controller once; the warm-ups pass on
each server (its UDP port reachable). The clocks: the host's `date +%s.%N` and the laptop's, read within one second of each
other, written to `$OUT/clocks.txt` with their difference (the host's minus the laptop's); over 1 s, it is given to
`controllers.py` as `--offset` (without it, a skew past the 2 s allowance puts every session outside every open).
**Then**, from `claude/phone-controller-cell` at its reviewed commit:

```bash
O="--origin bbr=https://$LAB:4434 --origin cubic-restart=https://$LAB:4435 --origin bbr-bound=https://$LAB:4436"
python3 lab/phone/viewer_cells.py $O --out $OUT/controller-wifi.jsonl --cells C --pairs 12 --series dbts_a1 --seed 20261222 --wifi --adb "$ADB"
# Wi-Fi off by hand
python3 lab/phone/viewer_cells.py $O --out $OUT/controller-mobile.jsonl --cells C --pairs 12 --series dbts_a1 --seed 20261223 --most-mb 3500 --adb "$ADB"
```

The servers stop (`docker stop srv-443{4,5,6}`), each `path.jsonl` and `loss.jsonl` copied out with its log as `down` does
it, as `<controller>.jsonl`; the page servers stopped; the deploy back; the host freed; the end. Read, one half at a time:
`python3 lab/phone/controllers.py $OUT/controller-wifi.jsonl --path bbr=… --path cubic-restart=… --path bbr-bound=… [--offset S]`.
The path rows' `client_address` is replaced by a label before any row is committed.

*Time, derived:* 39 opens a half at about 30–40 s each (the page, a 69 MB fill at 20–50 Mbit/s, the tab, the 5 s gap),
20–26 min a half; with the hold, servers, checks and the end, about 90 min. *Mobile data, derived, upper:* 39 opens ×
(69 MB + the jump's 29 % written twice, sent-bytes §9) = 3.5 GB; the viewer's window may fill less than the whole series.
The derived 3.5 GB binds:
`--most-mb 3500` starts no open past it, so if `report.view.bytes` counts the rewritten 29 % (≈ 89 MB an open) the 39th
open still starts (at ≈ 3.4 GB) and the half ends near 3.5 GB; the counter misses the pages and any failed open (README
§The data budget), inside the margin from 13.9 GB to the 25 GB. *Limits:* one phone, one home Wi-Fi,
one carrier, one evening; one series, its exact delivery; three servers on one host, one serving at a time; the open's
`at` on the laptop's clock against the path rows' on the host's (a session is given to an open from 2 s before it to
10 s after it); a controller's verdict on this phone's two links only.

## Sitting 2: the browser's switch, measurements 1–3 (about 105 min, at most 0.3 GB)

Hold the host; the deploy down; `up usb_cine` (the run sheet's §The lab host, 1–2); the page server (above). Then the run
sheet's step 0 items 4–5 (checks C1–C9, with `$SW` as written there and C8 skipped: it belongs to sitting 4), and its step
1 exactly: the five arms, §7's Williams square transcribed from `network-change.md` §7 at the page's build, seed 20261221,
`--mobile-data-always-on 0`, its void and rerun rule. The **three-arm form** (O, R, C, 12 rounds, 57 min) runs instead if B3
is missing or C3 or C9 fails, as §7 says. Then `down 2`, the deploy back, the host freed, the end.

*Mobile data (the run sheet's, derived):* 0.05–0.22 GB, page loads on Wi-Fi. *Decides:* §7's verdict rules, unchanged.
*Corrected 2026-12-23* ([`PHONE-SITTING-1-READ/read.md`](../PHONE-SITTING-1-READ/read.md) §3): on this phone the cellular network goes 1.70–2.08 s after Wi-Fi is the default again, not
30 s, so measurement 3's `C` has about 2 s to dial on Wi-Fi; a replacement that dials over cellular dies with it and is
reported as such, not as `C`'s wait.

## Sitting 3: native reconnect against migration, cut (about 95 min, 1.6–2.4 GB)

Hold the host; the deploy down; `up dbts_a1 --raw-quic` (its `cert_sha256` is `--cert-sha256`). Then:

```bash
$ADB push $OUT/builds/<B6's artifact>/switch-client /data/local/tmp/switch-client
$ADB shell chmod 755 /data/local/tmp/switch-client
python3 lab/switch-client/phone.py --out $OUT/native --url https://$LAB:4434/ --cert-sha256 <cert_sha256> --seed 20261222 \
  --pace-frames 0-35 --fill-frames 0-55 --rounds 12 --conditions pace-1,fill-1,pace-0 --arms D1,E-os --adb "$ADB"
```

run from `claude/native-keep-alive-arm` at its reviewed commit, or the branch it merges into (its `phone.py` has B7's `--conditions` and `--arms`; corrected 2026-12-24, and again by NATIVE-KEEP-ALIVE-ARM-FIX: no keep-alive arm, `docs/native/evidence/client-keep-alive.md` on that branch). `phone.py` sets and settles the setting itself and puts
it back on every exit. Then `$ADB shell rm /data/local/tmp/switch-client`; `down 3`; the deploy back; the host freed; the end.

*Time, derived:* §5.3 states about three hours for 192 cycles with their settles, about 56 s a cycle; 72 cycles (two arms
at pace and on the fill) about 67 min, about 95 min with the host's steps (*theory*).
*Mobile data, derived (the run sheet's per-cycle sizes):* 48 pace cycles × 16–33 MB + 24 fill cycles × 34 MB =
1.6–2.4 GB.
*Corrected 2026-12-25, twice* (`docs/native/evidence/c0-fill-moves.md` on `claude/native-c0-fill-moves`): C0's fill lives by
the server's quinn-proto patch `bbr-min-rtt-from-start` (`ad291e2c1`) and died without it in emulation in 37 of 40, and B5
(`0e3174c89`, `scripts/patch_crate.sh` without that patch; `ad291e2c1` on neither `main` nor `claude/release-v0`) does not carry it,
so this sitting runs no C0 fill round and no `--fill-arms`; *was* 84 cycles, about 78 and 106 min, 36 fill cycles, 2.0–2.8 GB, with
`--fill-arms D1,E-os,C0` (NATIVE-C0-FILL-MOVES, undone by NATIVE-C0-FILL-MOVES-FIX).
C0 fill rounds return with `--fill-arms D1,E-os,C0` (84 cycles, about 106 min, 2.0–2.8 GB) once B5 is replaced by an image built at a
commit carrying `ad291e2c1` and `phone.py` comes from a branch that has `--fill-arms` (`claude/native-c0-fill-moves` or its merge). *Decides:* §5.3's rule as quoted above, provisional until I5–I8.
*Corrected 2026-12-23* ([`PHONE-SITTING-1-READ/read.md`](../PHONE-SITTING-1-READ/read.md) §3): at `pace-0` the settle ends about 2 s after Wi-Fi is the default, not 30 s, so a cycle is
shorter than derived; the old path's life at Wi-Fi appearing is 1.70–2.08 s on the phone against the emulator's 5 s.

## Sitting 4: the fill, decode and memory, W3 (about 100 min, at most 1.8 GB)

Hold the host; the deploy down; `up dbts_a1`; the page server (above). The run sheet's step 0 items 4–5 for the checks this
cell needs (C1, C3, C4, C6, C8), then its step 2 (measurement 4: the warm-up gives W; C8: W under 2 s stops it), `down 4`.
Then, Wi-Fi off by hand, decode and memory as the run sheet's step 5 writes it (cells E 4 pairs, M 6 pairs, two
invocations, the protocol's own seed rule), against the page server's origin (`--origin lab=https://$LAB:4434`), from
`claude/phone-decode-memory` `23048eb7b`. Then W3 as the run sheet's §The probe's `serve.py` (4434 is free once the page
server is stopped). The deploy back; the host freed; Wi-Fi as saved; the end.

*Mobile data:* the fill about 0.8 GB (the run sheet's), E and M about 0.9 GB (*stated*, the protocol §4), page loads 0.1 GB.

## Sitting 5: the viewer cells on both hosts (about 105 min typical, at most 5.0 GB)

No hold. Wi-Fi off by hand; the run sheet's step 4 with one change, `--series dbts_b1-q8-g8` for its `--series dbts_b1`: on
the deploy a series' id is its file's name (`scripts/series-root.sh`), the view's is `dbts_b1-q8-g8` (`deploy/README.md`,
`FIRST=dbts_b1-q8-g8`), and `round-3-mobile.md` opens `/?series=dbts_b1-q8-g8&delivery=…`; `dbts_b1` is the exact series'
id, so the run sheet's line would open it as the view arm (*read*, not tried). Otherwise exactly: `--cells T,D,J --pairs 6 --most-mb 4500`;
stopped by its budget or four failures, rerun on the same `--out` at the next sitting. The end.

## Sitting 6: HTTP/3 fetch across a switch (only on B10's *yes*; about 60 min, at most 0.3 GB)

Hold the host; the run sheet's step 9, in the smallest form HTTP3-SWITCH-EMULATED names. *Time and data, derived:* about 40
switches at the reading cell's 95 s a try, about 0.2 GB at its per-try 1.0–4.4 MB; written provisional until that row names
the form.

## For the owner, in plain words

1. Six sittings of one to two hours, about nine hours in all, instead of one of eight: each stands alone, so any evening
   that suits works, in any gap, and a sitting cut short is simply run again.
2. Mobile data: about 10 GB for all six, about 16 GB if each is run twice; well inside your 25 GB.
3. The first sitting answers your question directly: in the real viewer, with your phone losing Wi-Fi for 12 seconds while
   you read, does the picture ever stop, on the default setting and on *On demand*. It also reads whether your phone keeps
   mobile data on beside Wi-Fi, which every later sitting's reading depends on.
4. The native test is cut from three hours to about one, keeping the only comparisons its rule decides with; it waits on a
   fix just made to the test program and on its review.
5. The second and fourth sittings need the page served securely from the lab host: built in this row, reviewed next.
6. *Added 2026-12-22; replaced 2026-12-26 by `../PHONE-SITTING-C.md` §For the owner (Cubic alone, about an hour, about
   1.4 GB), kept as written:* a seventh sitting, second in order, about an hour and a half and at most 3.5 GB: whether the
   server's way of pacing its sending (its "congestion controller") should change. It was chosen on a simulated link; the
   one evening on your own Wi-Fi pointed the other way. Three copies of the server, one setting each, are opened in turn
   from your phone, first on Wi-Fi, then on mobile data; the time to fill, the wait for a far slice and the bytes sent
   decide it by a rule fixed before any run.
