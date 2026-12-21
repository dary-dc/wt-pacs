# SPLIT-RUN-PROTOCOL-FIX-REVIEW: findings

Blind review, 2026-12-21, of `docs/transport/evidence/network-change.md` §7 on `claude/network-change-theory` at
`363ae8df5` (PR 576), against `docs/queue/SPLIT-RUN-PROTOCOL-REVIEW/findings.md`, §6 at the same commit and CLAUDE.md
§Measurement. Read beside it: PR 583's `client/transport/downloader.js` and `lab/session-survival/observe.js`
(`claude/network-change-split-tools` at `496f5881c`), PR 590's `lab/session-survival/{page.js,observe.js,switches.py}`
(`claude/phone-split-driver` at `7b7241f17`). The fix's status file was printed at claim and read before §7; each closure
below is judged from §7's text and the code, not from its walk. Nothing was run but the two scripts named. Severity as
the first review's: **blocker** (a wrong verdict the owner acts on), **major**, **minor**, **nit**.

## Each finding's closure

| finding | closed? | read in §7 |
| --- | --- | --- |
| B1 | closed | page and transport file from the lab host's HTTPS origin (Fixtures, the driver's `--base`); C9 forces a re-dial with both radios off and fails the fixture on a `fetch` that succeeds; else the three-arm form; the viewer not an arm, decided. The page's read is `fetch(…, { cache: "no-store" })` (`downloader.js:813`, *source*), so the HTTP cache cannot serve it and C9 cannot pass from cache. See m1 for the rows C9 reads. |
| B2 | closed | `random.Random(20261221).randrange(937)` ×12 rerun here gives exactly 48 694 72 698 457 574 68 239 241 134 767 55; `(504 + o_r) mod 937` over rounds 1–10 is 552 261 576 265 24 141 572 743 745 638 ms (*derived*, script); paired across arms; both switches shifted. See n2. |
| B3 | closed at Wi-Fi lost; open at Wi-Fi back (M1) | `t_change` type-changing, `t_change+` first to a type not `none` (1 scored on it, reason given), other `change` dials and their failures counted, 3 read on the session dialled at the type-changing `change`, the re-check reads early firing. See m2 for `online`. |
| M1 | closed | `1.25 · sd / √n`, paired per round, "not decided at this n" within 2 SE, counts exempt; 2 carries the paired difference and `T`. |
| M2 | closed | the ten orders checked by script: every ordered pair of distinct arms adjacent exactly twice and every arm twice in every position, within rounds; the three-arm square likewise (each ordered pair twice, each position twice); settle 30 s against the 28.7–29.0 s life. See n1. |
| m1 | closed | `F` in 2; 2 reports A−O (§6's contrast) and A−F (the decision's). |
| m2 | closed | §7 names PR 590's page with `pace=` and `askedAt` (present at `7b7241f17`, `page.js:17-18,107`) and what the driver owes. |
| m3 | closed | the page's ready as time base, why, and cross-base comparisons labelled. `__wtpacsReady` is set on the line before the first paced ask (`page.js:100-108`), as §7 says. |
| m4 | closed | a void rerun in the next round before its arm's slot with its own `o_r`; a last-round void scored apart. |
| m5 | closed | `D = t_closed − t_default`, `S + D = t_closed − t_end`. |
| m6 | closed | an advocate per option from a session that wrote neither PR 583 nor 590, before any round; the run waits. |
| n1 | closed | `t_ip` and `t_cmd`; `S ≥ 1.2 s` held or refuted only when both agree. |
| n2 | closed | 5 s after each OS line. |

§6 is unchanged: `git diff 9bded668d 363ae8df5` on the file starts at §7's line 253. Each refutation in §7's verdict
rules is still §6's, quoted.

## Blockers

None.

## Major

