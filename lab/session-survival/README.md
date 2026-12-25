# session-survival

How long a page sits frozen when the path its session is on goes away, and how long it sits with
the resumption `docs/ARCHITECTURE.md` describes. The numbers live there,
§The measurement this owes; this says how they were made.

```bash
./server/scripts/gen_dev_cert.sh                      # then point wt_url at the relay, below
cargo run --release -p series-server -- --port 4482 --series <series>.sbnd \
  --max-idle-timeout-ms 60000 --keep-alive-interval-ms 20000
python3 lab/scripts/link_impair.py --udp 5582:4482 --rate-kbit 20000 --queue-pkts 200 \
  --control-port 5583
python3 server/dev-server.py --port 8792
NODE_PATH=$(npm root -g) node lab/session-survival/run.mjs --rounds 7 --out cut.jsonl
```

`DEBUG=1` prints the page's and its workers' console, each line timed from the visit's start.

`client/dev-transport.json` must name the relay, not the server: `"wt_url":
"https://127.0.0.1:5582/"`. The series is any packed series whose fill outlasts the cut — 87 frames
of 428 KB at 20 Mbit is about 15 s, which leaves room to cut a fifth of the way in.

**The cut.** `link_impair.py`'s `cut` blackholes the client port this session is on for good and
rebinds its own upstream port, so the server's half of that session goes nowhere either; a session
dialled from a new port is untouched. That is a handover modelled on one host: the old path is
gone, a new one works, and **nothing tells the client** — no close, no reset, no error. A
`blackout` is not this: the same path comes back, and QUIC recovers by itself without anything
here doing a thing.

**Three variants, same binary, same page.** `built` is the client as it is. `quick` is the same code
with `{ stallMs: 1000 }` — what the default wait costs, not a proposed default (it was `{ stallMs:
1000, probeMs: 800 }` while the client probed, before 2026-09-24).
`today` passes `survival: false` and does what a page could do without resumption: it re-asks for
what it is missing the moment the transport reports the fill gone. That is a **generous** baseline:
a real page today gets the frames named and the fill failed (`client/README.md`) and has
to do something about it; this one does the best possible thing instantly. Every round runs all
three, order rotated.

**The two numbers.** `noticed` is the wall-clock gap from the cut datagram to the moment something
acted on it — this client resuming, or, with resumption off, the transport failing the run. `first
frame` is the gap to the first frame the page receives after the cut, which is `noticed` plus a dial
and a frame. Latency, not throughput: the fill's rate before and after the cut is the link's
and says nothing about this. The host saturates well above 20 Mbit on loopback, so the rate is the
relay's and not the box's; what the box's load does reach is the dial and the decode, which this
variant does not run (`decode: false`).

**What it read, 2026-09-22, 7 rounds interleaved** (median [min … max] ms from the cut): `today`
noticed 6552 [6539 … 6558], `built` 5010 [4996 … 5023], `quick` 1816 [1803 … 1821]; first frame
after the cut 6745 / 5191 / 1996. Detection is `stallMs + probeMs`, the resume costs ~180 ms on top,
and `today` hands the page 68 failed frames a round where the other two hand it none. The reading
and what it corrects are `docs/ARCHITECTURE.md` §The measurement this owes. Those are the
probe design's numbers; the client now decides by the bytes and notices the same cut at ~3 016 ms.

**[`cells.sh`](cells.sh)** (row 66) runs the page against its own server, relay and static host for
one cell — `cut`, `radio`, `blinks`, `slow` (700 kbit), `deep` (700 kbit behind a 4 s queue) or `asks`
(six frames asked at once on the slow link) — and puts `client/dev-transport.json` back after.
`run.mjs --no-cut` counts every resume as a false alarm, `--blink-every` blinks the relay, `--asks K`
asks instead of filling. Its readings are `docs/ARCHITECTURE.md` §Detection by the
bytes.

**[`recycle_cells.sh`](recycle_cells.sh)** (row 105) times a session recycled before WebKit's 16 MB
stall: a 61 MB fill against a server run with `--stall-after-bytes` (built with `lab-levers`), variants `reactive`, `proactive`,
`late` (a mutated downloader that dials only after closing), `recycle` and `none`, each run its own
server and relay, Williams-ordered, every frame hashed against its source, runs the relay's
`--self-timing` voids dropped. `page.js?client=` loads the mutant, `run.mjs --query` passes
`recycle=N` and `sha=1`. Its readings are `docs/ARCHITECTURE.md` §Recycling before the stall.

