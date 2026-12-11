state: done
started: 2026-12-11 19:01 UTC
heartbeat: 2026-12-11 19:05 UTC
by: zYp1FvAR
outputs: claude/work-ledger docs/queue/PHONE-ROUND-SITTING-RANKED-REVIEW/ (read.py, this review's own reader; read-out.txt, its output; sitting-reader-out.txt, the sitting's tools/ranked_read.py run on the same rows with claude/device-round-mobile as the kit's tree, for the cross-check); no PR, nothing merged, no fix row (no blocker)
## Resume
Done 2026-12-11 19:05 UTC. Nothing to resume.

## What was checked (blind: this session ran none of the sitting)

* **The rule before the first row.** Rule committed `4e1f9a2c9` 12:50 UTC; amended `0ce619615` 13:05, `205a50be4` 13:57,
  `293501909` 17:00, each before the setup check (17:00:24) and the first counted row (J1-B, 17:15:10). The §Rule text at
  `293501909` and at the sitting's end (`4abe93075`) is identical (diffed). **Met.**
- **The arms' controller and stream mode.** The banners are quoted in the status file only; the setup check's directories
  (`check-A/`, `check-B/`) hold rows and a seed, not `host-arm.sh`'s banner line (m1). Read independently from the server's
  own path rows instead: every B session without loss starts at `cwnd` 12 000 B (cubic's initial window), every A session at
  249 731-249 926 B (quinn `bbr`'s), in all 16 counted blocks (*measured*). The stream mode is printed by neither commit; it
  rests on the commit alone, as the status file says.
* **The verdict by the rule, with a reader of this review's own** (`read.py`: measures, pairing, interval and floors re-written,
  not imported). It agrees with the sitting's `tools/ranked_read.py` on every verdict; byte counts differ by under 0.1 % (span
  edges). Floors: this reader takes last night's spread for every measure it has (the rule lists some); no verdict moves (n2).

## Verdict (the rule's; A = `54d92c0b6` ranked + `bbr`, B = `62a084283` one stream + `cubic-restart`; A − B paired)

| cell | time measures | bytes the host sent (server's and host counter) | server lost | phone received |
| --- | --- | --- | --- | --- |
| J filled, filling (8 pairs) | all not decided (Lossless on frame 0: ×0.85-0.90, intervals cross 0) | not decided | not decided | **tie** |
| D view (6) | not decided | not decided | not decided | **tie** |
| D exact (6) | **help**: scroll median wait 2 590 → 1 980 ms, longest 5 134 → 4 523 ms; fill ×0.87 [interval wholly below 0, inside the floor]: not decided | **cost ×2.2**: 99.5 → 220.1 MB (host counter 102 → 226 MB) | **cost**: 9.2 → 126.2 MB | **tie** ×1.04 (90.8 → 94.3 MB) |
| D level (6) | first picture **tie**; fill ×0.90, not decided; the rest not decided | **cost ×2.1**: 86.6 → 182.5 MB | **cost**: 6.6 → 99.8 MB | **tie** ×1.03 |
| T webtransport (8) | scroll median wait **tie**; the rest not decided | not decided | not decided | **tie** |
| T websocket (8), the control | not decided, none a cost or help | **tie** (host counter) | — | **tie** |

* **No failed open** in either arm (50 an arm in whole pairs), so no cost by failure.
* **Survival** (Wi-Fi, 4 runs a cell an arm): no withheld frame, every fill completed, both arms: **no cost**. O's `back`: A
  95.5, 15.7, 102.6, 15.4 s; B 100.3, 35.1, 92.4, 26.3 s: not every A below every B, so **not decided**. A lead only: at 10 s
  A's two backs (15.4, 15.7 s) are below B's two (26.3, 35.1 s).

**Bytes, measured and derived.** For A's exact and level opens the host put out 67-136 Mbit/s averaged over the open (one
second peaks to 267 Mbit/s in the sitting) while the phone received 31-40 Mbit/s in both arms; B's host rate was 26-40 Mbit/s.
Server sent − server lost ≈ the phone's received bytes in both arms (A exact 220.1 − 126.2 = 93.9 MB against 94.3 MB;
B 99.5 − 9.2 = 90.3 against 90.8): the extra is dropped between the host and the phone's interface (*derived*). Where it is
dropped is not known: the host's path caps at 52.95 Mbit/s down (`docs/transport/evidence/host-ceiling.md`, 4 runs), above
the phone's 31-40, so the carrier's link is the slower; whether the carrier counted the dropped bytes towards the plan is
**not known** (a carrier may count at its gateway, upstream of its radio's queue: *theory*, unsourced here).

**Beside RANKED-ADOPT's relay prediction** (*theory* in the rule): jump ×0.08-0.48 and fill ×0.16-0.70 on lossy or deep
links, ties on clean ones. Here the jump and the fills come out near ×1 (none decided): this carrier at this hour behaved
like the relay's clean form for view-sized transfers. The bytes went the other way from "near ×1 where the link loses little":
on the long transfers (exact, level: 80-100 MB a visit) A sent ×2.1-2.2 and lost 55-57 % of what it sent, the relay's LOSS
form's shape (×1.6-2, a third to a half lost), on a link where B lost 8-9 %. On the view-sized ones (J, D view, T: 7-25 MB)
A sent ×0.91-0.96 and lost less than B.

## Findings

* **Blocker**: none. No fix row.
* **m1** The setup check's banners (`host-arm.sh` prints `banner transport=…`) are not kept in `check-A/`, `check-B/` or any
  block; the controller is confirmed from the path rows above. A next sitting copies the banner line into each block.
- **m2** `phone-bytes.log` holds one `0 0` sample (unix ms 1797009897884) where adb dropped at J1's start, then the counter
  resumes; no counted open's span reaches it (the first is later), so no reading moves; a reader that spans it would read
  −3.2 GB. `tools/phone-bytes.sh` should write nothing when the read fails.
* **m3** O-press reads the fill only: in 7 of 8 runs (both arms) the Lossless press is still `waiting` at the run's last
  sample, about 2 s after Wi-Fi returns; the cell does not see whether the press is answered after the return. No arm
  difference follows from it.
* **n1** §Noise lists 10 % where last night's spread is lower (J filled Lossless 6 %, J filling first picture 5 %, J filled
  fill 9 %): the figure listed is the kit's tenth, the larger, so the floor is right.
