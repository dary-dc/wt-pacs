# The page kept, on one iPhone: the cell's table, its kit and its commands

*Protocol written 2026-12-25 by the session that builds the kit, before any run on a phone or a simulator, and pushed
first (its commit is cited in §Dry run). Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured**
(behaviour on a simulator only), **not found**.*

## The decision

`docs/app/decision.md` §4 (on `claude/iphone-by-the-minute` at `44fec3bc3`) leaves iOS undecided until an iPhone is at
hand, and names what refutes the page kept there: "Refuted if an iPhone kills or freezes the page kept at a study's
peak, decodes too slowly on one thread for a reading pace, or the phone's memory ratio is far above the emulator's; then
iOS goes to no page, or waits for WebKit." Its §Owed 3 asks: "peak memory and any kill at a study's fill, the
single-threaded decode time a frame against Safari's on the same phone, the WebGL2 paint at steps and jumps, a return
after 30 s away." This page turns both into one sitting with one phone. It decides nothing until a phone runs it.

**The way.** No let phone reads the web content process's memory (`iphone-by-the-minute.md` §5, *source*, on
`claude/iphone-by-the-minute`), so the kit is built for **a borrowed iPhone (11 or newer, iOS 26 or 27) and a Mac with
Xcode** signed by a free Personal Team, and for nothing else. A let phone could run every visit but the memory's; the
kit does not try it.

## The table (written before any number is seen)

Three routes for iOS (decision.md §4's columns): **K**, the page kept (the network part native or not, the page decodes
and paints); **U**, the app painting under the page (the decoders and the paint native, the page transparent above
them); **N**, no web page. One outcome per row, each read on the page kept (the app arm) with Safari on the same phone
beside it. **A kill counts, never void**: a killed visit is the refuting outcome and stays out of every ratio.

| # | outcome on the phone | bound (the reader, `cell.py`) | leads to |
| --- | --- | --- | --- |
| 1 | **a kill** of the page kept, on either series, in any visit | the shell's note that its web content process ended, the page opened twice in one visit, or a visit's row never sent (§Kills) | **refutes K** on iOS for this phone: U next (the decoded frames leave the web process), N after it. Safari killed too on the same series: the browser's way back fails there as well, said beside it |
| 2 | **a freeze** at steps or at the return | a step's frame not painted within 20 s, or the view worker silent 10 s or more after a step, in any steps visit | **refutes K**: U next (a native paint does not wait on WebKit's). Safari frozen the same way: WebKit's on this phone, said beside it |
| 3 | **a stall** short of a freeze | the view worker's longest silence from the first step 2 s or more and under 10 s, or rounds that disagree | reported as it is, **nothing decided** (`features-by-route/probe.md` Protocol 4's *Neither*); a second sitting owed |
| 4 | **painted ≠ decoded** | any frame not exact by digest, or a read-back's worst \|Δ\| above 0, in a visit not killed | **K does not stand on this phone until its cause is named**: a fix row; if Safari shows it too, WebKit's paint on this GPU, and U is weighed |
| 5 | **too slow on one thread** | the page kept's median decode a frame (the overlay's) above **500 ms**, the steps' pace | **refutes K with one thread**: the page kept waits on an isolated page (WebKit) or U's native decoder |
| 6 | **memory far above the emulator's** | the page kept's web content peak ÷ Safari's above **1.50 ×**, median of the rounds on `dbts_a1` | **refutes "as the emulator"** (decision.md §4's ratio); U is measured next for its memory |
| 7 | **as the emulator** | that ratio **1.05 ×** or under, and none of 1–5 | **K stands on iOS for this phone** on every refutation §4 names; the choice between K, U and N goes back to cost and upkeep |
| 8 | **between** | that ratio above 1.05 and at most 1.50, and none of 1–5 | the phone's number replaces the emulator's in §4; nothing else moves |

The rows are read in order: the first that holds is the verdict, and every row that holds is printed.

