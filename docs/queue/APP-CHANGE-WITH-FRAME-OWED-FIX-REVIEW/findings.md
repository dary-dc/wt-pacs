# APP-CHANGE-WITH-FRAME-OWED-FIX-REVIEW: findings (blind, 2026-12-24)

Reviewed: `claude/app-change-frame-owed` at `88b308072` (PR 806, draft into `claude/app-options`), the one commit after
`d42cd7d06`, against `docs/queue/APP-CHANGE-WITH-FRAME-OWED-REVIEW/findings.md` and the fix's brief. The reviewer wrote none
of the work. Not merged (the row says so).

## Each finding against the rows (`run-51510111210-884774e2c/`, recomputed here)

* **M1 closed.** §The port quotes the old sentence under *Retracted 2026-12-24* and says why: in every change visit
  `lost.bytes.settled − asked` is 1 264 075, equal to each plain twin's, while the status line reads `truncated: 262136 of
  1262421 bytes` (6 of 6). The table cell and the Verdict row carry the retraction; the line doc says the same. What is
  measured (lost, not asked again) and what is *theory* (a dead link bounded by the server's window and timers) are labelled.
  `paid` is left only inside the quoted retraction.
* **m1 closed.** README's Compose cell: the open connection is *theory, from the core's code*; the bytes stay *measured*.
* **m2 closed.** Across both changes, `on_wire − asked` is 224.8–256.4 KiB and `changed − asked` is 250.8–320.4 KiB:
  the page's 225–256 and 251–320, each named by its mark.
* **m3 closed.** `compose/*-change/changes.jsonl`: `wifi-disabled − go` is 0.309, 0.262, 0.299 MB; `on-wire − go` is
  0.284, 0.236, 0.102 MB: the page's 0.26–0.31 and 0.10–0.28. Wi-Fi back is 12.65–12.72 MB in: the page's 12.6–12.7 holds.
* **m4 closed.** The 12 change screenshots have identical centre crops (one hash). The dialog was checked by eye on a
  change shot and on the plain twin's slices 20 and 40.
* **m5 closed.** The path named exists on `claude/app-trial-no-socket` (`docs/native/evidence/viewer-without-socket/run-51294237620-12065d4d1/`).
* **m6 closed.** React Native's row no longer claims the measurement. The Compose cell says once that React Native and
  Flutter, the same Rust session, behave as Compose (*inferred*). React Native's *not known* cell had dropped the item at
  `d42cd7d06`, and the inference now covers it.

## Nothing else changed

`git diff d42cd7d06 88b308072`: three files, text only (`docs/app/README.md`, the evidence page, `docs/lines/app.md`), 23
lines added and 13 removed. No row, script or workflow changed, and nothing was rerun. A scratch merge onto `claude/app-options`
(`--no-ff`) is clean. `scripts/comment_budget.sh` passes; `docs/lines/app.md` is 3 486 bytes (limit 12 288). The gate
(`--quick --no-browser`) stops at its prerequisites in this container (no `transport_wasm_bg.wasm`), as it did for the two
rows before: `gate.log`. CI reports no check run on `88b308072`.

## Minors (for the gathering row; none blocks)

* **m1** The first review's M1 named three places, and the third was the original row's Result on `claude/work-ledger`
  (`docs/queue/APP-CHANGE-WITH-FRAME-OWED.md`: "1.000 bytes sent per byte of its twin, paid for nothing"). The fix's brief
  sent it to the line doc instead, so that Result still carries the overreach. It needs one clause there: the 1.000 is the
  emulator NAT's, retracted, `88b308072`.
* **m2** §Meanwhile names the dialog over the 12 change shots and the kept twin's slice 20. It is over the twin's slice 40
  too, so every one of the 14 shots kept. Wording only.

## Verdict

No blocker. M1 and m1–m6 are closed in place against the rows, and nothing else changed. Not merged (the row's rule).

## In plain words, for the owner

The correction was made as asked. The page no longer says the reader paid for the lost picture's bytes, and it says why:
the emulator's plumbing on the test machine absorbed them. Each number that was fixed matches the raw rows. Two small loose
ends remain. The ledger's old summary of the first row still says "paid for nothing". The page also undercounts by one the
screenshots that carry the emulator's dialog. Neither needs its own row.
