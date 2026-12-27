# ROUTE-A-PHONE-COST-JOINED-REVIEW, 2026-12-27

Blind review of `claude/route-a-phone-cost-joined` at `602b2245ec` (draft PR 1069 into `claude/app-docs-gather` at `90916d34fe`), text only.
Nothing run on a phone or the lab host. The reviewer wrote none of the work.

## Each number traced

Source: the record `docs/queue/PHONE-ROUTE-A-COST-2026-12-27.md` at `207e9c8782` (as ROUTE-A-PHONE-COST-FIX corrected it, its review done),
its raw rows at the same commit, and the protocol `page-whole-phone-cost.md` at `67de9fc777` (descends from `1458f17e7d`).

* *Recomputed here* from `rows.jsonl` (28 counted, none killed or void), paired by round, median (range): (a) ÷ (c) 0.90 (0.85–0.93) peak,
  0.93 (0.88–0.99) processor; (a) ÷ (d) 1.33 (1.31–1.37), 1.83 (1.71–1.91); (a) ÷ (b) 1.01 (0.99–1.18), 1.01 (0.94–1.06); after 15 s (a) − (b)
  7.1 MiB (−2.7 to 48.4); first picture 393, 396, 435 ms. Every one equals the README's cell and gap 1.
* *Equal to the record* (not recomputed; ROUTE-A-PHONE-COST-FIX-REVIEW recomputed them): bytes 1.05, 1.04, 1.14, 1.33; the sampler's
  2.2 s; the derived margins 474–576 and 633–684 MiB; the largest rise 267 MiB; Chrome Beta 161, WebView 159; Android 16, `dbts_a1`,
  5 GHz, seven rounds, 28 of 28.
* *Equal to the protocol*: the bounds 1.5 × Chrome and 2.5 × Compose; three refutations; "stands"; (a) is `Relay.start`, the app's own
  process, arm64; each arm proved by the server's ALPN and the relay. "The link with shared memory" is the record's `journal`
  (`PHONE-LINKS-2026-12-26.md`): the loopback costs more processor and less peak memory than it, as written.
* The plain words ("about what Chrome costs, a little less", "about a third more memory", "almost twice its processor", "within about 1 %")
  are the medians above, rounded honestly. The fix review's m1 ("in 27 of 28 visits") is not carried, as that review asked.

## Viability words

None changed. Route A's Android and iPhone words (README lines 107–112) are untouched; the new row's last cell is "with a limit", the
§Results column's own word, sourced from the measured sitting. The 1.21/1.82 row keeps "no: not a cost of route A" and only gains its pointer.
Compose stays a trial in §Results, named "not a whole viewer" in the plain words.

## Minors (no fix row; for APP-FIGURES-SUPERSEDED, which needs this row done and corrects `docs/app` in place)

* **m1** README line 108, route A on Android: "its cost on a phone **not known**" is now overtaken by the new §Results row. Suggested:
  "its cost on one Android phone: §Results (measured, with its limits)". The viability word "viable by its documents" stays.
* **m2** `docs/app/evidence/client-cost-emulated.md` line 224: "a kit with our QUIC in the app's own process, every arm on one Wi-Fi,
  is queued to replace them": it has run; point to the record and README §Results.

## Gate

On the PR merged `--no-ff` onto `claude/app-docs-gather` in a scratch tree (`cc65c696c3`, not pushed): `scripts/gate.sh --quick --no-browser`
stopped at its prerequisites (the WASM client's `pkg` not built in this container), so the docs steps were run one by one: line docs
within 12 288 bytes (`docs/lines/app.md` 12 286 B); `check_links.py` 3 unresolved, the same 3 on the parent, none from this PR;
`check_personal_paths.sh` flags `docs/app/evidence/chosen-quic-raw/*/emulator.log` (a runner's home path), on the parent too, not this PR.
CI did not run (a PR into `claude/app-docs-gather`).

ready to merge: claude/route-a-phone-cost-joined, 602b2245ec. Not merged.
