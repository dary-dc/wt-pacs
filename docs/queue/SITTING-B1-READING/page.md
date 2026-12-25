# SITTING-B1-READING: the browser's recovery after a lost Wi-Fi, and `D_os`, read from the committed rows

2026-12-25, nothing run, no product change. *Given*: `docs/queue/PHONE-SITTING-B1-2026-12-25.md` §Result and
`docs/phone-rows/raw/2026-12-25/phone-sitting-b1/`. *Fixtures and limits*: one phone (Android 16, SDK 36), Chrome Beta
161.0.8219.7, one series (`dbts_b1-q8-g8`, frames of 464 kB, 449–472), home Wi-Fi to LTE, one place, one evening; server
images and client `f238db911`, driver `0863c6284`. 24 valid cell-O opens (14 *nearby*, 10 *on demand*) and B2's 28 Wi-Fi
losses. The polls are 125 ms apart (the driver asks every 0.1 s; a poll takes about 25 ms). **Neither reading below was
pre-registered**: both definitions were chosen after the rows were seen (the brief). Labels: *source* (quoted verbatim),
*measured* (a committed row), *derived* (arithmetic on rows or sources), *theory* (follows from code or sources, not checked).

How to rerun: `python3 read.py <0863c6284's lab/phone> <raw>/rows-o.jsonl` (output `read.txt`) and
`python3 notice.py <0863c6284's lab/phone> <raw>` (`notice.txt`); both import the driver's own functions (`void`,
`around_loss`, `page_clock`), so the loss, its error and the valid set are the driver's. Times are from the loss (the middle
of Wi-Fi's address removals, the driver's `loss_ms`), median (range); the loss's own error is ±68 ms (52–120) in *nearby*,
±78 (52–93) on demand, and comes on top of every B1 figure.

## 1. The recovery: which rise of `view.bytes` is the new connection's

**What can raise the counter** (*source*, `client/transport/downloader.js` at `f238db911`): `view.bytes` is
`arrivals.bytes`, raised only in `arrived()`, when a **whole frame** is in (l. 277–283), on whatever session is adopted.
After a loss the downloader ends the old session (`sessionEnded`, which the page records as a `closed` or `silent` break,
l. 671–679) **before** it dials again (`resume()`: `retire()`, then `connect()`, l. 732–745). So a rise can come from
(a) a frame whose last bytes were already on the phone, delivered on the old session, or (b) the new session's first frame;
(b) cannot come before the page's old session has ended, nor before a network exists to dial on.

**What the rows show** (*measured*, the report's `breaks`, on the page's clock, the same clock as the polls' `view.at`, so
no join error between them):

| from the loss, ms | *nearby* (14) | *on demand* (10) |
| --- | --- | --- |
| the poll that read the **first rise** | −20 (−75 to 23) | −29 (−58 to 3) |
| the old session ended (`closed`) | 81 (−21 to 142), 13 of 14; the 14th `silent` at 2941 | 97 (−16 to 141) |
| the page's `offline` | 98 (30–140) | 79 (52–134) |
| the page's `online` and `type cellular` (same ms) | 281 (204–331) | 254 (201–293) |
| the poll before the **next rise** | 1412 (726–3527) | 1423 (881–2645) |
| the poll that read the **next rise** | 1538 (852–3650) | 1549 (1005–2770) |

* The first rise is read before the page's `online` in 24 of 24, and no later than the old session's end in 22 of 24; in
  the other two it is read 10–14 ms after `closed` while its poll before was 171 ms or more before it. With no network on
  the page yet, it cannot be a new session's frame: **the first rise is the old path's last frame** (*derived* from the
  code above and these rows). The sitting's 56 ms (5–90) is that rise's poll return less the earliest address removal.
