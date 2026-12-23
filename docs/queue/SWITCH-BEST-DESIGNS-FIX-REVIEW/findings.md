# SWITCH-BEST-DESIGNS-FIX-REVIEW: findings

*2026-12-23, blind (this session wrote none of the page, its review or its fix). Read: PR 712,
`claude/switch-best-designs` `5c03cf15b..5b6df4623` (two commits: `82caac54d` the page, `5b6df4623` design.md's line and
the line doc), against `SWITCH-BEST-DESIGNS-REVIEW/findings.md` and the sources the page cites at `claude/release-v0`
`d38be878b`. Nothing run but arithmetic and a source read.*

## Nothing else changed

Every hunk of `5c03cf15b..5b6df4623` maps to a finding: headline (B1, B2, M1, M2, m2); §1's table (M1, M2, M5) and `ΔX`
(B1a); §2 R1 (B1e), M2 (B1c, m4), M3 and the probe block (B2), the notice line (M2); §3 rows (B1a, B1e, M4's two new
rows, M5, m1, m2); §4 (B1b–d, m3); §6 items 1 and 5 (B1b, B2); the cells (M3, M2); the owed list (m3); a "Claims
corrected" table (the disk-access.md §2 form); fixtures (B2); the owner's paragraph (M1, B1). `design.md`: one line (M1,
B1). `docs/lines/transport.md`: the PR number. No other file.

## B1: closed (*derived*, recomputed here)

Terms: `r` 20–40 Mbit/s, `R_c` 49–111 ms, window 240 000 B (1.92 Mbit: 96 ms at 20, 48 ms at 40), half received.
* 262 144 B: half's term 26.2–52.4 ms; stall `max(0, R − 1.92 Mbit / r)` 0–15 ms at 20, 1–63 ms at 40; corners 27–89 ms:
  **0.03–0.09 s** as the page. 607 kB: 61–121 ms, both halves need two windows so the stall cancels: **0.06–0.12 s**.
  131 kB: 13–26 ms: **0.013–0.026 s**. The 464 kB fixture (not on the page): 47–109 ms, inside 0.01–0.12.
* Against a standby, `R − ΔX` with `R` one term per corner: lowest −72 ms (607 kB, 20 Mbit/s, `R` 49); highest
  `R` 111 with `ΔX` → 0: **−0.07 to +0.11 s**. Against a dial, `[−ΔX, +R − ΔX]`: **−0.12 to +0.11 s**.
* Tunnel against a dial, `−(R + ΔX)`: 111 + 121 = 232 ms to 49 + 0: **−0.23 to −0.05 s**; 0 against a reconnect that
  keeps its session (the page's own §3 short-drop design).
* Browser R1 false alarm on Wi-Fi, `2.1–2.5 R_w + ΔX` (`R_w` 33–48 ms, 26.9–37.6 Mbit/s, so no stall: 1.92 Mbit takes
  51–71 ms > `R_w`): 69 + 0 to 120 + 90 ms: **0.07–0.21 s**. The URL ask: `WIRE.md:246` "`?ask=frame:N` or `?ask=fill:A-B`,
  which the server reads before accepting the session"; `ARCHITECTURE.md:1431` "**on** since 2026-10-02"; today's
  re-dial asks "one RTT after the session is ready" (`network-change.md` §2): the page's "a client change" stands.
* Browser against app: 1.6−0.23 … 2.7−0.08 = 1.37–2.62 (**1.4–2.6**); less `3.1R + X(F)` 0.29–0.63: **0.7–2.3**; less
  `2R + X(F)` = 0.29−1.1·0.049 … 0.63−1.1·0.111 = 0.24–0.51: **0.9–2.4 s less `D_os`**.

## B2: closed (*source*, read here)

quinn-proto 0.11.19 built by `scripts/patch_crate.sh quinn-proto DIR` (checksum verified, three patches applied) and the
unpatched crate. Every cited line reads as quoted: `mod.rs:2832–2838` [2797–2803] the probing frames; `:2856–2857`
[2821–2822] `self.path_responses.push(number, token, remote);`; `:856–857` [854–855] "Send an off-path PATH_RESPONSE.
Prioritized over on-path data to ensure that path validation can occur while the link is saturated."; `:3078–3080`
[3043–3045] the move only on a non-probing packet; `:3121–3122` [3084–3085] the fresh challenge; `:1133–1134` [1131] the
drop without `remote_may_migrate` (`:3862–3866`, the server's `migration`); `paths.rs:83` `validated: false`, `:160`
`!self.validated && self.total_recvd * 3 < self.total_sent + bytes_to_send`; `server/src/transport/server.rs:293`
`quic.migration(true);`. The page's derivation (a probing move times as M2 against this server) follows from them.

## M1–M5, m1–m4: closed

M1 0.08–0.23 with the split stated; M2 the app's own dial subtracted; M3 the rule verbatim (`native-migration.md:343–344`);
M4 two §3 rows, labelled theory; M5 corrected the other way, rightly: the release's `port-only-mapped` patch compares
`to_canonical()` (`mod.rs:3105`), `port-only-change.md` §Verdict, so the review's "every move resets" was out of date;
m1 one count ("from the 8th"); m2 each price beside its claim; m3 no ledger word left (`grep`); m4 the M2 row names the validation.

## Minors (no fix row; for the gathering row)

* n1. The headline's and §4's ranges hold at the page's convention, half a frame received (stated in §1), with `ΔX` → 0
  at a frame's start for the upper ends; a switch near the end of a 607 kB frame at 20 Mbit/s gives `ΔX` ≈ 0.24 s
  (*derived*). "On every switch with numbers" could say "half a frame received".
* n2. §3 quotes *MM* §2 as "reach half of 16"; it reads "reaches half of 16" (`migration-mechanics.md:144`).
* n3. Outside this PR: `migration-mechanics.md:166` "neither diff touches the code read" and `:27` predate the
  port-only patch, which changes `migrate()`; the page now follows the patch, *MM* does not.

## Checks

`check_links.py`: 3 unresolved on `claude/release-v0` `d38be878b` and on the scratch merge (none new). Scratch merge
`--no-ff` onto `d38be878b`: clean; `docs/lines/transport.md` 12 286 bytes (≤ 12 288). No CI check ran on `5b6df4623`.

## Verdict

No blocker. Ready to merge: `claude/switch-best-designs`, `5b6df4623` (PR 712; this row does not merge it).
