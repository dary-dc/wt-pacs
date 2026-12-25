# What a server keep-alive costs a phone while the reader reads

*Pre-registered 2026-12-25, before any run, by a session that will not run it. Nothing here has been run on a phone.*
Code read at `claude/release-v0` `f238db911`; quinn-proto 0.11.19's source from crates.io (the version `Cargo.lock` pins).
Labels: *source* (a line quoted), *measured* (a run, cited), *derived* (arithmetic or a reading of sources), *theory*.

## 1. The decision

Whether the deploy starts the server with `--keep-alive-interval-ms 20000 --max-idle-timeout-ms 60000`, the pair
[`../../adr/transport-idle-sessions.md`](../../adr/transport-idle-sessions.md) proposes, or with neither, as today
(`deploy/` sets neither; [`../../defaults.md`](../../defaults.md): off, and quinn's 30 s).

| outcome on a link (§5) | action |
| --- | --- |
| **H-b**: the session lives through the read in both arms | neither flag in the deploy: the pair saves no dial for Chromium on Android and, by quinn's source, sends nothing more. It stays a lever for a client that does not ping, which this cell does not test |
| **H-a**, the dial it saves is at least two round trips and its radio cost is not told apart from the off arm's own spread | the deploy sets the pair |
| **H-a**, both the dial saved and the radio cost shown | the owner's: the ms per *Lossless* after a long read against the seconds of radio per minute of reading, both in hand |
| **H-a**, the dial saved under one round trip | neither flag |
| mixed, or the two links disagree | the owner's, with the rows; nothing set by this cell |

## 2. What is known

* **quinn's defaults** (*source*, quinn-proto 0.11.19 `config/transport.rs`): `max_idle_timeout: Some(VarInt(30_000))`,
  `keep_alive_interval: None`.
* **quinn's keep-alive waits on what it receives** (*source*, `connection/mod.rs`): `on_packet_authenticated` runs
  `self.reset_keep_alive(now);` and `self.reset_idle_timeout(now, space_id);` for every packet it authenticates, and
  `reset_keep_alive` sets `Timer::KeepAlive` to `now + interval`; the timer's expiry runs `self.ping();`.
  *Derived:* a peer that sends anything at least every 20 s keeps quinn's 20 s keep-alive from ever firing.
* **Chromium pings by itself** (*measured*, the ADR §What a real Chromium does: headless Chromium 141, loopback, desktop):
  over a 45 s hold Chromium sent 29-byte packets "at 15.0, 30.0 and 45.0 s", each drawing an ACK, and a session held
  180 s of silence with the server's keep-alive off and a 60 s idle timeout. The ADR: "Do not lean on the 15 s. It is
  Chromium's implementation, not a guarantee". Chrome on Android was not measured.
* **The page dials only when something is owed** (*source*, `client/transport/downloader.js` `resume`):
  `if (closed || (!idle && wanted.size === 0 && owedAsks().length === 0)) return;`. A session that dies during the
  read is noticed at once ([`../../CLIENTS.md`](../../CLIENTS.md) §A closed session is noticed at once) and recorded
  in the report's `breaks`; the next dial is the press of *Lossless*.
* **The radio** (*by report*, [`../transport-conclusions.md`](../transport-conclusions.md) §3 *The idle radio*): a
  cellular radio idles after 5–10.5 s without traffic and wakes in 0.19–1.9 s, so neither a 15 s nor a 20 s ping keeps it
  awake; each ping is a wake.

## 3. Predictions

* **H-a** (*theory*, as the question was put): Chrome on Android does not ping an idle WebTransport session. The off
  arm's session closes about 30 s into the read; its *Lossless* waits a dial, the QUIC handshake and WebTransport's
  CONNECT, at least two round trips more than the on arm's. The on arm's server pings every 20 s: 6 wakes in a 120 s
  read, each a promotion and a tail, so 30–63 s of the 120 with the mobile radio active more than the off arm
  (*derived*, 6 × the reported 5–10.5 s). **Refuted by** the off arm living through the read.
* **H-b** (*derived*, §2's source and the desktop measurement): Chrome on Android pings every 15 s as desktop Chromium
  141 did. Both sessions live; each ping resets quinn's keep-alive, so the on arm's server sends nothing the off arm's
  does not: about 8 ACKs a read in each (*derived*, 120 / 15). *Lossless* waits alike, radio time alike.
  **Refuted by** any off-arm session closed in the read, or the on arm's server sending 5 or more packets a read more
  than the off arm's in 4 of 6 pairs.
* Both: the on arm's session lives through every read. One that does not is a miss of both, reported.

## 4. The cell

**Fixtures.** The sittings' Android phone, its Chrome as installed, the product's viewer from the page server on
the lab host, `dbts_a1` in its view delivery and the default preset; home Wi-Fi, then mobile data on one carrier.

**Arms.** Two servers on the lab host, the same image and series, the default controller: `off` on 4434 with neither
flag (today's deploy), `on` on 4435 with the pair. The **origins are the arms**, as cell C's: each pair opens both
servers once, each block of two pairs both orders once, the blocks' orders by `--seed`.

**One open** (`lab/phone/viewer_cells.py` cell K, [`../../../lab/phone/README.md`](../../../lab/phone/README.md)
§Cell K): the origin wiped, the viewer opened, its fill and first picture; then **120 s on frame 0 with nothing
touched** (four times quinn's and Chromium's 30 s); then *Lossless* pressed on frame 0, its wait from the press to the
label. Over the 120 s the phone is taken as on battery (`dumpsys battery unplug`), `batterystats` reset before and
read after, then the charger given back (`dumpsys battery reset`). Warm-ups: one open a server, *Lossless* with no read.

**Why not the charge counter.** A sitting keeps the phone on USB and the charger, so the counter reads the charger. The
override makes `batterystats` count the radios as on battery (*theory*, not checked on this phone: the warm-ups' rows
show whether its lines move). Its *Estimated power use* is a model from the phone's power profile, kept beside, deciding
nothing.

**On the host** (held; the deploy down, as the sittings' sheet's cell C, its `$img`, `$studies`, `$LAB_NAME`, `$ADDR`
and seccomp file):

```bash
upk() {  # upk <port> [server flags]
  p=$1; shift
  docker run -d --name srv-$p --network host --security-opt seccomp=$HOME/sitting/seccomp-uring.json \
    --ulimit memlock=8388608:8388608 --ulimit nofile=65535:65535 -e SERIES=dbts_a1 -e WT_URL="https://$LAB_NAME:$p/" \
    -e WTPACS_PATH_TELEMETRY=1 -e WTPACS_PATH_TELEMETRY_MS=250 -e WTPACS_PATH_TELEMETRY_PATH=/run/wt-pacs/path.jsonl \
    -v "$studies:/studies:ro" $img --port $p "$@"
  until docker exec srv-$p test -s /run/wt-pacs/dev-transport.json; do sleep 1; done
  docker exec srv-$p cat /run/wt-pacs/dev-transport.json > ~/sitting/transport-$p.json
}
upk 4434; upk 4435 --keep-alive-interval-ms 20000 --max-idle-timeout-ms 60000
docker inspect -f '{{.Name}} {{.Args}}' srv-4434 srv-4435 > ~/sitting/servers.txt
for p in 4434 4435; do
  python3 server/dev-server.py --bind "$ADDR" --port $p --cert ~/sitting/fullchain.pem --key ~/sitting/privkey.pem \
    --transport ~/sitting/transport-$p.json &
done
```

*Checks*, each stopping the cell: each `curl -s https://$LAB:<port>/wt/dev-transport.json` equals its file;
`servers.txt` names the pair on 4435 only; the warm-ups pass on both (UDP reachable); the clocks as cell C's, into
`$OUT/clocks.txt`. On the phone, `settings get system screen_off_timeout` saved, `settings put system screen_off_timeout
600000`, read back: with the charger taken away, the screen may time out inside the read (*theory*), and an open whose
page was hidden fails.

**On the laptop**, Wi-Fi first, then mobile with Wi-Fi off by hand:

```bash
python3 lab/phone/viewer_cells.py --origin off=https://$LAB:4434 --origin on=https://$LAB:4435 --out $OUT/keep-alive-wifi.jsonl \
  --cells K --pairs 6 --series dbts_a1 --seed 20261225 --wifi --adb "$ADB"
python3 lab/phone/viewer_cells.py --origin off=https://$LAB:4434 --origin on=https://$LAB:4435 --out $OUT/keep-alive-mobile.jsonl \
  --cells K --pairs 6 --series dbts_a1 --seed 20261226 --most-mb 1000 --adb "$ADB"
```

Then the servers stopped, each `path.jsonl` copied out as `off.jsonl` and `on.jsonl`, the timeout put back as read,
the deploy back, the host freed. The path rows' `client_address` is replaced by a label before any row is committed.

**Minutes** (*derived*): an open about 2.6 min (the fill 10–25 s, the read 120 s, the press, the tab, the 5 s gap);
12 opens and 2 warm-ups a link, about 33 min; both links with the host's setup, checks and end, **about 85 min**.
**Mobile data** (*derived*, upper): 14 opens × at most 70 MB (the whole series exact is 69 MB, the sittings' sheet's
cell C; the view delivers less) = **1.0 GB**; `--most-mb 1000` starts no open past it.

## 5. The read and the rule

Per open, from its row and its server's path rows (a session given to the open it started in, as `controllers.py`
does, by hand: 12 opens a link):

* **died**: a `breaks` entry in the report inside the read, or the server's session `closed` before the press;
* **L**: the press's wait, `phases[1].presses[0].ms`;
* **sent**: the server's `sent_packets` over the read, the last sample before `toMs` less the last before `fromMs`
  (the host's clock less the offset);
* **radio**: from `phases[0].radio.lines`, on mobile the first `Mobile radio active:` time in seconds; on Wi-Fi the
  packets of the Chrome uid's `Wi-Fi network:` line (its block follows the `u0a…:` heading of `chromeUid` − 10000);
* **rtt**: the session's `min_rtt_us` in its path rows.

The rule, per link:

1. **Which hypothesis.** The off arm died in 5 or 6 of 6 opens: H-a; in none: H-b; otherwise mixed. An on-arm open
   that died is reported and leaves its pair out.
2. **H-b's check.** On minus off `sent`, pair by pair: under 5 in at least 3 of 6 pairs keeps §2's reading; 5 or more
   in 4 of 6 refutes it.
3. **H-a's measures.** D, the median over pairs of L(off) − L(on); D ≥ 2 × the off arm's median rtt is the dial saved,
   D < 1 rtt is none. E, the median over pairs of radio(on) − radio(off); **shown** when E exceeds the off arm's own
   range (its largest less its smallest), else not told apart.
4. The action is §1's row for the outcome; a failed open is not rerun but by the sittings' rule.

*Can the radio separate the arms at 6 a link?* Under H-a, by theory, yes: 30–63 s of 120 against a floor that only
the phone's other traffic sets. A phone whose background traffic spreads the off arm by more than 30 s cannot tell
them apart at this count; the rule then says *not told apart*, and the read gives the range.

## 6. Where it joins the sittings

Its own short sitting, holding the lab host with ports 4434–4435 reachable from the phone's networks (the owner's to
open, as for cell C), **after the HTTP/3 `GET` sitting and before the probe's**: it sets a default every phone reader's
session runs on, where the probe and native sittings decide for an app not yet built. The Wi-Fi half alone (about
40 min, 0 GB) answers §5 rule 1 on Wi-Fi; the mobile half is run whatever it says, since a carrier's NAT is the path a
keep-alive is for. It can follow cell C in C's evening if the owner wants one hold (about 3 h together).

## 7. Limits

One phone, one Chrome, one home Wi-Fi, one carrier, one evening; one series, one 120 s read on one frame, the default
preset; two servers on one host; the press timed by the page, not the reader's eye. The radio by `batterystats` under
the charger's override, not a meter; its lines are AOSP's as read in this protocol, not checked on this phone. No
iPhone: Safari's readers are not tested, and through the WebSocket fallback this pair does not apply. NAT rebinding
during the read is seen only as a death, not told from an idle timeout but by its time (30 s after the last packet is
the timeout). Nothing past 6 pairs a link is claimed.

## 8. For the owner, in plain words

Today the server lets a silent connection go after 30 seconds. On a computer, Chrome sends a tiny message every 15
seconds by itself, so the connection survives a long read anyway. If Chrome on your phone does the same, turning on the
server's own keep-alive changes nothing: the server holds back its message whenever it hears from the browser. If the
phone's Chrome stays silent, the connection dies while the reader looks at an image, and pressing *Lossless* then waits
for a new connection; the server's keep-alive would avoid that, at the price of waking the phone's radio every 20
seconds. This evening of about 85 minutes and at most 1 GB of mobile data finds out which, and if it is the second, how
much time it saves and how much radio it costs.
