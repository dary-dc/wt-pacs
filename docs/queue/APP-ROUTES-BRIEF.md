# The app routes: where they stand and what follows

2027-01-02. For the session that coordinates the app routes and everything native. Written from the reviewed rows; nothing was run for it.
It replaces the older app-route entries in `docs/lines/coordination.md`, and `docs/lines/native.md` of this branch, which is from 2026-12-21.

## Read, in this order

1. `docs/app/README.md` on `claude/app-routes-joined-2-fix` (`750239f4b`): the routes, their results, the gaps, the owner's choices.
2. `docs/app/how-the-app-is-stacked.md`, same branch: processes, web views and toolkits from zero.
3. `docs/app/decision.md`, same branch: whether the network part should be native.
4. `docs/lines/app.md` on `claude/iphone-shell-relay-key-review` (`e8a1a4773`), its newest copy: the line's state, page by page.
5. `docs/transport/evidence/migration-by-the-system.md` on `claude/migration-what-decides-it` (PR 1105), §8: newer than all of the above and not in them.

## The goal

The reader's viewer in a phone app, Android and iPhone, going on across a network change, frames exact, no slower than the browser's viewer.
What is wanted now is a well explored direction, not a validated product: theory is the base; emulators, simulators and one Android phone check it.
**Whether to build an app is not decided.**

## Decided by the owner

* **Route A leads:** our page is kept whole and only the transport is native. One decoder, one painter, one set of screens; and nothing to port back
  when browsers can move a connection. B and C come after it, with their second decoder and painter stated as a cost.
* **The link inside the app:** shared memory first, then passed messages, then the app's own scheme; a socket only as the fallback. What counts is the
  link's cost over a whole series, not over one frame.
* **The baseline** is the page's own WebTransport inside the same app. Route A must at least equal it. Native HTTP/2, HTTP/3 and WebSocket are control arms.
* **Phones first**, computers second. Apple: the two latest versions, iOS 26 and 27. No iPhone or Mac is available, borrowed ones included: WebKit's source
  and the simulators answer for now.
* **Options are compared in one frame:** how it works, what is kept, written, gained and lost, what rules it out, Android and iPhone apart, and the
  viewer's features one by one. Costs are pieces of work, never counts of lines. Route C is called a "full rewrite".
* **A workaround is the last resort:** first reproduce without our code, then compare the documented ways.
* **Reconnect or move the connection: open.** It turns on how common each network change is.
* **Phone tests never touch the phone's own Chrome** (`com.android.chrome`): only Chrome Beta. Older cells in `docs/phone-rows/` still name it; do not run those as written.

## What is known

| | Android | iPhone |
| --- | --- | --- |
| route A, the whole page | runs, every frame exact (emulator; on the S23 with the loopback link) | runs, every frame exact (simulator) |
| the link | shared memory with its journal; the message port where that is missing | the app's scheme; iOS 27's named buffer cost the page's main thread 1.29 times as much (simulator, six rounds) |
| the page's process is killed | the app comes back (emulator) | the app comes back, also in the middle of a fill (simulator) |
| cost on a phone | one S23, loopback link: 0.90 of Chrome's peak memory, 1.05 of its processor at the fill's end; 1.01 and 1.01 of the page's own WebTransport | nothing measured |

Limits of that last row: the app was a debug build beside Chrome's release build, so it is no verdict against Chrome; one phone, one series of 56 frames,
and not the link that leads. Raw rows: `docs/phone-rows/raw/2026-12-27/route-a-cost/` and `docs/phone-rows/raw/2026-12-26/links-phone/`, on this branch.

**Do not quote** "1.21 times the memory and 1.82 times the processor" as route A's cost: in that run our QUIC client was not on the phone.
**Before quoting any figure,** check which process ran where, that the arms shared one network, and that the builds were alike.

Moving against reconnecting, in emulation only: with a new address, 0.11 to 0.16 s in favour of moving at Wi-Fi's return, not decided at 8 rounds
(`move-after-an-outage.md` §4.1, PR 968). PR 1105 adds that a client which stops sending after the change can lose the connection.

## State of the work

* No app-route row is queued or running. The last ones ended on 2026-12-28.
* **PR 1094** (`claude/app-routes-joined-2` into `claude/app-docs-gather`) gathers 19 reviewed PRs. Its review found one blocker, which **PR 1096** fixes; 1096 is reviewed.
* **PR 1095** (the iPhone lab app sends its key) is reviewed, and conflicts with 1096 in `docs/lines/app.md` only.
* The branch is 529 commits behind `claude/release-v0` and conflicts with it in about fifteen files, the downloader, the decoder and the session among them.
* The phone kit is built: artifact `route-a-phone-kit-2` of run 52317762382, kept until 2027-03-28. It has release builds and the leading link. No phone has run it.

## What follows, in order (accepted by the owner as the starting point, 2027-01-02)

1. **Merge, at the owner's word:** 1096 into 1094, then 1095 with its conflict solved, then 1094 into `claude/app-docs-gather`.
2. **Bring the decision page in step** with what came after it: PRs 1104 and 1105, and `move-after-an-outage.md`. One question: what must a client of ours do
   to survive each network change, and does the first version need to move at all? Theory; a cloud row and its review.
3. **Route A at 1, 4 and 10 GB.** Every result here is from a small series. What happens to the shared ring, the page's memory and the cost of the link at those
   sizes? Theory first. Read LARGE-SERIES-MAP's result before writing the row, so that nothing is asked twice.
4. **Wait for the ordered list before bringing the branch up to the release.** The list changes the messages, and so both the page's side of the link
   (`client/transport/ts/app-session.ts`) and our Rust part. One catch-up after LIST-DECISION-PAGE and the owner's answer, not two. LIST-ONLY-NATIVE-PORT covers the native client.
5. **The S23 run of the kit**, about 95 minutes, protocol in `docs/app/evidence/links-on-a-phone.md`. It answers route A's cost with the leading link, a release
   build, a long scroll and cine. Not for a cloud session: it needs the phone. The owner first says how much memory and battery is acceptable.

## Waiting for the owner

* The three merges above.
* Whether to build an app at all, once 2, 3 and 5 are answered.
* How an iPhone is reached; whether a product may rest on Android's shared-memory library, which is an alpha.
* **PR 796, the hand-off of the picture in Safari:** was held until two studies ended. They did: the freeze happens with none of our code, and in Safari the documented
  alternative shows nothing. 796 is the only way tried that works there, on virtual Macs.
* The names of the app's two processes. `docs/glossary.md` already has "app shell", "QUIC part" and "web view's process": rename, never add a second name.

## How to work from the cloud

* Coordinate only: research, runs and page edits go to rows, each with a blind review. The table is `docs/queue-measure-2026-12-22.md`; the rules are in
  `docs/queue/remote-coordinator.md`. A pushed row is started by the repository's starter; a cloud session cannot start one itself.
* The ordered list and the large series have their own sessions: read their results, do not edit their rows.
* The repository is public. From a device only the test's own rows go in: never a whole system log, a screenshot, a serial number, a network's name or
  address, or an account. Nothing about a deployment host, people or dates.
* Update this file in place before ending.
