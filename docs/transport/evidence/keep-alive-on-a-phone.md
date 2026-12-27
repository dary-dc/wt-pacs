# What keeping an idle session alive costs a phone, and on which client

*Pre-registered 2026-12-25, before any run, by a session that will not run it. Nothing here has been run on a phone.*
Code read at `claude/release-v0` `f238db911`; quinn-proto 0.11.19's source from crates.io (the version `Cargo.lock` pins);
QUICHE, Chromium's QUIC stack, at `google/quiche` `211fce416` (main, read 2026-12-25).
Labels: *source* (a line quoted), *measured* (a run, cited), *derived* (arithmetic or a reading of sources), *theory*.

**Re-scoped 2026-12-25, before any run.** The first version measured the server's `--keep-alive-interval-ms` against
Chrome on Android, on the premise that a read past 30 s closes the session. It does not for Chromium: Chromium pings
every 15 s by itself (§1, source and measured), and quinn holds back its own keep-alive whenever it hears from the peer
(§2), so that cell's two arms were predicted a tie before any run. Its cell was retired before it ran and its driver
removed (at `9ceeae124`). The cell below measures the one product client that does not keep its session alive, the
native client.

## 1. Which client keeps its own session alive

| client | pings while idle | by |
| --- | --- | --- |
| Chromium, desktop | yes, every 15 s | *measured*: Chromium 141, 45 s and 180 s alive at a 60 s server timeout; Chromium 159, 45 s and 180 s alive at quinn's 30 s, no server flag ([`../../adr/transport-idle-sessions.md`](../../adr/transport-idle-sessions.md) §What a real Chromium does, §At the deployed 30 s) |
| Chromium on Android, the product's viewer | yes, every 15 s, *by source* | QUICHE below; not measured on a phone |
| the native client (`client/native`) | no | *source*, `client/native/src/transport.rs` `quinn::TransportConfig::default()`, no `keep_alive_interval`; *measured*, it redials: [`../../native/evidence/idle-session-redial.md`](../../native/evidence/idle-session-redial.md) |
| Safari | not known | not measured; no iPhone in the sittings |

*Source*, QUICHE `quic/core/quic_ping_manager.cc`: "Clients send 15s PINGs to avoid NATs from timing out.",
`keep_alive_deadline_ = now + keep_alive_timeout_;`, its default `QuicTime::Delta::FromSeconds(kPingTimeoutSecs)` with
`kPingTimeoutSecs = 15` (`quic_constants.h`), set only when `should_keep_alive`; and `quic_spdy_session.cc`
`ShouldKeepConnectionAlive()`: `return GetNumActiveStreams() + pending_streams_size() > 0;`. *Derived:* a WebTransport
session holds its CONNECT stream and the product's control stream open for its whole life, so Chromium pings for its
whole life. *Theory:* Chrome on Android runs the same network stack; the ADR's "Do not lean on the 15 s" still holds,
since it is Chromium's code, not a standard.

*Theory, not this cell:* a page that fills by HTTP/3 `GET` (`frames-over-http3.md`, not the product) holds no stream
between fetches, so by the line above Chromium does not ping it and the connection ends 30 s after the last fetch. A
keep-alive there would be new traffic; the question opens if that route is chosen.

## 2. The decision

Whether the native client keeps its session alive while the reader reads: **b**, quinn's `keep_alive_interval` 10 s
under the 30 s idle timeout, one line in `client/native/src/transport.rs`; or **a**, today's rule, a session that ends
is dialled again on the next ask (`native_client::view::sessions`, `redialling`). On one emulator **a** won a tie
([`../../native/evidence/idle-session-redial.md`](../../native/evidence/idle-session-redial.md) §Verdict), which left
open "the wait on a phone". This cell answers that, and adds what **b** costs the phone's radio.

| outcome on a link (§6) | action |
| --- | --- |
| the dial **a** adds is not shown | **a** stays, the simpler |
| the dial shown, the radio cost not told apart from **a**'s own spread | **b**, its packets per idle minute stated |
| both shown | the owner's: ms per ask after an idle against seconds of radio per idle minute, both in hand |
| mixed, or the two links disagree | the owner's, with the rows |