**Where the bounds come from.** Rows 2 and 3: `features-by-route/probe.md` Protocol 4's bound, unchanged ("all 7 steps
after the restore paint, and the view worker's longest silence from the first of them is under 2 s"; "a view-worker
silence of 10 s or more after a step" fails; on `claude/app-features-by-route`), and `viewer-in-app-shell.md`'s 20 s a
step. Row 5: the steps' pace, one step every 500 ms (`held_asks.py`'s `EVERY`), as the reading pace; a frame that takes
longer to decode on the only thread cannot keep up with it (*theory*). Rows 6–8: on the emulator, Chrome ÷ the page kept
was 1.01–1.05 × (`client-cost-emulated.md`, *measured*, unreviewed), so the page kept ÷ the browser is about 1.0; 1.05 is
the emulator's edge, and 1.50 keeps the 0.45 margin the Android table keeps above its worst round (2.05 against 2.5,
`client-cost-emulated.md` §On a phone) (*derived*). The emulator's page kept ÷ Compose (1.90 ×) cannot be read on an
iPhone: no native viewer exists for iOS, so the browser is the iPhone's only second arm.

**Reported with no bound**, deciding nothing yet: the page kept's own web content peak against the phone's memory; the
sum of each arm's processes (the app or Safari, and WebKit's GPU and network processes started in the visit); Safari's
decode a frame beside the page kept's; the jump's paint; the fill's time; the return's.

