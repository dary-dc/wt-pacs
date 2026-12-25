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

**The way** (*corrected 2026-12-25*, the owner's 16:35 word: "a borrowed iPhone and a Mac are not an option"; it read
"built for a borrowed iPhone and a Mac … and for nothing else"). The kit runs on **GitHub's macOS runners, on the iOS
simulator**, with nothing at hand. There it decides **rows 1–4, as behaviour** (a kill, a freeze, a stall, painted ≠
decoded), shown by the faults made on purpose (§Dry run); **rows 5–8 need a phone** (a decode time and a web content
peak are the runner's on a simulator, §Fixtures), and the reader does not read them on any row whose `device` is not
`phone`. **A free cloud trial** is the only phone in reach. By `iphone-by-the-minute.md` §2 (*source*, on
`claude/iphone-by-the-minute`): AWS Device Farm's one-time 1,000 device minutes (iOS 26 or 27 not found on its pages),
BrowserStack's 30 + 100 min, Sauce Labs' 60 min. On one it could answer **at most rows 1, 2, 4 and 5** (row 3 decides
nothing anywhere), **never 6–8**: no service reads the web content process's memory (N4). It needs what the kit does
not have, a build the service re-signs and a driver it runs (XCTest), with the rows coming back through the service;
it is built only on the owner's word, the account being theirs (§By hand).

## The table (written before any number is seen)

Three routes for iOS (decision.md §4's columns): **K**, the page kept (the network part native or not, the page decodes
and paints); **U**, the app painting under the page (the decoders and the paint native, the page transparent above
them); **N**, no web page. One outcome per row, each read on the page kept (the app arm) with Safari on the same phone
beside it. **A kill counts, never void**: a killed visit is the refuting outcome and stays out of every ratio.

| # | outcome on the phone | bound (the reader, `cell.py`) | leads to |
| --- | --- | --- | --- |
| 1 | **a kill** of the page kept, on either series, in any visit | the shell's note that its web content process ended (read first, hello or not), the page opened twice in one visit, or a visit's row never sent (§Kills) | **refutes K** on iOS for this phone; then iOS goes to no page, or waits for WebKit (§4). Safari killed too on the same series: the browser's way back fails there as well, said beside it |
| 2 | **a freeze** at steps or at the return | a step's frame not painted within 20 s, or the view worker silent 10 s or more after a step, in any steps visit | **refutes K**; then iOS goes to no page, or waits for WebKit (§4). Safari frozen the same way: WebKit's on this phone, said beside it |
| 3 | **a stall** short of a freeze | the view worker's longest silence from the first step 2 s or more and under 10 s, or rounds that disagree | reported as it is, **nothing decided** (`features-by-route/probe.md` Protocol 4's *Neither*); a second sitting owed |
| 4 | **painted ≠ decoded** | any frame not exact by digest, or a read-back's worst \|Δ\| above 0, in a visit not killed | **K does not stand on this phone until its cause is named**: a fix row; if Safari shows it too, WebKit's paint on this GPU, said beside it |
| 5 | **too slow on one thread** | the page kept's median decode a frame (the overlay's) above **500 ms**, the steps' pace | **refutes K with one thread**; then iOS goes to no page, or waits for WebKit (an isolated page, §4) |
| 6 | **memory far above the emulator's** | the page kept's web content peak ÷ Safari's above **1.50 ×**, median of the rounds on `dbts_a1` | **refutes K** ("far above the emulator's", §4); then iOS goes to no page, or waits for WebKit |
| 7 | **as the emulator** | that ratio **1.05 ×** or under, and none of 1–5 | **K stands on iOS for this phone** on every refutation §4 names; the choice between K, U and N goes back to cost and upkeep |
| 8 | **between** | that ratio above 1.05 and at most 1.50, and none of 1–5 | the phone's number replaces the emulator's in §4; nothing else moves |

The rows are read in order: the first that holds is the verdict, and every row that holds is printed. The last column
is `decision.md` §4's way, word for word where §4 has one (*corrected 2026-12-25*: it sent rows 1, 2, 5 and 6 to U, the
app painting under the page, which §4 does not name; the review's B2).

*Theory, the kit's, for the owner and not §4's:* after rows 1, 2 and 6, U may fit better than no page, since the
decoded frames and the paint then leave the web content process and its memory; after row 5, U's native decoder needs
no isolated page. §4 does not weigh U against N there; changing that is the owner's choice.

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
`dbts_b_max` its peak is its window's (`client-cost-emulated.md` §On a phone). One phone, if one ever runs it, is one
memory limit. The Mac's Wi-Fi is the network; no change of network.
A finger is not driven (keys, the slider and the wheel are). Instruments samples: its peak is a sample's, not the true
one. A simulator's run is behaviour only: its WebKit, paint and memory are the Mac's, and no time or memory from it is a
phone's.

## The kit

`lab/viewer-shell/ios/`, the shell that exists, not a new app:

