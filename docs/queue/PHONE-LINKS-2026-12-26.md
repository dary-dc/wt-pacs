# The links sitting on the S23, 2026-12-26

The run pre-registered in `docs/app/evidence/link-total-cost.md` §The S23 sitting, at `dcec09706` on
`claude/links-phone-kit` (PR 971), kit `links-phone-kit` of run 51923069213 (its digest checked). **Done.** Data only:
nothing decided here, no other row's state changed, that page not edited. Raw: `docs/phone-rows/raw/2026-12-26/links-phone/`.

**Fixtures and limits.** One S23 (SM-S911B, Android 16, WebView 159.0.8154.107), on its USB cable, one day; client and
server both on the phone over loopback, so no time here is a network's; one series, `dbts_a1`; two rounds, so every
range is of two. Command as the page gives it, `CONGESTION=bbr-bound` included; 16:27–16:40 UTC; 20 of 20 visits ran.

## `table.py`'s output

| decode | arm | rounds | misses | processor s a GiB | × wt (range) | UI thread s a GiB | renderer main s a GiB | peak PSS MiB | asked frame ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| off | journal | 2 | 0 | 6.245 | 0.367 (0.365–0.37) | 0.797 | 0.648 | 266.25 | 9.675 |
| off | port | 2 | 0 | 8.447 | 0.497 (0.479–0.515) | 1.227 | 0.663 | 271.6 | 14.5 |
| off | shared | 2 | 0 | 7.778 | 0.457 (0.411–0.503) | 1.207 | 0.683 | 276.25 | 11.35 |
| off | ws | 2 | 0 | 16.457 | 0.968 (0.945–0.99) | 0.069 | 0.569 | 254.5 | 22.575 |
| off | wt | 2 | 0 | 17.002 | 1.0 (1.0–1.0) | 0.104 | 0.544 | 249.55 | 19.775 |
| on | journal | 2 | 0 | 30.916 | 0.771 (0.711–0.83) | 0.98 | 1.192 | 369.95 | 40.875 |
| on | port | 2 | 0 | 33.716 | 0.841 (0.768–0.915) | 1.549 | 1.192 | 421.9 | 40.85 |
| on | shared | 1 | 1 | 31.084 | 0.716 (0.716–0.716) | 1.188 | 1.148 | 367.4 | 41.05 |
| on | ws | 2 | 0 | 43.335 | 1.079 (1.013–1.144) | 0.089 | 1.247 | 329.45 | 49.375 |
| on | wt | 2 | 0 | 40.352 | 1.0 (1.0–1.0) | 0.134 | 1.212 | 314.6 | 50.3 |

ws is off the bar (asked frame decode off 22.575 ms against 19.775): journal leads, the lower processor a GiB decode on of those on the bar

* The miss: `shared`, decode on, round 2: its battery read 40.1 °C at its start (the rule is above 40).
* Predictions: Q1 holds (`ws` processor 0.97 and 1.08 × `wt`). Q2 refuted decode off (22.6 ms, the bar 21.75), holds
  decode on (49.4 against 50.3). Q3 holds (`journal` 0.77 against `port` 0.84, decode on).

## What a reader of that table needs

**The `wt` reference stalled in three of its four counted visits.** The server's path samples show one connection a
visit for `ws`, and for `wt`:

| visit | connections | fills of 3.9 s or more, of 16 | datagrams the phone dropped on a full receive buffer |
| --- | --- | --- | --- |
| round 1, decode off | 1 | 0 | 6 626 |
| round 1, decode on | 7 | 6 | 51 239 |
| round 2, decode off | 7 | 5 (one of 7.5 s) | 29 303 |
| round 2, decode on | 8 | 7 | 58 561 |

* Every other arm: 165 to 2 734 drops a visit. In `wt`'s visits the drops are on the app's uid, not the server's.
* Fills with no stall, decode off: `wt` 0.78–1.4 s, `ws` 0.32–0.61 s, `journal` 0.14–0.39 s in round 1.
* *Theory, not tested*: about 4 s is the client's own stall deadline and redial wait (`stallMs` 3000, `redialMs` 1000,
  `client/transport/downloader.js`). Why the web view's connection stops delivering is not known.
* The bar divides by `wt`, stalls and redials included. The asked frame, decode off, by round: `ws` 21.5 against `wt`
  21.0 in round 1 (`wt` with no stall; inside the bar), 23.6 against 18.6 in round 2 (`wt` with 6 redials; outside).

**An Android dialog lay over the app** in every visit, the uncounted first included (the phone's focus log): "Android App
Compatibility", because `lib/arm64-v8a/libviewer_shell_carrier.so` is not aligned to 16 KB pages. Same for every arm;
its cost is not measured. The library needs the alignment.

**A first attempt, 16:24 UTC, is not counted**: the phone's 30 s screen timeout locked it while `android.sh` copied files,
before its `svc power stayon true`; stopped in the first counted visit, everything run again. The script would avoid it
by keeping the screen on, and checking the lock, before it copies.

**Lost**: the server's full log. `android.sh` keeps its last 20 lines and the phone's copy was deleted with the kit's
folder before the stalls were seen. The path samples (`path.jsonl.gz`, in `visits.tar.gz`) are whole.

**Left out of the raw rows**: 222 lines of `socket-drops.txt` that were other apps' sockets.

**The phone given back**: the lab app and its folder removed, mobile data and the screen as they were. No browser used.

## A reading added after the run (2026-12-27)

**Not pre-registered**: written when the rows above already existed, so it is a second look at them, not a test. The page's own rule and its
outcome stand as reported. The owner, 2026-12-27, prefers the cheapest link over the socket: name also the arm with the least processor time a
GiB, decode on, whose asked frame is on the bar, whether or not `ws` is on it.

It names **`journal`**: 30.9 s a GiB, its asked frame inside the bar decode off and on. `shared` is next at 31.1 with one counted round of two,
so those two are not told apart here; `port` 33.7; `ws` 43.3. Beside it, peak memory decode on: `journal` 370 MiB, `ws` 329 MiB.
No second links sitting was run: the app-routes session, told of this record, asked for none.
