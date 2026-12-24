# SIMPLIFY-AT-NATIVE-FIX-REVIEW: findings

Reviewed: `docs/app/decision.md` §7 and the table's row 7 on `claude/native-transport-decision` at `fe084e836`, its line
doc at `d79ad93ed` (written by session CaoGCzw6; this review wrote none of it), and SIMPLIFY-NOW's brief on
`claude/work-ledger` at `2ad4076aa`. The fix's diff is `d9fb13c86..fe084e836`. Every claim below was read with `git grep`
and `git show` at `a241c0f99`, whose code (`server`, `client`, `lab`, `common`) is the same as `fe084e836`'s (empty
diff, read). It is a doc with no code, so nothing was built or run. Blind, by `docs/queue-measure-2026-12-22.md` §Reviews.

## Closed (read)

* **B1, as (a).** `downloader.js:280` is the byte trigger (`if (cfg.recycleAtBytes && sessionBytes >= 0.75 * …) startRecycle()`),
  and `:708` is the change arm (`cfg.networkChange === "recycle" && session`). `consumer.js:35–36` and `page.js:20–21`, `29–30`
  are as named. Both clauses set `recycleAtBytes` (`dispatch-rig.ts:1653`, `400`; `:1917`, `300`). Two owed runs ask for the arm.
  The first is `frames-over-http3.md:205–206`: "the smallest trial … `built&change=recycle`". The second is
  `network-change.md`'s reading cell, whose arm `C` is `change=recycle` (§7's cells, `:335`). That cell is also kept in its
  three-arm form, `O`, `R`, `C` (`:371`). So (b) is ruled out as the brief asks.
  `downloader.test.mjs:2404`, `2415` already test the `"recycle"` arm. So the move of the clauses' claims has a test to land in.
* **The Safari correction** quotes `safari-session.md` verbatim: "whatever their size" (`:146`, `:233`) and "no `recycleAtBytes`
  prevents it" (`:236`). For macOS 26 it says "not established" (`:239`).
* **M1.** These users of `--stall-after-bytes` are named and match the code: `recycle_cells.sh:71`, with cells `reactive`,
  `proactive` and `late`; the server test (`server.rs:2315–2325`); `main.rs:135`, `162`, `170`;
  `check_telemetry_absent.sh:42–44`; and the patches' context line. The clause "contract suite" is corrected: nothing in
  `client/contract` starts a server with the flag.
* **M2.** `run.mjs:209` and `first_ask_cells.sh` (211, 226, 255, 256, 292, 293) are named, with every hit `git grep` gives.
  `first_ask.rs:33`, `server.rs:626`, `844` (`opening_ask: false`) and `main.rs:98–99` are also named.
* **M3.** Every `end_stream` and `endStream` hit outside docs and rows is either in §7's list or a false match
  (`SendStream`, `endStreams`, aioquic's `end_stream=True`). The listed lines check out: `parse.ts:35–36`,
  `fetch-session.ts:63`, `clauses.ts:25`, `126`, `135`, `158`, `372–377`, `window.test.mjs:44`, `r3_arm.test.mjs:26`, the
  16 lines of `downloader.test.mjs`, and `end_stream_stops_a_fill_on_the_wire` at `server.rs:2921`. The new finding holds
  too: `r3_arm.sh:24` sends `session?.endStream()`; its phone run is owed by `wake-before-lossless.md:52–53`; and
  `surface-census.md:62` holds the message until "that wake is run or dropped".
* **m1.** The address text is now described as "read in two places and written in two", with the lab's two writers named
  (`cold_fill.rs:110`, `first_ask.rs:162`) and the stub's reader (`stub.ts:40`). A `git grep` for the text finds no other
  writer in `client`, `server`, `lab` or `common`. The contract suite only asserts the URL (`clauses.ts:609`,
  `dispatch-rig.ts:442`, `537`, `1453`, `1567`), which keeps working if the text keeps its form.
* **Nothing else changed.** The diff's hunks are at line 72 (the table's row 7) and lines 287–333 (§7). There is none in
  *For the owner* and none in §1–§6. The line doc gains one clause. On a scratch merge into `claude/app-options` (clean)
  the line doc is 3 929 bytes, under 12 288.
* **SIMPLIFY-NOW's brief matches §7.** Its now list is the same, and so is its "not here" (`recycle()` and `end_stream`,
  each with §7's reason). Its steps carry §7's line lists.

## Minors (doc wording; for the row that gathers them, no fix row)

* **m1.** Neither §7 nor the brief names the lever's own code, `server/src/transport/lab_levers.rs` (lines 21, 49, 74,
  91, 103, 111, 122, 148, all feature-gated, with no product caller). The brief names `server/Cargo.toml:25` and
  `server/README.md:151`, but §7's list does not, so on these lines the brief has more than §7. Some docs also name the
  flag (`docs/defaults.md`, `docs/native/README.md`, `docs/merge-readiness.md`, `docs/paths-inventory.md`,
  `docs/surface-census/server.md`, `lab/session-survival/README.md`). The brief's "the docs that name each piece corrected
  in place" covers them, but it does not list them.
* **m2.** In the brief, "(retired, README line 62)" can be read as if the README already says so. It does not:
  `lab/session-survival/README.md:60–66` describes the script as live. The brief should say "retired here, its README
  entry (lines 60–66) with it".
* **m3.** §7 says that `network-change.md` "§6's measurement 3 asks for" the arm. §6's own item 3 names a
  make-before-break dial on `change` but not `change=recycle`. The arm is named in §7's cells (`:335`, arm `C`) and in the
  three-arm form (`:371`). The pointer should be "§7's reading cell, arm `C`".
* `docs/lines/app.md` still says "its fix review next". This review leaves the reviewed branch untouched, so the next row
  on the line updates it.

## Verdict

B1, M1–M3 and m1 are closed against the code. Nothing outside §7 and row 7 changed, and SIMPLIFY-NOW's brief matches §7.
There is no blocker. Ready to merge: `claude/native-transport-decision`, `d79ad93ed` (PR 823). This review does not merge it.
Scope: the code read at `a241c0f99` and the docs read at `fe084e836`. Nothing was run.
