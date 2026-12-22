# STAND-IN-AUDIT-FIX-REVIEW: findings

*Blind review, 2026-12-22, of `docs/queue/STAND-IN-AUDIT/page.md` at `65f058833` (claude/work-ledger) against
`e071ad929`, the brief (`docs/queue-measure-2026-12-22.md` §STAND-IN-AUDIT-FIX-REVIEW and §STAND-IN-AUDIT-FIX) and
`docs/queue/STAND-IN-AUDIT-REVIEW/findings.md`. A paper review: nothing was run, as the page runs nothing.*

## B1: closed

The rule as now stated: shipped defaults, then open decisions; within each, a real reading already against the verdict,
then **yes**, then **can** / **in part**, then **unlikely**; ties to the cheaper real run (a reading of runs planned for
something else, a planned step of its own, a new run off the phone, the phone by its data). Read row by row against the
*decision* and *cheapest real run* columns:

| # | group | grade | tie-break | in order |
| --- | --- | --- | --- | --- |
| 1 `bbr` | shipped (2026-12-11) | real reading against | — | yes |
| 2 K = 0 | shipped: `nearby` is `?preset`'s default (`defaults.md` at `aa8e4958e`), its K = 0 (KEEP-AHEAD-DEPTH's brief: "K = 0, *nearby*'s") | yes | a new run off the phone (runner namespaces) | yes, above 3 |
| 3 pacing, T2 | shipped | yes | the phone by its data (about 10 MB) | yes |
| 4 `decoders` | shipped | can | — | yes |
| 5 keep-ahead order | shipped (decided 2026-12-18) | unlikely | a reading of planned cells | yes, above 6 |
| 6 `optimizeForLatency` | shipped (`defaults.md`: on) | unlikely | a phone run, no data | yes |
| 7 SENT-BYTES, JUMP-WAIT | open | yes / in part | a reading of planned cells | yes, above 8 |
| 8 WebSocket's place | open (T6) | yes | the visit report, then a hospital try | yes |
| 9 port-only change | open | unlikely | a reading of planned cells | yes, above 10 |
| 10 app shell's relay | open | unlikely | a planned step of its own | yes |

The rule and the order agree on every row. The added top grade (a reading outranks a prediction) is stated with its
reason, as the brief allowed. Sections renumbered to match the table; the plain-words section follows the new top three
(`bbr`, K across a switch, pacing).

## m1 to m5: each closed

* **m1** closed: case 1 and the plain words say 1.6 GB in all, 0.8 GB of it mobile data (derived: 20 × 41 MB).
* **m2** closed: case 7 now quotes the brief, "shows in 1.8 to 3.9 s on our client", found verbatim (across a line
  break) in §JUMP-WAIT, and says its plan proposes a product change from it (its *Rule*, fixed in the brief).
* **m3** closed: `optimizeForLatency` ranked as case 6 (unlikely); the native pack under *Already said*. Quotes found:
  `defaults.md` row "7–28 % faster a frame", `prefer-software`; `decode/README.md` §WebCodecs without a flush, "headless
  Chromium 141", "each unit gives its frame before the next is sent"; `client/design.md` "decided on a cloud host".
* **m4** closed: case 3 keeps `--initial-rtt-ms` as T2's live half; F1 now names `transport-conclusions.md` §9 item 3,
  "the default is quinn's 12 000", found verbatim at `aa8e4958e`.
* **m5** closed: *What was read* names the seven status files; each exists, and the quotes checked from them
  (HTJ2K-TRANSPORTS-RUN-FIX, EMULATOR-PILOT-FIX, RELAY-HOP-COST-FIX, SHORT-TRANSFER-GAP-FIX) are found there.

## Nothing else changed

`git diff e071ad929 65f058833` touches only this page. Section by section, every change is B1's order and rule, a
tie-break clause in four *cheapest run* cells ("none of its own", "read", "on a runner … no phone data of its own"),
case 2's opening clause naming K = 0 as shipped, or m1 to m5. Cases 4, 8 (was 4), 9 (was 8) and 10 (was 7) are
unchanged word for word; *Limits* unchanged.

## Notes (none blocks)

* **n1.** Case 6 quotes "7–28 % faster a frame" as the option's gain; `decode/README.md` §WebCodecs without a flush,
  *corrected 2026-11-04*, says those arms differed in both the flush and `optimizeForLatency`, so the figure is not the
  option's alone. The case's theory (the option decides when a frame comes back) does not rest on it; the verdict
  stands. The same applies to `defaults.md`'s row, whose source is cited as `docs/av1/README.md` (WCLAT).
* **n2.** The native pack's "decided on a cloud host" is §Open's sentence (line 195), not the §Decided 2026-12-05 row's;
  the parenthesis reads as if it were the row's.

## Verdict

B1 closed, m1 to m5 closed, nothing else changed: no blocker. Nothing to merge: the page is on `claude/work-ledger` at
`65f058833`, its only home.

## For the owner, in plain words

The audit's list now does what it says: everything the release already ships comes first, ranked by how likely a real
test is to overturn it, then the open questions the same way. Its top three are the server's congestion method (a real
test already leaned the other way), the viewer's default of not fetching ahead when the phone changes network, and the
server's even pacing at the start of a transfer. The five small corrections asked for are all in, and nothing else on
the page moved. Two notes remain that change no verdict.
