state: done
started: 2026-12-24 05:57 UTC
heartbeat: 2026-12-24 05:58 UTC
by: eGMFMEJ8
outputs: claude/app-change-frame-owed, 88b308072, PR 806

## Resume

2026-12-24 05:58 UTC: pushed 88b308072 (M1 retraction, m1-m6); next: scratch merge onto claude/app-options, comment budget and line-doc size, then done
2026-12-24 05:57 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: M1 and m1-m6 corrected in place on `claude/app-change-frame-owed` at `88b308072` (PR 806, draft into `claude/app-options`); text only, nothing rerun.
* M1: the port's 1.000 at Wi-Fi's loss retracted in §The port (the old sentence quoted, *Retracted 2026-12-24*, the model of `docs/adr/disk-access.md` §2), its table cell and the Verdict row: the bucket counts the relay's writes into the emulator's NAT on the runner (1 264 075 bytes each change visit, the twin's to the byte; the page got 262 136); a dead link would not carry them. Measured: the frame lost and not asked again. Not measured: what a phone's network carries after the loss (*theory*: bounded by the server's congestion window and timers). The line doc's entry says the same (it had no "paid" sentence; it now carries the retraction).
* m1 README's Compose cell: the old connection left open labelled *theory, from the core's code*.
* m2 225-256 KiB at the 64 KiB check (`on_wire - asked`), 251-320 KiB at the change's return (`changed - asked`), recomputed from `rows.jsonl`.
* m3 Compose: Wi-Fi off 0.26-0.31 MB into the fill (`wifi-disabled` - `go`), the `on-wire` check at 0.10-0.28 MB.
* m4 the System UI dialog in every one of the 12 change screenshots (centre crops identical) and the kept twin's slice 20 (read by eye).
* m5 run `51294237620`'s rows named with their branch `claude/app-trial-no-socket` and path.
* m6 React Native's row no longer claims a measurement; the Compose cell says once that React Native and Flutter, the same Rust session, behave as Compose (*inferred*).
Checked: a scratch merge onto `claude/app-options` merges clean; comment budget ok; `docs/lines/app.md` 3 486 bytes (limit 12 288). The full gate was not run: the change is text only, and this container lacks the wasm prerequisites (as the review found).
In plain words, for the owner: the page said the reader paid for the whole lost picture. That count came from the emulator's own plumbing on the test machine, so it is withdrawn on the page itself, with the reason given. The real finding stands: the half-sent picture is dropped and never asked for again. The small numbers and labels the review found are corrected. APP-CHANGE-WITH-FRAME-OWED-FIX-REVIEW is next.
