# EXACT-OWN-FILE-REDIAL-TEST-REVIEW: findings (2026-12-25)

Blind review of draft PR 846, `claude/exact-own-file-redial` `28c873d82` into `claude/exact-own-file-dial`, against the brief
(option (a), no code change) and M1 of `docs/queue/EXACT-OWN-FILE-REDIAL-FIX-REVIEW/findings.md`. No blocker.

## What was rerun (measured, this container; the downloader's Node test world: a fake transport, no browser, no network)

* `node client/transport/downloader.test.mjs` on `28c873d82`: ok, exit 0.
* Mutant the first dial's `wsUrl: cfg.wsUrl` (`downloader.js:979`): exit 1, one failure, the new check
  ("the first dial's WebSocket URL carried exact= (wss://x.invalid/v,…)"). M1 closed.
* Mutant `keepExact` returning `url`: exit 1, all three checks fail, as the evidence's Tests line now says.
* Source restored after each mutant (`git status` clean).
* The branch merged `--no-ff` onto `claude/exact-own-file-dial` in a scratch tree: no conflict, tree equal to the branch's;
  every line doc within 12 288 bytes (largest 12 282). `scripts/comment_budget.sh`: ok.
* CI: none on `28c873d82` (no check runs; `gate.yml` does not run on this branch). The fixer's gate log was read
  (`docs/queue/EXACT-OWN-FILE-REDIAL-TEST/gate.log`, committed 01:10 after the tip's 00:49 push: GATE OK in 825 s, its skips
  named). The full gate was not rerun here.

## Read

* The diff since the reviewed `7676b9ad2` is three files: the test (its world given a `wsUrl`, one check, the doc comment's
  mutants), the evidence's Tests line, `docs/lines/transport.md` (the date and "waits for" → "waits on", nothing dropped).
  No code changed; nothing outside the brief.
* Option (b) not needed (read): adding `cfg.wsUrl` changes neither `dials` nor the re-dial's `wsUrls[1]`, which come from the
  transport file's `wt_url`/`ws_url`. One check in the existing test is the simplest form; none simpler found.

## Findings

* **m1 (test gap, before this change, not a blocker).** `keepExact`'s `url &&` guard has no test: the mutant
  `return exact ? … : url` passes the whole downloader test. Under it a paired view with no WebSocket URL configured would
  get `wsUrl` `"undefined?exact=…"` and a bogus WebSocket fallback (`downloader.js:892`). The code is right by reading, and
  the world before this change did not check it either. One check would close it (a world with `exact=` and no `wsUrl`:
  `wsUrls[0] === undefined`); left to the row that gathers minors, no fix row for it alone.

Ready to merge: `claude/exact-own-file-redial`, `28c873d82` (not merged, by the row).
