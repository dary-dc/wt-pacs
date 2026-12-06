state: done
started: 2026-12-06 09:37 UTC
heartbeat: 2026-12-06 10:00 UTC
by: zrb42hyr
outputs: `claude/cell-profiles` at `0ab8469f0` (from `main` `ab2cc0fb0`): `lab/links/forms.json`, `lab/links/check_forms.py`, `docs/transport/link-profiles.md` §5, `docs/transport/design.md` one line; read-back rows, gate log, mutant in `docs/queue/CELL-PROFILES/`; no PR (the brief names none); CELL-PROFILES-REVIEW appended
## Result (2026-12-06 10:00 UTC)

1. **Five relay forms** in `lab/links/forms.json` (one-way delay; down/up kbit/s; queue; random loss): `lte` 19 ms, 50 000/19 000,
   800 ms, 0.06 %; `lte-weak` 26, 7 000/4 300, 1 800 ms, 0.06 %; `lte-trace` `lte` with mahimahi's Verizon-LTE-short downlink (mean
   5 028); `5g` 22, 100 000 (capped)/100 000, 400 ms, 0.01 %; `wifi-weak` 13, 40 000/20 000, 500 ms, no random loss. Each number a
   source's percentile or arithmetic on one (*derived*), quoted in `link-profiles.md` §5; sources read today: Huang et al. SIGCOMM 2013
   (LTE loss bound 0.06 %), Xu et al. SIGCOMM 2020 (5G NSA 21.8 ms one way, 100 Mbit/s up, buffer 2.5x for 5x capacity, loss beyond the
   radio bursty), Das et al. CoNEXT 2017 and Sui et al. MobiSys 2016 (Wi-Fi queue tails); the rest reused from `link-conditions.md`.
2. **Not reached by the relay**: 5G's downlink (880 Mbit/s mean; capped at 100), every profile above 100 Mbit/s, a 2 ms path.
   **Not modelled**: jitter as a distribution (no source gives one; the queue and the trace carry the variation), a radio's burst
   length (no Gilbert-Elliott form), handovers, the idle radio, a neighbour.
3. **Read back** (*measured*, `check_forms.py`, one 4-core cloud container, UDP plane, open loop at 1.5x): fixed-rate forms within
   0.8 ms of their delay, 0.1 % of their rates, 2 ms of their loaded round trip (0.44-1.85 s); `lte-trace` as a trace's first 10 s
   (3.9 Mbit/s, 1 058 ms); one `lte` run in three `VOID`. A mutant relay with a quarter of the queue read 151 ms against 527: caught.
4. **Gate** `--quick --no-browser` on `0ab8469f0`: GATE OK, 395 s (the browser steps, decoders' rebuild, absence checks and
   fixture-bound steps skipped by name in `gate-0ab8469f0.txt`).
5. **Removes nothing**; proposes nothing removed (§4's netem forms stay for a host with netem). `docs/lines/transport.md` is only on
   `claude/transport-line`, so the line is updated through V0-INVENTORY's T2 here; that branch's T2 row owes the same pointer.

No owner decision is asked. Owed: CELL-PROFILES-REVIEW, then IW-REAL-RTT on these forms.

**For the owner, in plain words.** Our link emulator (the relay) needed settings that look like real phone links, each backed by
a published measurement instead of guesses. There are now five: LTE as most people get it (50 Mbit/s down, about 40 ms idle, but
up to 0.8 s when the network's buffers fill under a download), LTE at its worst common case (7 Mbit/s, up to 1.9 s loaded), LTE
replaying a recorded drive so the speed changes second to second, 5G (fast and lower-latency, but the emulator can only go to
100 Mbit/s, so it is a slowed-down 5G), and a weak Wi-Fi (40 Mbit/s, half a second loaded). A small script confirms the emulator
really produces each one: delays, speeds and loaded delays came out within a few milliseconds and a tenth of a percent. Nothing in
the product changed; the next row uses these to test whether a larger first burst of data (the initial window) speeds up the
first picture on such links. These are plausible links assembled from studies of different places and years, not a measured phone.

## Resume
Claimed 2026-12-06 09:37 UTC. First due row by table order (GROUP-HOLD-LOSS-REVIEW claimed by another session at 09:36; ELEMENT-STEP-REVIEW's input
`claude/us-element` moved 09:34; FMP4-WT-REVIEW not before 09:45). Next: read `link_impair.py` and V0-INVENTORY's transport lines,
gather published mobile/Wi-Fi measurement studies, write the forms.

2026-12-06 09:43 UTC: pushed `0f3b7d474`: five forms (lte, lte-weak, lte-trace, 5g, wifi-weak) in `lab/links/forms.json` and their read-back
`check_forms.py`; `lte` read back exactly (idle 38.7 ms, 50 002 of 50 000 kbit/s, up 18 990 of 19 000, loaded 838 of 839 ms, self-timing
p99 0.22 ms). Sources: `docs/transport/link-profiles.md` and `link-conditions.md` (already sourced, reused), plus read today: Huang et al.
SIGCOMM 2013 (LTE: retransmission median 0.06 %, in-flight > 1 200 KB), Xu et al. SIGCOMM 2020 (5G NSA one-way 21.8 ms, UL 100 Mbit/s,
bursty buffer loss), Das et al. CoNEXT 2017 (Wi-Fi downlink queue tails). Next: the full read-back (`python3 lab/links/check_forms.py`,
TRACES=lab/.traces with Verizon-LTE-short.down fetched as profile_cells.sh does), then `link-profiles.md` §5 and the transport line.

2026-12-06 09:46 UTC: pushed `0ab8469f0`: `docs/transport/link-profiles.md` §5 (the forms, sources quoted, what the relay cannot reach, the read-back),
`docs/transport/design.md`'s line. Raw read-back rows: `docs/queue/CELL-PROFILES/readback.txt`. Running: `scripts/gate.sh --quick
--no-browser`. Next: the gate's result, V0-INVENTORY T2's line, the result.

2026-12-06 10:00 UTC: done.