**The handover cell** ([`handover.py`](handover.py), `docs/transport/evidence/connection-migration.md` §5): Chrome on
a phone, Wi-Fi off and back under paced asks (`?pace=MS`), the downloader as built; its verdicts, an outcome a switch,
join the page's rows with the server's path rows. [`handover_dry.sh`](handover_dry.sh) checks the tool on one host, the
relay's `rebind` standing for a move and its `cut` for a death. [`emulator_switch.sh`](emulator_switch.sh) runs the cell on an Android
emulator on a CI runner (workflow `android-emulator-switch`, at `183f9c832`, not carried into the release), its networks read by
[`emulator_networks.py`](emulator_networks.py): `docs/transport/evidence/emulator-network-switch.md`.

**The fetch arm** (`?arm=fetch`, [`fetch.js`](fetch.js), `docs/transport/evidence/h3-fetch.md` §The rule for the phone's
cells with S): the same reader by plain GETs from S (`h3.sh phone`, the origin of `wt_url`), one GET a frame at the pace or
the fill as one ranged GET (`--pace 0`), each retried from its first byte not read 1 s after an error
([`fetch-range.js`](fetch-range.js)); a first GET for `Alt-Svc` and three warm GETs before the switches; each GET tagged
with the round and its number and its `nextHopProtocol` kept. `handover.py run --arms fetch --series <id>` drives it,
`handover.py fetch-summary rows.jsonl access.log error.log` reads S's labelled logs. W and S share UDP 4434 in blocks of
two rounds, W S S W: stop W's server, `h3.sh phone <seconds> 1 <series>`, run, and back; the control block is
`h3.sh phone <seconds> 2 <series>`; `fetch-summary` reads a round whose GETs are not in the logs it is given as `void`, so read
each block with its own logs. Expect `void` rounds after a death (*theory*): Chromium may retry over TCP and mark `h3` broken for 300 s,
doubling each time, and nothing between rounds clears it. [`fetch_dry.sh`](fetch_dry.sh) checks it on one host against a local
nginx with HTTP/3 (`NGINX_BIN`) behind the relay.

## The worker's rows

