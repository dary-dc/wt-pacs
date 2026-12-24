# GATHER-6-LEFT-OUT-REVIEW: findings

Blind review (this session wrote none of the work) of GATHER-6-LEFT-OUT's two merges and two stops, 2026-12-24.
Fixtures and limits: a cloud container (Node 22, Python 3), each branch's Node and Python unit tests and the comment budget; no WASM build, no
browser, no macOS compiler, so the full gate was not run here and CI's gate runs are read instead. Nothing was timed.

## 805 `claude/lab-stamps-out` `d82805bef`: ready to merge

* Parents: `609b3ab68` (LAB-STAMPS-OUT-REVIEW's "ready to merge" commit) and `f177083f8` (816's tip). `git show --remerge-diff` shows five
  conflicts (consumer.js, downloader.js, controller.js, controller.test.mjs, lab/downloader-cost/page.js), each resolved as the union of
  the fields (`mediaReads`, `boot` with `resumedAt`, `recycledAt`); the ledger asks the telemetry once. Nothing else changed.
* Tests green on the tip: downloader, consumer, controller (83/83), view (19/19), view-worker (6/6), window, levers, start-summary;
  `page.js` syntax only (no browser); comment budget ok.
* Mutants on the merged tree, 9 of 9 killed: the reply without `mediaReads`, its `boot` emptied, without `resumedAt`, without `recycledAt`
  (downloader); the ledger dropping `resumedAt`, `mediaReads`, `boot` (controller); levers ignoring `mediaReads` (levers); the closed
  reply without `resumedAt` (consumer).
* CI gate on the mirror `claude/release-g6-left-out-805` at `d82805bef`: run 51563681337, deploy, parts, lab, native, product all success.
* A scratch merge of `release-v0` + `f177083f8` + `d82805bef`: clean, every line doc within 12 288 bytes. LAB-STAMPS-OUT-REVIEW's m1 is closed
  (client.md trimmed in the merge).

## 798 `claude/visit-records-switches` `7a282b7b8`: blocker B1, fix row appended

* Parents: `11a9709bf` (VISIT-RECORDS-SWITCHES-FIX-REVIEW's "ready to merge" commit) and `f177083f8`. The resolution: breaks and 807's memory
  together as schema 6; nginx keeps 1 to 6 and drops automated 4 to 6; the dev server keeps 6; `onEnded` rides 816's `join`; 798's
  `resumed`/`recycled` messages gone for 751's telemetry stamps. Read in the remerge diff, all as the brief asks.
* Tests green: downloader, consumer, telemetry, view-worker (7/7), window, controller; `visit_kept_test.py`, `dev-server.test.py` OK; budget ok.
* Mutants, 8 of 9 killed: schema back to 5, the report without `breaks`, without `memory` (telemetry); nginx keeping only 1 to 5, nginx keeping
  automated 6 (visit_kept); the dev server keeping 5 (dev-server); the consumer not forwarding `ended`, the view worker dropping `onEnded`
  (view-worker). Survivor: `connect()` not forwarding `onEnded` (m1).
* CI gate on `claude/release-g6-left-out-798` at `7a282b7b8`: run 51563681301, all five jobs success.
* **B1.** The branch's own `breaks-pair-drop` workflow failed on the merge push (run 51563505106, macOS job "viewer", the build step):
  `macos_build: the code to replace is not in …/server/src/transport/websocket.rs once: SockRef::from(listener).tcp_user_timeout().ok().flatten()`.
  798's `9051a7608` added two `websocket.rs` swaps to `lab/safari-session/macos_build.py`; 816 (#792, `9fb71d88b`) removed `user_timeout()`,
  the second's target, and git merged the script without a conflict. Reproduced here: exit 1 on `7a282b7b8`, exit 0 on `11a9709bf` (4 calls
  replaced), exit 0 on the merge with that swap dropped (3 replaced). The gate does not run the script, so the gate is green. Fix row:
  VISIT-RECORDS-MACOS-BUILD (drop the stale swap; one sentence of `safari-session.md` §The server on macOS, which says nothing in
  `server/src/transport/` changes).
* A scratch merge of `release-v0` + `f177083f8` + `7a282b7b8`: clean, line docs within size.

## The two stops: both right

* 799: on a scratch merge of `abd422761` with `f177083f8` (the import line taken as the union), `client/view/window.test.mjs` fails with
  "W = 16, frames on the wire: … 23,24,24,24,24,24,24,24,24,24,24,24,24,25 …": frame 24 twelve times, as GATHER-6-LEFT-OUT says. Its fix row
  NEARBY-WINDOW-ON-GATHER-6 and review are in the queue; the branch has moved to `d55cf7c38` under it.
* 795: `8c14ea0d5`'s `Reports::in_rate(peer: IpAddr, …)` keys the rate on the TCP peer; 816's `websocket_behind_proxy` names the reader in
  `X-Real-IP`. Behind the tunnel every report would be nginx's one address: a choice of behaviour. REPORTS-BEHIND-TUNNEL and its review are in.

## Minors (none blocks; gathered by one row at the end)

* **m1.** `DownloaderClient.connect()` forwards `onEnded`, which no product caller passes since the exact series stopped (B1 of the earlier
  review); no test covers it. Either a test or `onEnded` on `join` only.
* **m2.** 805 and 798 together onto `release-v0` + 816 conflict in text only: `downloader.test.mjs`'s closing summary line and
  `docs/lines/client.md` (12 493 bytes on the 805 side of that merge). The gather that takes both resolves and trims.
* **m3.** `macos_build.py` writes each file as it goes, so a failing swap leaves the earlier ones applied. Harmless on a CI runner.
