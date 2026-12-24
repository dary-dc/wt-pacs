# SIMPLIFY-AT-NATIVE-REVIEW: findings

Reviewed: `docs/app/decision.md` §7, its table row 7 and its plain-words paragraph, and `docs/lines/app.md`, on
`claude/native-transport-decision` at `08b7191b8` (written by session ZxnAFULj; this review wrote none of it). Every
claim below was read with `git grep` at `a241c0f99`, where §7 says its counts were read. A doc, no code: nothing built
or run. Blind, by `docs/queue-measure-2026-12-22.md` §Reviews.

## What holds (read)

* Every piece the brief names is in §7's table with its lines, what still uses it, what lets it go, the way back and when.
* `serve_raw` reads `store_for("")` (`server.rs:417–419`); `store_for` under a tree parses the path's series name or
  refuses `BadName`, "bad series name" (`server.rs:239`, `series_tree.rs:60`). The deployment's transport file is
  `"wt_url": "https://$DOMAIN:4433/id/…"`, `"cert_sha256": ""` (`deploy/README.md:197`). `cert_hash` takes 64 hex
  digits only (`client/native/src/transport.rs:43–47`). So a raw session cannot serve the deployment today: confirmed.
* `fill:A-B` readers: `parse_opening_ask` `server.rs:479–493` (15 lines), the relay's `opening_ask` `main.rs:158–175`
  (18 lines); the relay still emits `request_frame` for `ask=frame:7`, its test asserting it (`main.rs:262`), while the
  server ignores `frame:N` and logs it (`server.rs:487–489`; `docs/WIRE.md:251`, dated 2026-12-22). Confirmed.
* No client sends `end_stream`: `endStream()` is defined in both browser clients and called only by the contract
  suite and the downloader's test fakes; no `.rs` sender outside `common/fod` and the planner. Confirmed.
* No product page sets `recycleAtBytes` (`client/viewer`, `client/view`); nothing passes `--opening-ask false`. Confirmed.
* The opening ask: one definition, an address string read by one server function on every carrier, raw QUIC's as a
  first message; the two ruled-out forms are each a second reader or a third text. No simpler form found: raw QUIC
  needs the address anyway for the series name, so the ask riding it adds no message.
* `git diff 1210eabca 08b7191b8` touches only §7, the table's row 7, one paragraph of *For the owner* and the line doc's
  two lines. The line doc is 3 587 bytes on a scratch merge into `claude/app-options` (`3c34c7426`), under 12 288.
* No queue-row, campaign or lever name in §7.

## B1 (blocker): the recycle is also the network change's `"recycle"` arm

§7 lists `recycle`, `startRecycle` 13 lines and "its trigger 1" as going **now** ("nothing in the product: no page sets
it"), and lists the page's dial on `change` (`cfg.networkChange`, "two flags") as kept until Owed item 4. But the second
flag *is* the recycle: `client/transport/downloader.js:708` reads
`if (moved && cfg.networkChange === "recycle" && session) startRecycle();`, `consumer.js:36` documents
`networkChange: '"redial" or "recycle"'`, and `lab/session-survival/page.js:29–30` drives it (`change=redial|recycle`);
§1 of the same page names both arms (`decision.md:94`). SIMPLIFY-NOW's step 2 ("the recycle, its lever and clause
gone") as written either breaks that arm or removes, unsaid, a lab lever §7 keeps. Owed item 4 names `"redial"` only,
so dropping `"recycle"` may be right, but it is a decision §7 has not made or stated.
*Fix:* §7 says which: (a) `recycle()` and `startRecycle()` kept for the change arm, only the byte-budget trigger, its
`consumer.js` key, the clause and `--stall-after-bytes` going; or (b) the `"recycle"` change arm going with them, the
change keeping one answer (`"redial"`), with the evidence that lets it go. SIMPLIFY-NOW's brief follows.

## M1: `--stall-after-bytes` has a second user, and the contract suite is not one

The table says the lever serves "the page's recycle and its dial timeout, in the contract suite". The contract suite
never starts a server with it (no hit in `client/contract`; `aSessionNearItsBudgetIsReplaced` sets `recycleAtBytes` on a
fake, `dispatch-rig.ts:1653–1658`). Its users are `lab/session-survival/recycle_cells.sh:71` (variants `reactive`,
`proactive`, `late`: `reactive` is the page's stall watch against a server that stops sending, which §7 keeps as the one
re-dialer), the server's own test (`server.rs:2315–2325`), its parse test (`main.rs:135`, `162`, `170`) and the absence
check (`server/scripts/check_telemetry_absent.sh:42–44`). Removing it retires `recycle_cells.sh` and its evidence rig
(`docs/ARCHITECTURE.md` §Recycling before the stall); §7 and SIMPLIFY-NOW should name that.

## M2: `--opening-ask` is passed bare by the lab

"Nothing in the repository passes `false`" holds, but `lab/page-open/run.mjs:209` and `lab/scripts/first_ask_cells.sh`
(lines 211, 226, 255, 256, 292, 293) pass `--opening-ask` itself, and `lab/window-harness/src/bin/first_ask.rs:33`
names it. With the flag gone the server refuses those arguments; the gate does not run those scripts. SIMPLIFY-NOW's
step 3 should name them.

## M3: `end_stream`'s receivers and the clauses that assert it

Besides the clients and the planner: `client/telemetry/parse.ts:35–36` parses it, `lab/htj2k-transports/fetch-session.ts:63`
answers it, and the contract suite asserts it is sent (`client/contract/clauses.ts:25`, `126–158`, `372–373`, the check at
`135`); `client/transport/downloader.test.mjs` stubs `endStream` on 16 lines. The type-check catches some, not the
`.mjs` stubs or the lab page. Not a client that sends it, so nothing a reader needs is lost; SIMPLIFY-NOW should list them.

## m1: "written in three"

§7 says `fill:A-B` is "read in two places and written in three" and names two writers (`frame-session.ts:444–446`,
`session.rs:443–446`); SIMPLIFY-NOW says "four places" (2 + 2). The lab writes it twice more
(`lab/window-harness/src/bin/cold_fill.rs:110`, `first_ask.rs:162`) and the TypeScript test stub reads it
(`client/transport/ts/test/stub.ts:40`). Wording: "two and two", the lab's named.

## Verdict

Not ready to merge: B1. Fix rows appended: SIMPLIFY-AT-NATIVE-FIX and SIMPLIFY-AT-NATIVE-FIX-REVIEW; SIMPLIFY-NOW now
needs the fix review. Scope: the code read at `a241c0f99`; nothing run.
