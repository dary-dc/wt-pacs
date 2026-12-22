# The default handshake before and after the repeated-Initial reply's removal

Old tree `524e57ed0` (claude/release-v0), new `e2c05eff3` (claude/quic-patch-out). Each tree gets the ignored test
`default_handshake_probe` (`probe-old.diff`, `probe-new.diff`; the new one re-adds the removed helper
`dial_with_first_answers_swallowed` unchanged): default `TransportTuning`, loopback relay 25 ms each way, the server's
datagrams in the first `PROBE_SWALLOW_MS` after its first dropped. Debug test binaries, one cloud container.
Six rounds, each swallow 0 and 25 ms, 5 dials an arm a round, arm order alternating by round: 30 dials an arm a cell.
Rows: `handshake-rows.txt` (`tree sw round PROBE <handshake µs> <server bytes per client round>`).
`quinn-proto-src.diff`: the patched quinn-proto source, old → new (36 lines removed, none added).

| swallow | old median (min–max) ms | new median (min–max) ms |
| --- | --- | --- |
| 0 | 58.4 (56.5–61.1) | 58.7 (56.5–60.3) |
| 25 ms | 1 059.2 (1 057.5–1 062.8) | 1 059.1 (1 057.3–1 062.6) |

Every clean dial drew 1 392 B in one round in both. With the first flight swallowed, the client's repeats drew 48–49 B
(an ACK) each in both, 96 B in three old dials (two ACKs in one window), and the flight came at the server's PTO.
Limits: loopback, a quinn client, debug builds; times compare the two arms only, not a link or a browser.
