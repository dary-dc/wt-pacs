# APP-TRIAL-NO-SOCKET-FIX-REVIEW: findings

Reviewed: `claude/app-trial-no-socket` at `63d2333c8` (draft PR 735, into `claude/viewer-in-app-shell` `1572ef1c6`), against
`APP-TRIAL-NO-SOCKET-REVIEW/findings.md` and the fix row's plan, 2026-12-23, by a session that wrote none of the trial, its
review or its fix. Diff `ce32f9143..63d2333c8`: four commits, 11 files. Not merged (the row says so).

## Closed

* **B1.** On the merge onto `claude/viewer-in-app-shell` (scratch; the base is an ancestor, so the tree is the branch's):
  `check_personal_paths.sh` "no personal path"; `check_links.py` 3 unresolved, the base's three (`docs/av1/queue.md:180`,
  `docs/cloud-queue.md:9`, `:230`); `lab_get.rs` now a link at `8c7d66454`. The driver log keeps the error in one line.
* **M1** (recomputed here from the counted run's `summary-fetch.txt`, `longest_silence_ms`, 10 rounds each): 133 drops
  1003–1186, returns 1005–2107 ms; 162 drops 1003–1112, returns 1002–1688 ms. The page gives these, the field named, the old
  "1.50–2.11 s" corrected in place.
* **M2.** Both survivors now killed, rebuilt and run here on `transport-app-scheme` (WASM client stubbed, not run):
  `if (have < 5) break;` removed: 21 FAIL and an uncaught error; `abort.abort()` removed from `close` (the `/close` request
  being gone): 1 FAIL, "the dial it abandoned is closed, not left open". The length read big-endian redone on the new fake:
  13 FAIL. The page names all seven mutants with these counts. `/close` dropped from the carrier, `Shell.swift` and the fake;
  `stop` cancels the socket (`Shell.swift` l. 133–136); that WebKit calls `stop` on abort is labelled theory.
* **m1.** The two net logs are byte-identical to the run's `no-socket-h3` artifact (`cmp`); `netlog_migration.py` prints
  what the page says, each log inside round 9's window (`rounds.jsonl`), 162's `…_FAILURE` reason "Migration on path
  degrading not enabled". The verdict is scoped to that round. **m2**, **m3** stated as asked (gh api: run 51291032385
  `cancelled`; `h3` success, `android` cancelled, `ios` skipped).
* **Outside the findings, justified:** `run.ts` and `appOptions`' type — the contract's `tsc` fails at `ce32f9143`
  (`run.ts(177,1): TS1128`, rerun here), clean at `63d2333c8` with the gate's other three configs.
* **Contract** here: `transport-app-scheme`, `-port`, `-shared` 73 of 73 each, `transport-ws` 71 of 71; `test/run.mjs` all
  pass. Comment budget ok; `docs/lines/native.md` 10 416 bytes (`release.md` 12 676 is the base's). `scripts/gate.sh --quick
  --no-browser` stops at its prerequisites (no WASM build here); its other steps not run. No CI run since (`[skip ci]`).

## Minor

* **m1.** A further mutant survives, before and after the fix: `(gathered = [])` dropped at a new record's header
  (`app-session.ts`), so a second TEXT record would carry the first's bytes. Survives at `ce32f9143` and at `63d2333c8`
  (0 FAIL). Instrumented here: one TEXT record in the whole scheme run, so no session carries two control messages. The
  code is right; the test does not hold it. Action: a clause with two control messages on one scheme session when the
  carrier is taken toward a product form (finding n1 of the review keeps it off the release until then), or in the
  gathering row of minors; the coordinator's choice. Not a blocker: lab carrier, pre-existing, not in the fix's brief.
* **m2.** The page's "so a payload split across pieces is not driven" says too much: TEXT and CLOSE payloads are cut at
  1–8 bytes (mutants removing `if (left > 0) continue;`: 10 FAIL; `gathered = [part]`: 3 FAIL). A *media* payload split
  is not driven.
* **m3.** The workflow's Android homes moved from job `env` to `$GITHUB_ENV` in the SDK step: equivalent by reading (the
  earlier steps never read them; *theory*), not run since. Run 51291032385's `series` job (success) is not named.

## Verdict

ready to merge: `claude/app-trial-no-socket`, `63d2333c8` (into `claude/viewer-in-app-shell`). No fix row.
