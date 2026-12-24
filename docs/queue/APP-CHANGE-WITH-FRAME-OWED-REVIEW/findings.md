# APP-CHANGE-WITH-FRAME-OWED-REVIEW: findings (blind, 2026-12-24)

Reviewed: `claude/app-change-frame-owed` at `d42cd7d06` (PR 806, draft into `claude/app-options`), against its brief, its
pre-registered page and §Reviews. The reviewer wrote none of it. Not merged (the row says so).

## What was checked, and holds

* **Page before the counted run.** The page's last change is `8bbbe845c` (committed 04:05:58 UTC); the protocol is unchanged from
  there to the tip (`git diff 8bbbe845c 884774e2c` on the page is empty; later commits only add results). Runs on the branch
  (Actions API): `51506117454` at `1971d4c9a` `[setup]` (cancelled), `51507813747` at `16a68b815` `[setup]`, then the counted
  `51510111210` at `884774e2c`, created 04:33:50. Between setup and count only `verdict.py` changed (the reading, not the run).
* **The seeded orders.** `random.Random(20261224)`, `['change', 'plain']` shuffled per pair, one stream: the port's six pairs
  give exactly the workflow's `PORT_ORDER`, and the next three draws `COMPOSE_ORDER` (`plain change` × 3). Interleaved as written.
* **Recomputed from the rows.** `verdict.py port` and `verdict.py compose` rerun on the committed rows reproduce both
  `verdict.jsonl` byte for byte. Port: slice 20 in change visits painted 0 of 6, `received` unchanged, all 12 status lines
  `truncated: 262136 of 1262421 bytes`; slice 40 painted 6 of 6 in 1 609–1 618 ms (twins 1 564–1 613), 1.001×. Compose:
  56 of 56 exact in every visit; change ÷ twin 1.467, 1.492, 1.368; twins 70.10–70.11 MB; Wi-Fi back 12.65–12.72 MB into the fill.
* **HTTP/3 read from run `51294237620`** (`claude/app-trial-no-socket`, `h3-stock/`, `h3-snapshot/`): 10 rounds each, 20 switches
  each, `in_flight` 20 of 20, `moved` 20 of 20, `retried` 0, longest silence 1 002–2 107 ms, 60 of 60 frames a round, 0 SHA mismatches.
* **The theory for Compose's excess** holds in the code, more sharply than the page says (n1).
* **Nothing outside the brief changed**: the diff is the page, its rows, `lab/app-change-frame/`, one workflow, the README's
  cells and the line doc. The workflow: push to its own branch only, `contents: read`, no secret, actions pinned by commit (pins
  used by `gate.yml` and other workflows on `claude/release-v0`).
* **On a scratch merge onto `claude/app-options`**: no conflict; `scripts/comment_budget.sh` ok; `docs/lines/app.md` 3 346 bytes;
  the shell and Python parse. The gate stops at its prerequisites here as it did for the worker (no
  `client/transport/wasm/pkg/transport_wasm_bg.wasm` in this container): `gate.log`. CI runs no gate on PR 806's head.
* **Any arm below its best**: the port runs the trial's shell at `63d2333c8`; its downloader's truncation path
  (`lost(...)` then `fail`) is the same in `claude/release-v0` today (`client/transport/downloader.js:546`), so the arm is the
  product's current behaviour, not a stale one. Compose runs the trial at `91cd4ac4e` as the brief says.

## M1 (major): the port's "bytes paid" at Wi-Fi's loss is the fixture's, not a reader's