* **n2** §Noise gives no spread for J filled first picture (15 %), D exact first picture (11 %), D level first picture (23 %);
  for the scroll waits the rule takes the kit's fixed 17 ms; this reader tried both and no verdict moves.
* **n3** The rule's "LOSS K: 28.8 MB sent, 13.6 lost, against 14.4 and 0.16" cites `lab/ranked-adopt/verdict.txt`, whose
  LOSS K row is A 25.21 / 8.51 MB against P 16.25 / 0.40; the quoted figures are in `docs/adr/stream-shape.md`:482 on the
  same branch (RANKED-LEVERS-REVIEW M2). The shape quoted holds either way.

## Result

1. Rule before every row: met (12:50, amendments to 17:00; first counted row 17:15; text unchanged after).
2. Arms: B starts every session at 12 000 B, A at about 249 750 B (path rows, every block): `cubic-restart` and `bbr` as labelled.
3. Times: no cost anywhere; one help (D exact's scroll waits, −617 ms, ×0.76); everything else not decided or a tie. No failed open.
4. Bytes: D exact and level cost ×2.1-2.2 sent and ×14-15 lost from the host; the phone received the same in both arms (tie).
5. Control (T websocket): ties on bytes, no time decided either way: the arms' switch did not move the TCP path.
6. Survival: no cost; not decided on `back` (10 s runs favour A, 2 against 2, a lead).
7. Findings: no blocker; m1-m3, n1-n3 above.
8. Fixtures and limits: one phone (Galaxy S23, Android 16, Chrome 158.0.8127.107), one carrier at one place, 16:59-18:35 UTC,
   LTE; one host (2 vCPU, the path's cap 52.95 Mbit/s down, 4 runs; the phone's 31-40 Mbit/s sits below it, so nothing here
   claims past it); the `-stats` builds; `dbts_b1` (view `q8-g8`, exact, level); 6-8 pairs a mobile cell, 4 survival runs a
   cell an arm (n too small for intervals there; at n = 6-8 the interval is the pairs' min and max); survival on home Wi-Fi only;
   the phone warm (31.5-38.2 °C).
9. Line doc: no line file for the phone round or transport is on `claude/work-ledger`; the coordinator carries this verdict
   to `docs/lines/transport.md` on its line branch and to BBR-COST, which the row's brief names as using these bytes.

**For the owner, in plain words**: on your phone's mobile link, the new release (a stream per frame and BBR) was not
measurably faster or slower than the old one for the jump, the first picture or the fills: the link behaved like the "clean"
case of the lab relay, where the two were expected to tie. One thing was faster: scrolling through the exact series, where
the wait for each frame dropped from about 2.6 s to 2.0 s. The real difference is data. On the long downloads (the exact and
level series, 80-100 MB each), the new release pushed out about twice the bytes from the server, and more than half of
those were thrown away on the way to your phone, because BBR guesses the link is faster than it is and overfills it. Your
phone itself received the same amount with both versions, so the waste is on the server's outbound side and the network in
between; whether your carrier billed you for the thrown-away part we cannot tell from these numbers. On the short downloads
the new release was as thrifty as the old. Nothing failed, no frame was held back after a dropout, and the WebSocket control
did not move, so the comparison is clean. This is what BBR-COST is studying; it does not block the release by the sitting's
rule (no time cost), but it is a real cost on long transfers.