*The server's flag* stays unset in the deploy, whatever this cell says. For Chromium it sends nothing (§3). For the
native client it would do what **b** does, but from the server and for every client that does not ping, Safari
included, which nothing has measured. **b** is a choice that stays with the app.

## 3. What is known

* **quinn's defaults** (*source*, quinn-proto 0.11.19 `config/transport.rs`): `max_idle_timeout: Some(VarInt(30_000))`,
  `keep_alive_interval: None`.
* **quinn's keep-alive waits on what it receives** (*source*, `connection/mod.rs`): `on_packet_authenticated` runs
  `self.reset_keep_alive(now);` and `self.reset_idle_timeout(now, space_id);` for every packet it authenticates, and
  `reset_keep_alive` sets `Timer::KeepAlive` to `now + interval`; the timer's expiry runs `self.ping();`.
  *Derived:* a peer that sends anything at least every 20 s keeps the server's 20 s keep-alive from ever firing, which is
  why it is moot for Chromium.
* **On the emulator** (*measured*, behaviour only, idle-session-redial §Counted run): **a** two sessions a visit, the
  first ended 30.4–30.7 s into the 60 s idle; **b** one session, never ended; the waits on 50 ms steps, no difference
  seen.
* **The radio** (*by report*, [`../transport-conclusions.md`](../transport-conclusions.md) §3 *The idle radio*): a
  cellular radio idles after 5–10.5 s without traffic and wakes in 0.19–1.9 s.

## 4. Predictions

* **a** (*theory*): two sessions a visit, the first ended about 30 s into the idle; the ask waits a QUIC handshake
  more than **b**'s, at least one round trip (`wt-pacs/1` is raw QUIC, no CONNECT). One radio wake, at the ask.
* **b** (*theory*): one session a visit; a ping each way every 10 s, 6 in the 60 s idle; on mobile each is a wake and a
  tail of 5–10.5 s, so the radio is active 30–63 s of the 60 more than **a**'s (*derived*, 6 × the reported tail, capped
  by the idle).
* **Refuted by** an **a** session that lives through the idle, a **b** session that ends in it, or, on mobile, **b**'s
  radio time within **a**'s own range.

## 5. The cell

**Fixtures.** The sittings' Android phone over USB `adb`; the Compose app (`lab/compose-app`, the native core) in two
APKs, **a** as built and **b** with the one line, as `.github/workflows/keep-alive-idle-cell.yml` builds them, for
arm64; its idle visit (`Visit.kt`, kind `idle`: frame 0 held and painted, 60 s with nothing asked, then frame `n/2`
alone, its `waitMs`); the server `series-server --raw-quic` on the lab host, no keep-alive flag; `dbts_a1`. Home Wi-Fi,
then mobile data on one carrier.