* The next rise is read after the old session's end and after `type cellular` in 24 of 24. **No row shows the new
  connection itself**: the report carries no dial and no session id (the downloader keeps `resumedAt`, l. 744, and hands it
  to the controller's telemetry, but `reportOf` does not put it in the report), and the sitting committed no server log.
  That it is the new connection's is *derived* from the code (only an adopted session delivers, and the old one had ended)
  and from the one network then up (Wi-Fi came back 12 s after the command, the driver's `WIFI_BACK_S`).
* **Chosen: the next rise**, because the number is for "when a new connection first delivers" (the brief), and the first
  rise is shown not to be one. Both, as the sitting gave them (the poll's return less the loss's middle, host clock; `read.py`
  reproduces both to the ms): first rise **56 ms (5–90)** *nearby*, 52 (13–85) on demand; next rise **1552 ms (863–3662)**
  *nearby*, **1560 (1016–2782)** on demand. Each is an upper bound: the frame came in after the poll before it, up to one
  poll step (about 125 ms) earlier, ±68 ms for the loss.

**What would prove the path, and the native arms' same end.** On the page, a report field per dial (below, §3) gives the
session; the path itself needs the server's log for that session, its peer address on the mobile network (masked when
committed): the next run should commit both. The native arms must end at the same moment: **the first whole frame
completed on the new connection** (not its first byte, not the handshake), timed from Wi-Fi's address removal in the same
phone's events. *FV*'s band (`docs/native/evidence/first-version.md` §2 on `claude/native-first-version` `377388818`,
0.32–0.74 s + `D_os`) is for a 262 144 B frame; for these 464 kB frames add up to one round trip of slow start: about
0.37–0.85 s + `D_os` (*theory*, one doubling of the window, `R` 49–111 ms as *FV* takes it).

**Where the two readers cannot see the same moment.** The page's moment is the poll that reads the counter after the frame
completed in the worker: late by 0 to one poll step, about 63 ms on average (*derived*), plus the browser's delivery from its
QUIC stack to the worker (*unknown*). A native client stamps the read on its own socket. Polled the same way, the bias goes;
quoted raw, **it favours the native arm** by up to 125 ms.

**The one-or-two-frames rule over the whole range** (*derived*, `P` = 0.937 s, a frame `k` ahead covers a wait of `k · P`):
the next rise needs `k` = 1 in 2 of 24 opens, 2 in 14, 3 in 6, 4 in 2. *FV*'s band, recomputed for this frame size, keeps
`k` = 1 across its whole range with the registered `D_os` (0.85 + 0.049 = 0.90 s < 0.937; *theory*, not run).

## 2. `D_os`: what "to 52" is, and which line counts

*Source*, AOSP `platform/packages/modules/Connectivity` `main` at `2519a78731526d2eb20ae8812acdcab6ef7a09b6`, fetched
2026-12-25 (`service/src/com/android/server/ConnectivityService.java` sha256 `2cca74235bee`;
`staticlibs/netd/binder/android/net/INetd.aidl` sha256 `e0c36c970cb5`):

> `The unreachable network is used to reject traffic. Any attempt to use it will fail` / `with ENETUNREACH.` /
> `const int UNREACHABLE_NET_ID = 52;` (INetd.aidl)

> `// This NAI is a sentinel used to offer no service to apps that are on a multi-layer` / `// request that doesn't allow
> fallback to the default network. It should never be visible` / `// to apps.` … `mNoServiceNetwork = new
> NetworkAgentInfo(null,` / `new Network(INetd.UNREACHABLE_NET_ID),` (ConnectivityService.java)

> `if (null == bestNetwork && isDefaultBlocked(nri)) {` / `// Remove default networking if disallowed for managed default
> requests.` / `bestNetwork = mNoServiceNetwork;` (the reassignment), and `log("Switching to new default network for: " +
> nri + " using " + newDefaultNetwork);` (`makeDefault`)

So "to 52" is the no-service sentinel: other apps' multi-layer per-app requests (in the masked line, a `TRACK_DEFAULT` and
then a `SATELLITE` request, uids of other apps) parked on "no network" while nothing satisfies them. It is not a decision
about the phone's default and no app sees it. The phone's own request (`callbackRequest: 1`) moves only to a real network
(56 of 56, the sitting). *Scope*: AOSP main, not the phone's own build: that the phone runs this code is *theory*.

**Which line starts the wait a reader feels: neither.** The reader's wait starts at the old path's end, Wi-Fi's address
removal (B1's loss, and the app's `onLost` 12 ms before the "to 52" line). `D_os` is *FV*'s "the time from the OS's decision
to the app hearing it", and the decision for the app's network is the own-request line: **`D_os` = 0.018 s (0.011–0.049)**,
28 values (*measured*, the stamps to the ms). The 0.13 s before it (0.100–0.212) is the OS's switch, `S` in *FV*, already
in its band: counting `D_os` from "to 52" counts it twice. On this phone (*measured*, B2, phone clock): Wi-Fi's address gone
to the own switch line 0.164 s (0.088–0.232), to the app's `onAvailable` 0.187 s (0.108–0.251).

`k` for both, over the whole range (*derived*): from the own line, `k` = 1 in 28 of 28 (0.74 + 0.049 < 0.937); from
"to 52", 0.152 s (0.118–0.227), `k` = 2 for the 3 of 28 over 0.197 s at *FV*'s top, `k` = 1 elsewhere.

