# SWITCH-BEST-DESIGNS-REVIEW: findings

*2026-12-23, blind (this session wrote none of the work). Read: `docs/transport/evidence/switch-designs.md` on
`claude/switch-best-designs` at `5c03cf15b` (PR 712), against its brief and its sources (`network-change.md`,
`migration-mechanics.md`, `native-migration.md` §2–§5.3, `migration-arms-emulated.md`, `WIRE.md`, `ARCHITECTURE.md`, the
ledger's `PHONE-SITTING-1-READ/read.md`). Two advocates, subagents of this session that wrote none of the page: one for
reconnecting, one for moving; each finding below was checked by this session against the cited line. Nothing run but
arithmetic on committed rows.*

## Checked and right

* §6 item 6 (*derived*, recomputed here from `runner-cells/runs.tsv`, `a_ms + wait_ms`, asks before 600 ms):
  `lost-500-loss0-pace` D1 12/12 at 690–693 ms, E-os 11/11 at 691–693; `lost-500-loss1-pace` D1 11 at 692–694 and one
  at 756, E-os 16 at 674–694 and one at 4 138. The page's numbers reproduce. `emulated_rows.py:204` keeps the last ask
  (`asks = {f: t …}`): confirmed. The artefact claim stands.
* *AE*'s medians the page quotes reproduce from the rows: pace 58/58 ms, fill 17/18 ms (`runner-cells-appears-2`); fill
  194/184 ms (`lost-0-loss0-fill`); 694/685.5 ms (`lost-500-loss0-fill`); 108/190.5 and 108/315 ms (the pace cells).
* The admission arithmetic (half of 256: 64 readers with a standby), the keep-alive's 24 kB an hour (240 × 100 B; the
  advocate's theory, 120–160 B a pair with headers, gives 30–40 kB), frame sizes, `R_c`/`R_w`, the browser's 1.6–2.7 s.
* The brief's items are all covered; the problem it found has its fix row (SWITCH-WAIT-FIRST-ASK).
* Docs gate steps run here: `check_links.py` 3 unresolved before and after (none new); merged in a scratch tree onto
  `claude/release-v0` `d38be878b`: clean, `docs/lines/transport.md` 12 283 bytes (≤ 12 288). No CI ran on `5c03cf15b`.

## Blockers

* **B1. The derived ranges are wrong, in the headline, §1, §3, §4 and design.md's line.** (a) §1 L54–57: `ΔX` for
  262 144 B adds a whole `R` for the second window, but the window stalls only by `max(0, R − 240 000 B / rate)`,
  0–63 ms at 20–40 Mbit/s and `R_c` 49–111 ms (*derived*, both advocates): about 0.03–0.12 s, not 0.08–0.16 s; for a
  131 kB frame half received the bandwidth term is 0.013–0.026 s, not 0.03–0.05 s. (b) §4 L135 and L137 "−0.16 to
  +0.11 s": `R_c − ΔX` pairs the standby's smallest `R_c` with a `ΔX` built on the largest; on the page's own model it is
  −0.07 to +0.11 s (both advocates). (c) L135 "against a dial at the signal `−ΔX`: −0.16 to 0" takes M2's best case;
  *NM* §4: "E − D1 lies between `−ΔX` and `+R − ΔX`" (3R when the acknowledgement is not bundled, "not fixed by
  reading"): up to +0.11 s. (d) L140, the tunnel with the address kept: no path changes, so a reconnect design that
  keeps its old session (the page's own L117) resumes it as a move does; the −0.27 to −0.05 s, the only figure past a
  quarter second, credits moving with what both get (the reconnect advocate; the move advocate found it consistent with
  the terms: the fix says which design the row compares). (e) L70/L117/L138: a browser R1 at its best sends its ask in
  the session URL (`WIRE.md` L246 `?ask=frame:N`, "the server reads before accepting"; `ARCHITECTURE.md` L1431 "on since
  2026-10-02"), so `2.1–2.5R + X(F)`, not `+ R`; the false alarm's 0.2–0.6 s shrinks with it. The verdict (inside about a
  quarter second; the half-received frame the move's gain) survives and tightens, but every number it quotes moves.
* **B2. M3 against this server is ruled out without a source.** L75 "validate a probe; multipath support (quinn has
  neither at 0.11.19, *MM* §3)": *MM* §3 reads "**no** client probe API" for quinn and does not read whether a quinn
  server answers a probe from a new address. If it does, M3 (a neqo or quic-go client probing at the warning) ties or
  beats the standby (−ΔX to 0, the page's own M3 row), which contradicts the headline's "loses one round trip to a
  reconnect that already holds a connection open" and §7 item 4's "the one design here with a predicted win". Read it
  (quinn-proto at the release's pin: a PATH_CHALLENGE from an unvalidated address on a connection that has not moved),
  or say "not read" and mark the headline and §7 item 4 provisional on it.

## Not blocking

* M1. L43: "0.08–0.20 s … 21 switches": *S1* §3 has 0.08–0.20 for cell S's 20 and 0.23 for step 2; over 21, 0.08–0.23.
* M2. L45 vs L145: 1.3–2.6 s is "`D_wt` and the re-dial", then given as `D_wt − D_os`; an app pays a dial too, so the
  browser's extra cost is overstated by about the app's own dial.
* M3. L221–222 misquotes *NM* §5.3's rule: it is a median over 0.15 s **and** positive in 9 of 12 **and** the pace median
  above −0.15 s.
* M4. §3 omits a move's benefit *NC* §2 lists ("a login per session": a single-use credential refuses a re-dial,
  *theory*) and a reconnect's dependence on the TLS ticket cache for its 2R (a cold dial +1 R).
* M5. L49 "reset on every move" vs L115 "kept only on a port-only rebinding": the second holds only for an IPv4 server
  socket (*MM* §3); on this dual-stack server every move resets.
* m1. L116 "the 8th re-dial pays the Retry" vs L118 "over 8 in 30 s": one count.
* m2. L24–26 and §3's "also by": an ask by offset and a resumable session are a wire, server and client change or
  theory; say the cost beside the claim.
* m3. L138 "SHORT-DROPS's subject" and L238 "Appended as a fix row": ledger words in `docs/` (CLAUDE.md §Names).
* m4. L74's 2R comes from path validation as much as from loss detection (the move advocate); the number stands.

## Verdict

Two blockers; not ready to merge. SWITCH-BEST-DESIGNS-FIX and its review appended (M1–M5 and m1–m4 in the fix).