**Order.** 6 visits an arm a link, in blocks of two that hold both orders once, the blocks' orders by a seed; one warm-up
visit an arm. Around each visit, as the first version's hold did: the phone taken as on battery (`dumpsys battery
unplug`), `batterystats` reset, read after, the charger given back (`dumpsys battery reset`).

**What it needed before it runs** (built 2026-12-26, checked on an emulator below; behaviour only):

1. The server's address: `SERVER_URL=https://<lab host>:<port>/ SERVER_CERT=<its banner's cert_sha256>
   lab/compose-app/android/idle.sh ...` starts no server and gives the app that address; without them it serves on
   the emulator's `10.0.2.2` as before.
2. The wait: the 50 ms poll (`Visit.kt` `until`, `delay(50)`) could not show one Wi-Fi round trip, a few ms to tens
   (*theory*). `waitMs` now ends when the visit takes the core's event for frame `n/2` (the event wakes the pump's
   blocking `events` read, no poll between); `polledMs`, the old reading, is kept beside it.
3. The radios: around each visit `dumpsys battery unplug`, `batterystats --reset`, the read, `dumpsys battery reset`,
   and the reset again on every exit of the script, a failed visit's included. `radio.py` keeps of the dump the
   device's radio and network lines and those under the app's uid heading (its uid from `pm list packages -U`, since 2026-12-26; `dumpsys package` before),
   nothing of any other app; each row carries them as `radio`.
4. Both arms' APKs carry `arm64-v8a` and `x86_64`: `.github/workflows/keep-alive-idle-cell.yml`, b's interval its
   `KEEP_ALIVE_S` (15 s as built; which intervals the phone runs is the owner's, one build each).

**Checked on an emulator, 2026-12-26** (*measured*, behaviour only; no time from it is a phone's). Run 51960381316 of
`keep-alive-idle-cell.yml` at `2b6331231`: a GitHub Ubuntu 24.04 runner, the Android 16 (API 36) `google_apis` x86_64
image, `series-server --raw-quic` on the runner reached at `10.0.2.2`, `dbts_a1`, order `a b b a b a a b`, one visit
each, no warm-up; **b** at 15 s. Every visit ran, no error. **a** dialled twice in 4/4, its first session ended
30.4–31.2 s into the idle; **b** once in 4/4, never ended. The wait from the event was 1.2–27.1 ms under the poll's
in 8/8 (the poll's step is 50 ms), so the poll's error is now out of `waitMs`. Each visit's dump read 63.2–64.9 s on
battery and kept 13 device lines (the image counts no radio time: its `Cellular` and `WiFi` times are 0 ms) and the
app's one line, `Wi-Fi network`, 2.50–2.74 MB received; the charger read `AC powered: true` after the run. The
server's split of connections by visit window (`sessions.jsonl`) lends a force-stopped visit's session, held to its
30 s idle timeout, to the next visit; the app's own dial count above is the read. Rows:
[`keep-alive-on-a-phone/emulator-2026-12-26/`](keep-alive-on-a-phone/emulator-2026-12-26/idle/idle.jsonl); the APKs (arm64-v8a and
x86_64 in each) are that run's artifact, SHA-256 in `apks.sha256`.

**Minutes** (*derived*): a visit about 1.5 min (the install, frame 0, the 60 s, the ask); 14 a link, about 21 min;
both links with the setup about 50 min. **Mobile data** (*derived*, upper): 14 visits × two frames of a 69 MB, 56-frame
series, about 35 MB.

## 6. The read and the rule

Per visit: **sessions** and **ended in the idle** from the core's events; **W**, the wait for frame `n/2`; **radio**, on
mobile the first `Mobile radio active:` time, on Wi-Fi the app uid's `Wi-Fi network:` packets; **rtt**, the session's
`min_rtt_us` from the server's path rows. Per link:

1. **The predictions.** Any visit that refutes §4 is reported and leaves its pair out.
2. **The dial.** D, the median over pairs of W(a) − W(b), is **shown** when D ≥ the median rtt and W(a) > W(b) in 5 of 6
   pairs.
3. **The radio.** E, the median over pairs of radio(b) − radio(a), is **shown** when E exceeds **a**'s own range (its
   largest less its smallest), else not told apart.
4. The action is §2's row for the outcome; a failed visit is not rerun but by the sittings' rule.

## 7. Where it joins the sittings

In the native arms' part of the sitting (§5.3 of [`../../native/evidence/native-migration.md`](../../native/evidence/native-migration.md)),
on the same phone and the lab host's raw-QUIC server, §5's four needs now built (2026-12-26). It decides for the native app,
which is not yet built for readers.

## 8. Limits

One phone, one home Wi-Fi, one carrier, one evening; one series, one 60 s idle, one visit shape; the native core in the
Compose app, not a reader's app; the radio by `batterystats` under the charger's override, not a meter. Chromium on
Android pings by source, not by a run on a phone. No iPhone: Safari and an iOS native client are not tested. Nothing
past 6 pairs a link is claimed.

## 9. For the owner, in plain words

Chrome keeps a quiet connection alive by itself, sending a tiny message every 15 seconds, and our server then holds back
its own. So the server's keep-alive would change nothing for readers in Chrome, on a computer or, by Chrome's code, on a
phone, and it stays off. The client that does let its connection go is our native one: after 30 quiet seconds it closes,
and the reader's next image waits for a new connection. On an emulator that wait could not be seen. On a phone it is
at least one round trip, against a radio woken every 10 seconds if the app keeps the connection alive instead. About
50 minutes in the native part of a phone sitting finds out whether that wait is worth the radio, with the four tool changes it needed now built.