**Predictions** (*theory*, this row's): no kill on `dbts_a1`; on `dbts_b_max` not predicted. No freeze on a phone's GPU
(the hold of `safari-draws-the-release.md` was a runner's virtual GPU). Every frame exact. Decode a frame on one thread
under 500 ms (the simulator's figures are not a phone's, so this is a guess). The ratio near 1.0: the same engine, the
same page and client.

## The arms and the visits

**The page.** The product's viewer in the shell's fallback form (`viewer-in-app-shell.md` §The fallback form): the
product's `ts` client dials `series-server` on the Mac at its address, WebTransport first, its WebSocket after. **Both
arms run the same client to the same server**, so the arms differ by their web view only:

* **app**: `lab/viewer-shell/ios/Shell.swift`, the page from the app's bundle on `viewer://app/`, not cross-origin isolated;
* **Safari**: the same tree served by `server/dev-server.py` over https on the Mac's address, isolated by its headers.

Two lab parts, applied by the kit to a scratch work tree and never committed applied: `lab/redial-after-drop/beats.sh`
(each worker's beats, as Protocol 4) and one `<script type="module">` for `lab/viewer-shell/ios/cell.js`, which runs the
visit and posts its row to the Mac (`cell_report.py`). The page's start-up guard is relaxed as on this branch.

**The visits**, per arm, per round:

1. **fill**: `?check=1`, the viewer check as `viewer-in-app-shell.md` §The visits (a fill, exactness, a held step, a
   window change, two asks, four read-backs against a CPU paint); the row is the check's result.
2. **steps**: `?preset=on-demand&overlay=1`: frame 1 painted, then 14 steps forward one every 500 ms, then a jump to
   the last frame; each step's `#number` and the overlay's decode time of the frame shown; the beats; then the app sent
   away for **30 s** (the Settings app opened, then the arm opened again) and, back, the middle frame asked: painted
   within 20 s.

**Order.** Rounds of `dbts_a1` (5) then `dbts_b_max` (3, a study's peak). In each round the two arms in an order seeded
by 1225 + round; each arm's two visits back to back; the app reinstalled and Safari's data for the address cleared before
each arm's fill.

**Memory.** On the phone, Instruments' Activity Monitor (`xcrun xctrace record --template 'Activity Monitor'
--all-processes`) across each visit; the arm's processes are those not alive before it (as `client-cost-emulated.md`'s
`arms_own`), and the page's is the ~~newest~~ `com.apple.WebKit.WebContent` among them with the largest peak (*amended*, below). Its physical footprint's peak is the
figure. On the simulator, the host's `ps` resident size of the same processes, behaviour only.

**Kills.** (a) The shell's `webViewWebContentProcessDidTerminate`, which posts a row and reloads the page; (b) a page
that says hello twice under one visit's token (Safari reopens a tab whose process ended); (c) a visit with a hello and no
row by its deadline. After the sitting, any `JetsamEvent` report the phone holds is copied and listed beside them.

**Amended 2026-12-25, after the simulator's first whole run (51802372683, behaviour only) and before any phone run.**
Three things that run showed of the kit, none of the table's bounds moved: (1) *the page's web content process is the
arm's new one with the largest peak*, not the newest: Safari starts spare web content processes of its own, and the
newest was one of them (150 MB against its arm's 1383 MB summed); (2) *a step's frame is the one `#number` names just
after the key*, as `paint-steps.js` reads it, and a key the page did not take voids the visit: the first run counted from
an assumed frame and read every step 500 ms late; (3) *away is the page's own hidden time, at least 30 s*: the Mac's
30 s gave the page 26–27 s hidden, so the Mac now waits 33 s and a shorter away voids the return.

**Amended again 2026-12-25, after the second whole run (51806365930, behaviour only) and before any phone run.** Row 2's
bound read on what the steps owe, as Protocol 4 reads it: *the frame owed when the steps stop* (the last step's), the
jump's and the return's frame each painted within 20 s, and the silence; a step the next one overtook and never painted
is counted as *skipped*, deciding nothing (on `dbts_b_max` the simulator painted 10 of 14 steps a frame of 27 MB, the
others overtaken). Row 4 on `dbts_b_max` reads the page's window: every frame received exact, and a read-back past the
window ("never arrived") is not a fault there (`client-cost-emulated.md` §On a phone's own amendment). The steps begin
~~2 s after frame 1~~ once the page shows its slider (*corrected after run 51814722911*, where 2 s was not enough on one
load): a key 58 ms after frame 1 was not taken, the next 500 ms later was (both arms); the page adds its keys in the task
that shows the slider (`client/viewer/viewer.js`), and FIRST-KEY-AFTER-PICTURE-FIX is queued for it. A void
visit (a key not taken, an away under 30 s, no hello) is reported and not counted; a kill is never void.

## Fixtures and limits (stated before any run)

`dbts_a1` (56 frames of 1142 × 1785, 12-bit, HTJ2K with digests) and `dbts_b_max` (53 × 3328 × 4096), both from
`scripts/demo-series.sh`; one view of one study at a time; the page holds at most 256 MiB of decoded frames, so on
`dbts_b_max` its peak is its window's (`client-cost-emulated.md` §On a phone). One phone is one memory limit (an
iPhone 11 answers for the smallest on iOS 26, not the most common). The Mac's Wi-Fi is the network; no change of network.
A finger is not driven (keys, the slider and the wheel are). Instruments samples: its peak is a sample's, not the true
one. A simulator's run is behaviour only: its WebKit, paint and memory are the Mac's, and no time or memory from it is a
phone's.

## The kit

`lab/viewer-shell/ios/`, the shell that exists, not a new app:

| file | what |
| --- | --- |
| `cell.sh` | the sitting: serves, builds and installs the shell, runs every visit of every round on a phone (`DEVICE=`) or a simulator (`SIM=`), samples memory, writes `rows.jsonl` |
| `cell.js` | the page's half: runs a visit, posts its row |
| `cell_report.py` | the Mac's end of the rows: https, one line a POST |
| `cell.py` | the reader: rows to the table's verdict |
| `cell_test.py` | the reader against made rows: each outcome reached |
| `sign.sh` | the shell signed for a phone with the owner's Personal Team, found on the Mac at run time |

No secret, no signing identity and no address is in the repository: the team, the phone and the Mac's address are
given to the commands at run time.

## By hand: what the owner does, step by step

*Theory until a phone has run it: the simulator's dry run (§Dry run) runs every step but 1–6 and the phone's own
commands (`devicectl`, `xctrace` on a device, `sign.sh`).* Needs: an iPhone 11 or newer on iOS 26 or 27 and its cable;
a Mac with Xcode 26 or newer and its iOS platform, Homebrew, an Apple Account; one Wi-Fi for both that lets its devices
reach each other. About two hours with the phone unlocked (*derived* from the deadlines: 16 arm-rounds, each a fill of at
most 10 min and steps of about 2 min; not timed on a phone).

1. **The Mac's tools**, once:
   ```bash
   brew install coreutils gnu-sed openssl@3 rustup
   export PATH="$(brew --prefix coreutils)/libexec/gnubin:$(brew --prefix gnu-sed)/libexec/gnubin:$PATH"
   git clone https://github.com/dary-dc/wt-pacs.git && cd wt-pacs && git checkout <the kit's commit, §Dry run>
   rustup toolchain install 1.97.0 --profile minimal && rustup default 1.97.0
   python3 lab/safari-session/macos_build.py
   # Linux's TCP_USER_TIMEOUT has no macOS call: the same swap as the macOS lab jobs (iphone-cell-kit.yml)
   sed -i 's/SockRef::from(&listener).set_tcp_user_timeout(Some(USER_TIMEOUT)).context("TCP_USER_TIMEOUT")?;/let _ = USER_TIMEOUT;/' server/src/transport/websocket.rs
   cargo build --release --no-default-features -p series-server
   (cd lab && cargo build --release -p loopback-relay)
   bash client/transport/ts/build.sh --product
   ```
2. **The series**: the `demo-series` artifact of the dry run's workflow run (its page on GitHub, *Artifacts*), unpacked
   into `demo/`, then `(cd demo && sha256sum -c SHA256SUMS)`; or made again with `scripts/demo-series.sh demo dbts_a1 dbts_b_max`.
3. **The phone for development**: cable it, tap *Trust*; in Xcode › Settings › Accounts add the Apple Account (a
   *Personal Team* appears); on the phone Settings › Privacy & Security › Developer Mode on, restart. **The profile**: in
   Xcode, File › New › Project › iOS › App, any name, a bundle identifier of your own (`BUNDLE` below, say
   `net.wtpacs.viewershell.<initials>`), team the Personal Team; pick the phone and Run once; on the phone Settings ›
   General › VPN & Device Management › trust the developer; delete that app from the phone. `sign.sh` finds the profile
   by `BUNDLE`.
4. **The phone's and the Mac's names**: `xcrun devicectl list devices` gives the phone's identifier (`DEVICE`);
   `ipconfig getifaddr en0` the Mac's Wi-Fi address (`ADDR`). Neither is written anywhere in the repository.
5. **The run's authority on the phone**, once: `OUT=$PWD/out/phone lab/viewer-shell/ios/cell.sh --authority` prints
   `out/phone/cert/ca.pem`; AirDrop it to the phone, then Settings › General › VPN & Device Management › install it, and
   Settings › General › About › Certificate Trust Settings › full trust on for *wt-pacs iPhone cell*. Its key stays in
   `out/phone/cert/` on the Mac; delete the profile from the phone after the sitting.
6. **The phone for the sitting**: charging; Auto-Lock *Never* (Settings › Display & Brightness); other apps closed;
   Safari's tabs closed. The Mac: let `python3` and `series-server` take incoming connections when the firewall asks.
7. **The sitting**:
   ```bash
   DEVICE=<id> ADDR=<address> BUNDLE=<bundle id> OPENSSL="$(brew --prefix openssl@3)/bin/openssl" OUT=$PWD/out/phone \
     lab/viewer-shell/ios/cell.sh demo/dbts_a1.sbnd demo/dbts_a1.metadata.json demo/dbts_b_max.sbnd demo/dbts_b_max.metadata.json
   ```
   At the shell's first launch the phone asks to find devices on the local network: *Allow*. If Safari does not open by
   itself, the command prints the address to open and waits for Enter. Touch nothing else until it prints its verdict.
8. **Kills the phone kept**: Settings › Privacy & Security › Analytics & Improvements › Analytics Data, each
   `JetsamEvent-<date>` of the sitting's hours, shared to the Mac into `out/phone/jetsam/`.
9. **The verdict and the rows**: `python3 -I lab/viewer-shell/ios/cell.py out/phone` prints the table's verdict. To
   keep the rows, take the address out first, then commit only these:
   ```bash
   sed -i "s/$ADDR/ADDR/g" out/phone/reports.jsonl
   mkdir -p docs/app/evidence/iphone-cell/phone-<date> && cp -R out/phone/visits.jsonl out/phone/reports.jsonl out/phone/mem \
     out/phone/jetsam docs/app/evidence/iphone-cell/phone-<date>/
   ```
   The `.trace` files hold every process on the phone: they stay on the Mac. If `cell.py` cannot read one (its
   reading of Instruments' export is not dry-run: a simulator has no Activity Monitor service, §Dry run), open it in
   Instruments, Activity Monitor, and write the largest *Memory* of the visit's new `com.apple.WebKit.WebContent` processes
   into `mem/<token>.tsv` as two lines, `0 0 0 none` then `1 1 <bytes> com.apple.WebKit.WebContent`.

## Dry run on the simulator (2026-12-25, behaviour only)

*Measured, behaviour only: no time or memory below is a phone's.* Workflow `iphone-cell-kit.yml`. The protocol was
pushed at `f223a8aff` before any run. Each run's rows are in [`iphone-cell/`](iphone-cell/), one folder per run. Setup
runs, reported and not counted: 51802372683 (`ee9923c12`) and 51806365930 (`2ba730fc0`); each moved the kit, never a
bound (the two amendments above).

*Fixture:* a `macos-26` runner (macOS 26.7.3, arm64), Xcode 26.6, an iPhone 16 simulator on **iOS 26.5**. The newest
runtime the runner has is iOS 26.5 itself (26.2 and 26.4 are there too), so the "newest" leg ran nothing more
(`same.txt`). One round of each series, `dbts_a1` and `dbts_b_max`. The server, the pages and the reports are all on the
runner's loopback.

| run, commit | the sitting whole | altered digest | web process stopped 25 s | web process killed |
| --- | --- | --- | --- | --- |
| 51814722911, `5d2278984` | 8 of 8 visits; none reached: Safari's page opened twice by the kit's own retry (a kill, as the reader must count it) | **row 4** | **row 2** (silence 25.23 s) | **row 1** (the shell's note) |
| 51823209339, `90b29d995` | 8 of 8; **row 7** (0.96 ×; a simulator's, not a phone's) | **row 4** | missed: the newest web process was a spare one, not the page's | **row 1** |
| 51833092367, `a6b3328b8`, its rows read again by `cell.py` at the PR's tip | 8 of 8; **row 7** (1.02 ×) | **row 4** (the fill stopped at 25 of 56: the reader at the run's commit took it for the page's window, fixed after) | **row 2** in both arms | **row 1** in both arms |

* Every fill that was not altered was exact: `dbts_a1` 56 of 56 with each read-back's worst |Δ| 0, and `dbts_b_max` the
  page's window of 9 of 53, each exact. Unstopped steps froze nothing (longest silence 0.14–1.49 s). The return's frame
  was painted after the page was hidden for at least 30 s. Some of Safari's aways fell short (13.7–29.4 s hidden) and were
  voided, so the Mac now waits 40 s.
* **After the last run** the sampler and the fault read `ps -ww`: without it `ps` cut a long simulator path, and two
  visits of 51833092367 lost their memory reading. Its run on the tip is CI's, not read here.
* **Not dry-run**, so *theory* until a phone runs it: `devicectl`, `sign.sh`, the local network prompt, the authority on
  a phone, the Wi-Fi, and **the memory's reading**. Instruments' Activity Monitor refused the simulator ("Activity
  monitoring service not available on this device", `xctrace.txt`), so `cell.py --xctrace` has never read a real
  export; §By hand step 9 says how to read a trace by hand if it cannot.
* **Seen on the way** (behaviour): the user agent says "iPhone OS 18_7" on iOS 26.5; Safari starts spare web content
  processes; a key right after frame 1 is not taken (FIRST-KEY-AFTER-PICTURE-FIX, queued); with one frame's digest
  altered, the fill stopped at 25 of 56 in one run and reported the frame not exact in another.

## For the owner, in plain words

The question is whether our page, kept inside an iPhone app, holds up on a real iPhone. Does the phone kill it for
memory, freeze its paint, decode too slowly, or use far more memory than Safari does with the same page? Each of these
answers now has a line in a table, written before any number, and each line says which way the app goes: keep the page,
let the app paint under it, or drop the page. The kit that answers it is our existing test app plus Safari as the
yardstick, run from a Mac with one command. On the simulator it ran from start to end, and three faults made on purpose
(a wrong frame, a frozen page, a killed page) each landed on the right line. No phone has run it yet. What it needs is a
borrowed iPhone, a Mac with Xcode and a free Apple sign-in, and about two hours. Nothing has to be paid for. §By hand
lists every tap and command. One part could not be tried without a phone: reading the page's memory from Instruments.
If that step fails, the page says how to read the number by hand.