| file | what |
| --- | --- |
| `cell.sh` | the sitting: serves, builds and installs the shell, runs every visit of every round on a simulator (`SIM=`; `DEVICE=`, a phone on a Mac's cable, is untried), samples memory, writes `rows.jsonl` |
| `cell.js` | the page's half: runs a visit, posts its row |
| `cell_report.py` | the Mac's end of the rows: https, one line a POST |
| `cell.py` | the reader: rows to the table's verdict; rows 5–8 read only on rows whose `device` is `phone` |
| `cell_test.py` | the reader against made rows: each outcome reached |
| `sign.sh` | the shell signed for a phone with a Personal Team: the removed way's, untried |

No secret, no signing identity and no address is in the repository: the team, the phone and the Mac's address are
given to the commands at run time.

## By hand: what the owner does, step by step

*Corrected 2026-12-25*: the nine steps for a borrowed iPhone and a Mac are removed (the owner's 16:35 word); they are in
git at `388078c0f`. Nothing needs a phone or a Mac at hand.

1. **On GitHub's simulators**: nothing. A push to `claude/iphone-cell-kit` outside `docs/` runs `iphone-cell-kit.yml`;
   its page on GitHub, *Artifacts*, holds the rows, and `python3 -I lab/viewer-shell/ios/cell.py <a run's folder>`
   prints the rows 1–4 that hold and "rows 5–8: not a phone's: not read". Free: a public repository's runners.
2. **On a free cloud trial**, only on the owner's word: the owner opens the trial (the account is theirs) and says so;
   a row then builds the re-signable build and the XCTest driver, and states before any run which of rows 1, 2, 4 and
   5 the trial's minutes reach. Rows 6–8 stay open whatever the trial gives.

`cell.sh`'s `DEVICE=` path, `sign.sh` and `cell.py --xctrace` are the removed way's and were never run on a phone;
they are kept untried, and no step above uses them.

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
| 51823209339, `90b29d995` | 8 of 8; none of rows 1–4 (the ratio 0.96 ×, printed then as row 7, is a simulator's and no longer read) | **row 4** | missed: the newest web process was a spare one, not the page's; the faults step failed the job | **row 1** |
| 51833092367, `a6b3328b8`, its rows read again by `cell.py` at `02cbe109b` | 8 of 8; none of rows 1–4 (1.02 ×, no longer read) | **row 4** read again; at the run its faults step printed "fault alter: row 4 NOT reached" and the job failed (the fill stopped at 25 of 56 and the reader at `a6b3328b8` took it for the page's window); the reader changed at `02cbe109b` and the rows were re-read | **row 2** in both arms | **row 1** in both arms |
| 51843741653, `500455b8e` (the reader that reads rows 1–4 only on a simulator; the job green) | 8 of 8, every memory read; none of rows 1–4; Safari's `dbts_b_max` steps page reloaded during its away (a second hello, no return: a kill of Safari's tab, the yardstick's, not the page kept's) | **row 4** | **row 2** | **row 1** |

* Every fill that was not altered was exact: `dbts_a1` 56 of 56 with each read-back's worst |Δ| 0, and `dbts_b_max` the
  page's window of 9 of 53, each exact. Unstopped steps froze nothing (longest silence 0.14–1.49 s). The return's frame
  was painted after the page was hidden for at least 30 s. Some of Safari's aways fell short (13.7–29.4 s hidden) and were
  voided, so the Mac now waits 40 s.
* **After the last run** the sampler and the fault read `ps -ww`: without it `ps` cut a long simulator path, and two
  visits of 51833092367 lost their memory reading; 51843741653 read all eight.
* **Not dry-run**: the removed way's `devicectl`, `sign.sh` and the memory's reading by Instruments, which refused the
  simulator ("Activity monitoring service not available on this device", `xctrace.txt`).
* **Seen on the way** (behaviour): the user agent says "iPhone OS 18_7" on iOS 26.5; Safari starts spare web content
  processes; a key right after frame 1 is not taken (its fix is queued); with one frame's digest
  altered, the fill stopped at 25 of 56 in one run and reported the frame not exact in another.

## For the owner, in plain words

The question is whether our page, kept inside an iPhone app, holds up on a real iPhone: does the phone kill it for
memory, freeze its paint, decode too slowly, or use far more memory than Safari does with the same page? Each answer
has a line in a table, written before any number, and each line now says what the design decision says: if the page
fails, iOS goes to no page, or waits for Apple's WebKit to improve. The kit runs by itself on GitHub's free iPhone
simulators, with no phone and no Mac at hand. There it can show the first four lines (a kill, a freeze, a stall, a
wrong picture), and three faults made on purpose each landed on the right line. It cannot say how fast a phone decodes
or how much memory the phone uses: a simulator borrows the computer's, so the reader no longer prints those lines for a
simulator's run. A free trial on a cloud phone service could add the decode time, never the memory, since no such
service reads the web page's memory; that needs your account and your word, and nothing is built for it until then.
One thought of ours, not the decision's: if the page fails, painting under the page may fit better than no page; that
choice is yours.