## 3. Where the 1.55 s goes (*nearby*; on demand alike)

| part | from the loss, ms | label | a native transport | our page, with a change |
| --- | --- | --- | --- | --- |
| the OS names mobile data the default, the app hears it | 187 (108–251) after B2's address-gone stamp | *measured* | pays it | pays it |
| the page hears it (`online`) | 281 (204–331), **37 ms (27–50) after the app's `onAvailable`**, ±33 ms (the clock check's half spread and the page join) | *measured*, the gap *derived* | does not pay the 37 ms | no change found |
| the old session ends | `closed` at 81 (−21 to 142), before the network, in 23 of 24; `silent` at 2941 in 1 (the 3 s stall from the last frame) | *measured* | does not wait for it: it dials on `onAvailable` (*FV* §1) | the 1 silent case: a move to a new network ends it (below) |
| the wait before the dial, the dial, the first frame | 1278 (586–3374) from `type cellular` to the poll of the next rise (an upper bound, up to 125 ms) | the sum *measured*; the split **unknown** | the dial `R`, the ask `R`, `X(F)`: 0.29–0.62 s (*theory*, §1) | *unknown* until the dial is timed |

* The one clean dial on a settled network: the silent session's, `silent` at 2941 to the next rise read at 3650, **0.71 s**
  (one open, ±125 ms): a dial and a first 464 kB frame on this LTE (*measured*, n = 1). The fastest from `type cellular` was
  0.59 s. The other 23 take 0.59–2.50 s from the page's notice: what the extra is, the rows cannot tell. *Theory*, two
  candidates from the code: the dial started at the close with no network up is refused at once, and the wait after it
  ends at the network's arrival (`redial-after-a-drop.md` §5), so the whole gap is the dial and the frame; or that first dial
  is still in flight when mobile data arrives and is dead to it (§4 step 3), and the next dial waits for its end.
* **The field that would tell it next time**: a `dial` record in the report's `breaks`, each dial's start, end and outcome
  (refused, timed out, adopted), from which `resumedAt` follows; with the server's session log beside it, it also proves the path.
* A frame after the first: the next frame was read 248 ms (124–502) after the first in *nearby* (*measured*, polls).

**Acted on.** The silent session cost that open 2.9 s more than a close would have (*derived*, n = 1 of 24; 1 of 28 losses);
*nearby* rode it out, a reader asking that frame would not. SILENT-SESSION-AT-A-MOVE and its review are appended. The
37 ms of the page's notice and the unknown split: nothing to fix until the dial field shows it; the field is proposed to the
coordinator for the next phone sitting, not built here.

## 4. Where the browser's recovery is still felt

The default reader waited at none of the 14 losses: frames already arrived ahead cover 0.85–3.65 s at a reading pace.
It is felt where no frame is ahead when the loss comes (*theory*, from the waits in *FV* §2):

* **On demand**, each frame asked at its step: waited 777 ms (678–897) here (*measured*): the native band would leave about
  0.4–0.9 s less a step's lead (*theory*).
* **A jump** to a slice outside the window (*FV*'s "never asked"): its whole wait is the recovery. *Proposed cell*: *nearby*,
  a jump 20 slices away asked 0.1–0.3 s after the loss, longest wait across it.
* **Cine or a fast scroll** (`P` = 40 ms at 25 frames/s): `k` = 22 to 92 frames for 0.85–3.65 s against a 16-frame window.
  *Proposed cell*: cine at 25 frames/s across the loss, frames passed unpainted.
* **A loss before the window has arrived**, the open's first seconds (frames owed 5.5 at *nearby*'s loss here).

A native client can show a gain only in these; at a reading pace with the window in, there is none to show.

## For the owner, in plain words

When Wi-Fi went, the browser got its next picture on mobile data about one and a half seconds later (0.85 to 3.65 s).
The "56 ms" figure was the last picture still coming over Wi-Fi, not a new connection, so it is set aside. Of the 1.5 s,
the phone itself takes about 0.2 s to switch to mobile data and the page hears it only 0.04 s after an app would; most of
the rest is the reconnection and the first picture, and these rows cannot split it: next time the page should record each
of its connection attempts. Once in 24 the browser kept the dead connection open and the page waited 3 s to notice;
a fix for that is queued. The "network 52" line is Android's placeholder for "no network" for other apps, so the app's real
notice time is 0.018 s and one picture held ahead is enough for a native app's switch. A reader scrolling at a normal pace
never felt any of this; someone jumping far, playing a cine loop or asking frames one at a time would.
