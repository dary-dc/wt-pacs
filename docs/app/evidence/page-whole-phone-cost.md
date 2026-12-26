# The page kept over our transport inside the app: what does it cost a phone beside what we ship?

*Protocol pushed 2026-12-26 by one session, before the emulator's dry run and before any phone run. Labels as in
`CLAUDE.md`: **source**, **theory**, **derived**, **measured**. An emulator shows behaviour and order; no time or memory
from one is quoted as a phone's.*

## Why this is asked again

The earlier cost comparison ([`client-cost-emulated.md`](client-cost-emulated.md), the phone sitting's arms) ran its
"page kept" arm through `lab/viewer-shell` with the relay **on the laptop**, reached through `adb reverse`
(`lab/app-client-cost/run.sh`, `adb reverse "tcp:$RELAY_PORT"`): the phone carried no QUIC client of ours, and that arm's
frames came over USB while the others' came over Wi-Fi. Its ratios are not route A's cost. The app of
[`page-whole-android.md`](page-whole-android.md) holds our Rust QUIC (`lab/loopback-relay` as a library) in its own
process; this page measures that app.

## The decision

| on the phone, `dbts_a1`, median of the counted rounds | leads to |
| --- | --- |
| a kill of arm (a) in any visit (the kill rule of `client-cost-emulated.md` §On a phone, `costs.py` `kills`) | **refutes** route A on Android |
| no kill; (a) ÷ (d) PSS at peak above **2.5 ×** | **refutes** route A on Android: the bound `client-cost-emulated.md` §On a phone keeps |
| no kill; (a) ÷ (c) PSS at peak or processor above **1.5 ×** | **refutes** route A on Android: the app costs half again what the browser we ship costs (P1's "heavy" margin there) |
| none of these | route A stands on this phone's cost; (a) ÷ (c) and (a) ÷ (d) replace the emulator's ratios in the app's pages |

(a) ÷ (b) decides nothing alone: it is the price of our transport against the web view's own, reported with its theory
below. A visit that is not exact by digest, or cannot prove its arm (§Every visit proves its arm), is **void**:
reported, not counted. A killed visit is never void.

## The arms

One laptop runs **one** `series-server --raw-quic --websocket --allow-origin http://<ADDR>:8765` on one port with one
certificate; every arm reaches it at `<ADDR>`, the laptop's address on the phone's Wi-Fi (on the emulator, `10.0.2.2`).
Nothing goes through `adb reverse`; no relay runs on the laptop.

| arm | what runs on the phone | the frames' way |
| --- | --- | --- |
| **(a)** route A | `lab/page-whole/android`: the page whole in a WebView, its transport file naming the relay inside the app (`Relay.start`, the app's own process, arm64) | raw QUIC (`wt-pacs/1` ALPN) from the app's process, then a loopback WebSocket to the page |
| **(b)** the same shell, the page's own transport | the same APK, started with `--es transport page`: no relay; the transport file as served | the web view's own WebTransport (`h3`), the transport file's `client` set to `ts`; no WebSocket to fall to (*added before the dry run*: the lab's certificate has no pin a WebSocket could use) |
| **(c)** the control, what we ship | the product's viewer in a Chrome channel used for nothing else (`CHROME=`), page and frames from the laptop | Chrome's WebTransport (`h3`) |
| **(d)** the floor | `lab/compose-app`'s Compose trial (not a whole viewer: no tools, no study list) | raw QUIC from its own process |

## Every visit proves its arm

Read per visit by `lab/page-whole/cost/proof.py` from files the kit keeps; a visit failing any line is void, the line named.

1. **The server saw the arm.** The server's log names each session it opens with its peer and ALPN (`session opened`,
   added for this row; `WebSocket session opened` for the fallback). In the visit's window: (a) and (d) at least one
   `wt-pacs/1` session and no `h3`; (b) and (c) at least one `h3` session and no `wt-pacs/1`. A WebSocket session
   in (b) or (c) is reported as the page's fallback and voids the visit (it is not the arm).
2. **From the phone, over Wi-Fi.** On a phone, every session's peer is the phone's own Wi-Fi address (`ip -4 addr show
   wlan0`, read at the visit). The phone's receive bytes over the visit (`/proc/net/dev`): on the Wi-Fi interface at least
   the series' bytes, and on every other interface but `lo` under 5 % of them. *Emulator limit:* its network reaches the
   laptop through the emulator's NAT, so the peer is the laptop's own `127.0.0.1` for every arm; line 2's peer test is
   reported, not applied, there.
3. **Nothing on the laptop carries it.** `adb reverse --list` empty and no `loopback-relay` process on the laptop, before
   and after the visit.
4. **Where the QUIC client runs.** (a): the app's process holds the relay's TCP listener (its port, read from
   `/proc/net/tcp` by the app's uid, beside the page server's 47200) and the app's relay log names a session opened in
   the visit, as many as the server's `wt-pacs/1` sessions; (b): no such listener and no relay log. The UDP sockets
   each process holds are read too (`/proc/<pid>/fd` by `run-as`, matched to `/proc/net/udp{,6}`) and reported:
   *theory*, not a line of the proof, since the web view's network stack runs in the app's process in (b) as well —
   "WebView runs other services (ex. GPU service, Network Service) in-process on all OS versions" (*source*: Chromium,
   `android_webview/docs/architecture.md`, read at HEAD 2026-12-26). So a UDP socket in the app's process is expected in
   both (a) and (b); what tells them apart is lines 1 and 4.

**Mutants of the proof** (each must void every visit it touches, `run.sh`'s `MUTANT=`): **relay-on-host**, arm (a)'s
APK built with its transport file pointing at a `loopback-relay` CLI on the laptop through `adb reverse` (lines 1, 3, 4
fail: the server's native session comes from the laptop's relay, the app's own relay opens none); **other-network**, Wi-Fi
switched off for the arm's visit so its frames come over the phone's (or the emulator's) radio (line 2 fails; on the
emulator its bytes test, the only part applied there).

## What is read

As `client-cost-emulated.md` §What is read, unchanged (`lab/app-client-cost/sample.py`, `costs.py`'s `arms_own`, `cost`,
`kills`, `exact_page`): PSS of every process of the arm summed, at peak and after a 15 s linger; processor ticks by
process; exact by digest (the page's check, `?check=1&deadline=300`; Compose's `verdict.mjs`). Added: the first picture
(the page's `__viewerResult`'s first-paint time; Compose's own), and the proof's files. Process prefixes: (a) and (b)
the app's package and the web view's; (c) the Chrome channel's package; (d) Compose's.

## Theory, before any run

*Derived from the earlier emulator shares (K: the web view's renderer 78 %, the app's own process 18 %) and the code at
`40e64284f`; these are predictions, refuted as written.*

* **(a) over (b), memory.** The page and its renderer are the same; (a) adds the relay to the app's process: a Tokio
  runtime, quinn and rustls, each frame read whole (`read_envelope`) and copied into 64 KiB messages (`media`), queued
  to the page up to 64 deep (`mpsc::channel(64)`), behind quinn's receive windows (`client/native` `Windows`: 6 MiB a
  stream, 15 MiB the connection). On a link slower than the page reads the queue stays near empty: one frame in flight
  twice, about 2.5 MB for `dbts_a1`'s 1.2 MB frames, plus the runtime. (b) carries QUIC in the web view's network stack
  in the same process. **Predicted:** (a) − (b) at peak under **20 MB**; refuted above it. The worst case if the page
  stops reading is near 15 MiB + 64 frames ≈ 92 MB, which only a loopback faster than the page could fill.
* **(a) over (b), processor.** Each byte is decrypted once in both; (a) adds one loopback write and read and the
  WebSocket's framing. Decode and paint dominate the visit. **Predicted:** (a) ÷ (b) processor **1.00–1.25 ×**.
* **(a) over (c).** Chrome adds its own browser and GPU processes (B's shares: Chrome's process 18 %, GPU 7 %); the
  web view runs GPU work in the app's process. (a) adds the relay. **Predicted:** (a) ÷ (c) **0.9–1.2 ×** on PSS at peak
  and processor; past 1.5 × refutes route A (§The decision).
* **(a) over (d).** The emulator's recomputed 1.90 × (worst round 2.05) plus the relay's few MB on a 300 MB-class sum.
  **Predicted:** on the phone at most **2.05 ×**; above 2.5 × refutes.
* **(b) on this web view.** WebTransport in an Android WebView has not run here (`features-by-route.md` n12, "not run in
  a WebView"). If it does not open, (b)'s every visit is void by line 1, and that is reported as the finding.
* **First picture.** Not bounded; (a) pays the relay's dial behind the page's (loopback, then QUIC to the server); (b)
  and (c) dial once.

## The one command

```bash
lab/page-whole/cost/run.sh demo/dbts_a1.sbnd demo/dbts_a1.metadata.json COMPOSE_APK   # ADDR=, CHROME=, ROUNDS=
```

On a phone: `ADDR` the laptop's Wi-Fi address, `CHROME` an installed Chrome channel used for nothing else, 7 rounds. It
builds the app for arm64-v8a and x86_64 (libraries linked for 16 KB pages, each checked by `readelf`), starts the one
server, runs the four arms in a seeded order a round, and writes `OUT/rows.jsonl` and `OUT/verdict.json`. Its minutes and
bytes are measured in the dry run below; *theory:* a visit moves `dbts_a1`'s 68 MB once, so 7 rounds × 4 arms move about
1.9 GB over the laptop's Wi-Fi.

## Fixtures and limits

`dbts_a1` (56 HTJ2K frames, about 1.21 MB each, `resources-by-route.md`). One series, one view, cold visits. The dry run:
one API 36 x86_64 emulator on GitHub's `ubuntu-24.04`, software paint, its emulated Wi-Fi and radio behind one NAT:
behaviour and the proof only, no phone's number. No phone is run by this page's row.

## Results

None yet.