**M1. Measurement 3's switch, Wi-Fi back, has no anchors.** `t_end` is the Wi-Fi address's removal or the driver's
Wi-Fi-off stamp; `t_change` is "the first `change` row after `t_end`"; the change arms' void window is "`t_end` to
`t_default` + 5 s"; the re-check's early firing is "a dial before `t_default`". All four are written for Wi-Fi lost. At
Wi-Fi back there is no old path's end, and which `t_default` (logcat's line to Wi-Fi) and which window apply is not
said, yet 3 is scored there: its address clause on "the session `C` dialled at the type-changing `change`", and C's
voids and re-check on that window. Left open, the anchor is chosen after the rows exist, and it decides which of C's
rounds are void and whether a mobile-address session counts as the option's loss or its implementation's. Fix before any
round: at Wi-Fi back, `t_on` (the driver's Wi-Fi-on stamp on the phone's clock, with `ip monitor`'s address added beside
it), `t_default` logcat's switch line to Wi-Fi, `t_change` the first type-changing `change` after `t_on`, the void window
`t_on` to `t_default` + 5 s, and early firing a dial before `t_default`.

## Minor

* **m1. `T` and C9 read rows PR 583's page does not post.** §7's records list `fetch`, and `T` is "each `fetch` row's
  duration"; C9 expects "the `fetch` row fails". PR 583's `observe.js` posts one `fetch` row at the start and nothing at
  its end (`496f5881c`, *source*); PR 590's adds `fetch-done` and `fetch-failed` (`7b7241f17`, `observe.js:47-59`,
  *source*). §7 says the options are PR 583's and the page "PR 583's page"; it should name PR 590's branch as the page
  run, list `fetch-done`/`fetch-failed` in the records, and define `T` as the end row's `at` minus the `fetch` row's.
* **m2. Dials started by `online` are not counted.** PR 583's `networkChanged()` runs on `online` as well as `change`
  (`downloader.js:905-907`, *source*); §7 counts the dials started by non-type `change` rows and the re-check reads a dial
  "on a `change` that did not change the type", but a dial started by an `online` row is in neither. Count them per
  switch beside the others, and let the re-check read them.

## Nits

* **n1.** The Williams balance holds within rounds, as §7 says; the run is one sequence, and across the nine round
  boundaries each arm follows itself once and four ordered pairs (O→R, R→F, F→A, A→C) occur a third time (*derived*,
  script). With the 30 s settle past the old session's life this is immaterial in theory; worth one clause.
* **n2.** "`o_r` sets `a` exactly" overstates: the driver polls `ready` (`switches.py:170`), the switch command has its
  own latency, and the page paces by `setTimeout`, which drifts. `a = (504 + o_r) mod 937` is the nominal; the scored `a`
  is read from the rows (the last `askedAt` before `t_ip` or `t_cmd`). Uniform offsets keep the draw unbiased either way.

## Each arm, on its merits

Interleaved and paired (Williams, `o_r` per round), one settle, one reader state, one fixture per cell, voids applied to
every arm except the change arms' "no type-changing `change`", which is reported and rerun, not scored as a loss; each
option has an advocate before the run and a re-check for firing early, late or not at all. With M1 fixed, no arm can lose
to the setup that this review found; the options can still lose to Chrome not firing `change` on the phone, which C2
tests first.

## For the owner, in plain words

The fix closes all three problems the first review found, and the rest of its points: the settings file is now fetched
over the phone's radio and a check proves it, the moment Wi-Fi drops is varied by a fixed random list (rechecked here,
it matches), only the browser's "network type changed" signal counts, and the order of settings is balanced. One gap is
left that matters: the plan defines its timing marks for the moment Wi-Fi is lost, but the question "should we connect
over Wi-Fi before letting go of mobile" is scored when Wi-Fi comes back, and there the marks are not written down. They
should be, before the evening, so the answer cannot be shaped after the fact. Two smaller notes: the timing of the
settings-file download needs the newer version of the test page, and reconnects triggered by the browser's "back online"
signal should be counted too.
