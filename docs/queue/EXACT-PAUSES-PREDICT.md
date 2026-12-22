state: done
started: 2026-12-22 21:36 UTC
heartbeat: 2026-12-22 21:41 UTC
by: hWU6NmQv
outputs: claude/work-ledger, 0a45b742e (predictions), 92b07b3b0 (brief), 716ff3cde (line doc); no PR

## Resume

2026-12-22 21:41 UTC: Predictions pushed 0a45b742e; brief corrected 92b07b3b0; next: line doc (transport), then done
2026-12-22 21:41 UTC: Predictions pushed 0a45b742e; brief corrected 92b07b3b0; next: line doc, then done
2026-12-22 21:36 UTC: Claimed 21:37; reading exact-behind-fill.md §2,§4,§5 at 050087d5b and LINK-CEILING/READ-AHEAD-O1 inputs; next: write docs/queue/EXACT-PAUSES-FILL/predictions.md in /tmp/wt-ledger, push, then correct EXACT-PAUSES-FILL's brief sentence in queue-measure-2026-12-22.md
2026-12-22 21:36 UTC: claimed. Next: the brief.

## Result

Done. `docs/queue/EXACT-PAUSES-FILL/predictions.md` at `0a45b742e`: every §5 cell (LOSS, DEEP18, LTE, CLEAN; window and read-ahead; no host cell) and arm (release, P, B, P+B, P+R, P′ in read-ahead) has a predicted Δ for the press, J1, first picture, refill and bytes sent twice, each labelled and traced to `exact-behind-fill.md` (`050087d5b`) or `link-ceiling.md` (`708615b98`) lines, with what refutes it. Written before any run: no EXACT-PAUSES-FILL status file, page or branch existed (read 21:40 UTC).
Predictions, *derived* from §2/§4: P and P′ tie (the fill's buffered bytes, ≥ 1.9 MB, cover the 2.15 MB frame), so P is predicted not adopted; B alone ties; P+B gains 0.70-0.78 s on LOSS and 0.66-0.86 s on DEEP18; P+R falls between P and P+B (the client cancels each buffered stream only once it arrives); LTE and CLEAN tie under window (64 ms and the decode are all there is to gain); J1 and the first picture tie.
Found: §5's read-ahead press "as READ-AHEAD-O1 ran them" (1 s) falls before the keep part starts on LOSS and DEEP18 (READ-AHEAD-O1.md:34); both readings are predicted, the run's page picks one. The model leaves ~0.55 s of LOSS's excess and ~0.34 s of CLEAN read-ahead's unexplained, said on the page.
EXACT-PAUSES-FILL's brief corrected in place at `92b07b3b0` (first wording kept quoted); `docs/lines/client.md` at `716ff3cde`. Fixtures: §5's (`dbts_b1`, the relay, headless Chromium, 4 vCPU); nothing built or run.
For the owner: before anyone times the "pause the download while the lossless picture comes" change, this page writes down what the theory expects, so the result cannot be bent to fit afterwards. It expects the plain pause to do almost nothing, because by the time you press, the server has already handed more of the download to the network than the lossless picture's own size; the pause only helps when paired with a smaller server send buffer (about 0.7-0.9 s faster on the slow test links), and less surely with cancelling the download's streams.