The page's worker is [`worker.js`](worker.js): [`observe.js`](observe.js), then the product's downloader unchanged.
`observe.js` wraps `WebTransport` and `fetch` and listens as the downloader does, and posts a row for each `online`,
`offline` and `change` (with `navigator.connection`'s fields), each dial's start (`dial`, its number and opening ask),
`dial-ready` and `dial-failed`, `close` when the downloader closes a session itself (a resume's or a recycle's
retire), `closed` with the close's code and reason or the error, and each fetch (the transport
file's). Every row's `at` is `performance.timeOrigin + performance.now()`, the clock the page's frames are on; the
result's `events` holds them and `clock` pairs `at` with `Date.now()` at the start and the end, so a phone's own log
on its wall clock (`lab/devices/phone_net.py`) can be laid beside them. The wrappers add handlers and change nothing
the downloader does.

**Options, off unless asked** (lab keys, `client/transport/consumer.js` `LAB_KEYS`; the viewer passes neither):

* `change=redial` — a `change` or `online` resumes the session at once instead of waiting for the stall, even
  between asks with nothing owed (`offline` only watches); an idle re-dial that opens gives the re-dial budget back,
  so every change dials, and five refused re-dials in a row still end it;
  `change=recycle` — dials the replacement while the old session still delivers and swaps (make before break).
* `follow=always` — reads the transport file before each re-dial, as the viewer does; `follow=failure` — re-dials
  with the pair in hand and reads the file only after a dial fails.

Any other value of `change=` or `follow=` is refused by name: the page throws and records nothing.

`run.mjs --change` hands the worker a `change` at the cut (headless Chromium fires none for DevTools' emulated
connection); `--query` passes the options. Each row was seen once in the cut cell on one host, 2026-12-21: off,
`change=redial`, `change=recycle`, `follow=always`, and `change=redial&follow=failure` behind a 7 s blackout, where the
first re-dial failed and the file was read before the next. Rows: `claude/work-ledger:docs/queue/NETWORK-CHANGE-SPLIT-TOOLS/headless/`; each
seen again with the `close` row, 2026-12-21, same cell and host: `claude/work-ledger:docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX/headless/`.
They show the rows exist and are ordered; they time nothing (loopback, one host).

`pace=MS` asks for the frames one every MS ms (a reader stepping through, each frame's `askedAt` kept) instead of a fill;
from the migration study's page on `claude/migration-official`.

## Switches on the phone

[`switches.py`](switches.py) runs this page on the phone's Chrome over adb and DevTools, round by round: each round opens
its own tab with `am start`, switches Wi-Fi off and on with `cmd wifi` at the times given (s from the page's ready, the
page's own stamp `--ready-at`, `__wtpacsReadyAt`, set in the first ask's tick, or else when the driver first sees `--ready`
true, plus the round's offset: `--seed N` draws round r's as the r-th `random.Random(N).randrange(--pace)`, shared by
the round's arms; `--offsets MS,...` gives each round's instead, one a round, as a void try's re-run needs:
`--order ARM --offsets O_R`; neither, no offset), waits for the page's result, puts Wi-Fi back and closes its tab. `--net-log` runs
`lab/devices/phone_net.py` for the whole run, so the OS's network rows sit beside the page's: the page's `events` and switch `at` are on the page's clock,
its `clock` pairs that with the phone's wall clock, and every switch carries the host's clock before and after its adb
command, so a switch's place in the page's timeline is its `at`, not its `planned_s`. A switch planned after the page is
done is still taken and carries `after_done: true`. One JSON row a round: `arm`, `query`, `url`, `began`, `ended`,
`network`, `ready_after_ms` (negative when the page was ready before its tab was found), `ready_at` and `ready_seen_at`
(the page's clock), `ready_from` (`page` or `seen`), `time_base`, `offset_ms`, `switches` (each with its
`planned_s` and `from_ready_s`), `result` (null with a `why` when it never finished, or when the round raised: the
next round still runs, so the interleave holds).

```bash
python3 server/dev-server.py --port 8792 --transport ~/cell/transport.json &   # a file outside client/
adb reverse tcp:8792 tcp:8792
# $BROWSER, the browser under test: ../phone/README.md §Which browser DevTools reaches
python3 lab/session-survival/switches.py --package $BROWSER --base http://localhost:8792 --transport ~/cell/transport.json \
  --out rows.jsonl --net-log phone-net.jsonl --mobile-data-always-on 0 --arm off= --arm redial=change=redial \
  --arm 'failure=change=redial&follow=failure' --rounds 8 --fill 64 --pace 937 \
  --switch wifi-off@8 --switch wifi-on@20
```

Every arm (`--arm NAME=QUERY`, the page's options), the rounds, the order (rotated a place a round, or `--order
A,B;B,A` as written), the switch times, the reading (`--pace`, 0 for a fill) and the page itself (`--page`, with
`--ready`, `--done` and `--result` as JavaScript expressions for a page that is not this one) are parameters: a protocol
sets them at the run, not here. `--fill` defaults to 64 and is appended to any `--page`: another page takes `--fill 0`.
`--net-log` needs the phone's adb, so `--simulate` refuses it, as it does `--mobile-data-always-on 0|1`: the setting
written and read back before the cell (another read-back stops the run) and read at each try's start, into the row.

What the 2026-12-21 phone round met, each closed here: a round takes only a target new since its `am start` that
carries its own `run=` nonce, and a run refuses to start while another tab shows the page (a frozen background tab was
taken by its URL); an evaluate answered `Cannot find default execution context` (Chrome 159, a tab listed before its
context) is retried for 10 s; the transport file is given with `--transport`, must lie outside `client/` (the dev
server's certificate step rewrites `client/dev-transport.json`) and must be what the page is served, or the run stops.

**The dry run**, [`switches_dry.sh`](switches_dry.sh), runs the same driver on one host against desktop Chromium with
`--simulate`: no adb, the tab opened over DevTools, and a switch posted to `observe.js` instead (`wifi-off` closes every
open session and then fires `change`; `wifi-on` fires `change`). The order of close and `change` there is the driver's,
not a phone's. Seen 2026-12-21 on one host: off, `change=redial` and `change=redial&follow=failure` paced, and off and
`change=recycle` as a fill, each arm's rows present and ordered (rows:
`claude/work-ledger:docs/queue/PHONE-SPLIT-DRIVER/dry/`). They time nothing (loopback, one host, desktop Chromium, no
`navigator.connection.type`), and the fill there could end before its switch. Another page (the viewer, through
`--page`, `--ready`, `--done` and `--result`) has not been dry-run.