The page (§The port: "The relay sent the whole frame to the dead socket (1.000 of the twin's bytes), so the reader paid the
bytes and got nothing"), the Verdict table ("its bytes paid") and the Result ("1.000 bytes sent per byte of its twin, paid for
nothing") read the bucket's 1.000 as a cost on the reader's network. The bucket counts the relay's packets on the runner's
loopback (`shape.sh`, `sport` 47100), that is, into the emulator's own NAT on the host, which goes on reading from the relay
after the guest's Wi-Fi is gone: in every change visit the bucket passed 1 264 075 bytes, the twin's to the byte, while the
page got 262 136. On a phone whose Wi-Fi is gone, what a server sends after the loss goes nowhere and is bounded by its
congestion window and retransmission timers, not by the frame (*theory*). The measured fact is only that the frame was lost
and not asked again; the defect and its fix row (TRUNCATED-FRAME-OWED) stand. **Fix**: correct the three places in place
(retracted, not dropped, `docs/adr/disk-access.md` §2's model): the 1.000 is the relay's writes into the emulator's NAT, which a
dead link would not carry; what a phone's network carries after the loss is not measured here. Fix row appended:
APP-CHANGE-WITH-FRAME-OWED-FIX and its review.

## Minors (for the same fix row, since it touches the page; else the gathering row)

* **m1** README's Compose cell says "the old connection left open (*measured*, …)": the page labels that cause *theory, from the
  core's code*; label it so in the cell.
* **m2** §The port: "225–321 KiB of the frame had left when the change returned": at the change's return the rows give 251–320 KiB
  (`changed − asked`); 225–256 KiB is the reading at the 64 KiB rule's check (`on_wire − asked`). Say which.
* **m3** §Compose: "Wi-Fi went 0.10–0.28 MB into the fill": the `wifi-disabled` marks give 0.26–0.31 MB; 0.10–0.28 MB is the
  `on-wire` mark.
* **m4** §The port, *Meanwhile*: "In some, the emulator's own *System UI isn't responding* dialog is over the view": it is over
  all 12 change screenshots (each centre crop identical, 0.352 lit; one read by eye) and over the kept plain twin's slice 20
  (read by eye). Say "in every".
* **m5** The HTTP/3 section cites run `51294237620`'s rows by name only; they live on `claude/app-trial-no-socket`
  (`docs/native/evidence/viewer-without-socket/run-51294237620-12065d4d1/`), not on `claude/app-options`, so the merged page
  points at nothing a reader of that branch can open. Name the branch and path.
* **m6** README: React Native's row now reads "with frames on the wire, as Compose (*measured* on Compose)" and drops the item
  from its *not known* cell, while Flutter's row (the same Rust loop) says nothing of it. Say it once for the three, *inferred*
  from Compose's run.

## Notes for the fix rows already queued

* **n1 (OLD-SESSION-CLOSED)**: why the old connection stays open, from the code at `91cd4ac4e`: `client/native/src/transport.rs`
  `connect` spawns `media(connection.clone(), tx)`, whose `accept_uni` loop holds a clone of the `quinn::Connection` for as long
  as the connection lives, so dropping the `Session` when the downloader is aborted never closes it (quinn closes only when the last
  handle goes); each new stream's reader then reads one whole envelope before its send to the dropped receiver fails, so
  every frame the old session was asked is still sent and read. `Session::close` exists and nothing in `sessions` calls it. The
  simplest form is probably there (the session closes its connection when it is dropped), not in the three trials' loops; the
  row's per-connection server bytes still confirm it first.
* **n2 (TRUNCATED-FRAME-OWED)**: the truncation is the same 262 136 bytes in all six (the shell's carrier closed by OkHttp's
  `onFailure` when Android tore down the socket on the lost network): a deterministic cut, good for the rig test's shape.

## Verdict

No blocker: the decision (the port's cell is a defect with a fix row; Compose's a waste with a fix row; HTTP/3 shown) stands on
the rows. M1 and m1–m6 are corrections of the page and the README in place: APP-CHANGE-WITH-FRAME-OWED-FIX and its review
appended. Not merged (the row's rule).

## In plain words, for the owner

The test was done as promised and its numbers come out the same when recomputed. One sentence overreaches: it says the reader
"paid" for the whole lost picture, but that count is the emulator's own plumbing soaking up the bytes on the test machine; a real
phone that lost Wi-Fi would not receive them at all. The finding that matters, the half-sent picture is dropped and never asked
again, is real and its fix is already queued. A few small numbers and labels are off; one short fix row corrects them.
