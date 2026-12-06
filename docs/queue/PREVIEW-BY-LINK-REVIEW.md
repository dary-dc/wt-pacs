state: done
started: 2026-12-06 16:36 UTC
heartbeat: 2026-12-06 16:39 UTC
by: 4hSGxSpd
outputs: findings here; PREVIEW-BY-LINK-FIX and -FIX-REVIEW appended to docs/queue-2026-11-30.md (B1); docs/lines/client.md on claude/preview-vs-preview dd700ef1c; nothing merged
## Resume
Done 2026-12-06 16:39 UTC. Nothing to resume. PREVIEW-BY-LINK-FIX is next (a session that wrote neither PREVIEW-BY-LINK nor this review).
## Findings
Read: claude/preview-vs-preview 5131e8052 and b3f9f486c against 7fc24f5ae (§13, lab/resolution-preview/ceiling.py,
preview-run/ceiling.txt, docs/lines/client.md). Re-run: `python3 lab/resolution-preview/ceiling.py docs/client/evidence/preview-run/rows.jsonl`
prints ceiling.txt byte for byte. Every §13.1 cell's ratios, ranges, A/A and gains match it (*measured* ratios, *derived* gains).

**B1 (blocker for §13.6, not for the verdict) · The pre-registered cell's start readings cannot see its own host.** The WICG
draft §13.3 quotes (fetched here, sha256 `0e287090317b`, the same) says of `downlink` and of `rtt` alike: "based on recently
observed application layer throughput across recently active connections, excluding connections made to private address space
[[!RFC1918]]" (`rtt`: "excluding connections made to private address space [[!RFC1918]]"). §13.6 serves from "a laptop on the
same Wi-Fi as the phone" (`DIAL=<the laptop's Wi-Fi address>`, `adb reverse` to loopback): the session is never in those
readings (*theory*, from the spec's words; Chromium's estimator not read for this). So the prediction "`downlink` reads 10 on
every link above 10 Mbit/s" is not what the cell can test, and verdict branch (3) ("only if one recorded start reading separates
the two links' loads") would read readings of other traffic, or of none: it falls to (1) by construction, or separates by chance.
In a deployment the host is public, so the cell would not measure what it is for. Fix before any run: say so, and either name a
public-address host for the readings or drop them from branch (3) and re-state its prediction.

**M1 · Two bases for "the faster pack" in one section.** FRAME-PACK-DEFAULT's numbers (aab3de931, §3.5: `dbts_b1-q8-g1` A 251 ms,
D ÷ A 0.555, fill 0.587; checked) are at G 1, one decoder; PREVIEW-RUN's V is G 8 on two decoders (*d*_V 103.6 ms, §5). §13.1
subtracts an *absolute* saving (251 × 0.445 = 112 ms) from V's first, but scales V's rest of fill and §13.2's *G*_R by the
*ratio* (0.587; *d*_V × 0.555 → ~81 Mbit/s). If the pack's cost is per pixel, so the same 112 ms per frame at G 8 (*theory*),
*d*_V' ≈ (207 − 112) ÷ 2 ≈ 48 ms and *G*_R ≈ 98 Mbit/s, above CLEAN's 90 (*derived*). Re-derived here with the script's own
floor: at fill factors 0.587 / 0.54 / 0.50 / 0.46 the CLEAN viewable gain is 344 / 272 / 211 / ~150 ms (R ÷ V' medians 0.73 /
0.77 / 0.82 / 0.87); LTE and LOSS stay V's (1.36–1.51, 2.19–2.60). **The verdict only strengthens**; the section should use one
basis or state both with this range.

**N1 · `dbts_b1` LTE *viewable*'s gain is 174 ms, not 0** (V 3 370 against R 3 196, medians; ceiling.txt): a tie by §7, so
write "174 (a tie)", as the column is a gain in ms.
**N2 · §7's table (line 238) gives *G*_R "97 on the round's phone"**; §13.2 says the phone's *d*_V is unknown. Reconcile: name
that figure's source and whether it stands; with it, at the faster pack, the phone's *G*_R would be ~175 Mbit/s on the ratio basis
(*derived*), which sharpens §13.6's Wi-Fi-near prediction.
**N3 · "absent on the phone's browser"** holds for Chromium; the same BCD line reads "safari "26.4"" (report-plan.md:85), so an
iPhone would have `getStats`. Scope the claim to the Android phone, or say what an iPhone changes (`estimatedSendRate` is the
send side either way, *theory*).

Checked and holding: Chromium's `network_state_notifier.cc` at main (sha256 `a67383e4f68f`, the same): the comment,
`kMaxDownlinkKbps = 10.0 * 1000`, the random multiplier before `std::min` (lines 417-431), quoted verbatim; report-plan.md
§1.1–§1.2 and session.ts:91 quotes; transport-conclusions.md:478/703 "all-time maximum of per-acknowledgement rates"; §12's ~35 Mbit/s
against 11–12 (line 531); `lab/order.mjs` gives six sequences for three arms (12 rounds = two periods); the release's
`packNatively(d.pack !== "loop")` (av1.js:16), `lab/viewer/frame-copy.mjs`, `pair.js` `levelOn`, `level-check.mjs`,
viewer.js's level branch all exist on `claude/release-2026-12-07`; the static rule's 0.7 s and 8 s (3 196 − 2 463, 15 052 − 7 003);
comment budget ok; no private names. Not done: no mutant (no test was added: the script is arithmetic, its sensitivity is M1's table).

## Result
1. PREVIEW-BY-LINK reproduces: ceiling.py prints ceiling.txt exactly; §13.1's table matches it; the sources quoted match their pins.
2. B1 (blocker for the phone cell only): the start readings it records (`downlink`, `rtt`) exclude private-address hosts, and
   the cell serves from a laptop on the same Wi-Fi, so its branch (3) cannot work as written. PREVIEW-BY-LINK-FIX appended.
3. M1: the faster pack is applied on two bases; on the per-pixel basis the one surviving gain shrinks from 344 to ~150 ms
   (*derived*); the verdict only strengthens. N1-N3: small text corrections.
4. Verdict stands (theory, this scope): no link rule; the view stays the first picture on phones.
5. Fixtures and limits (the row's): PREVIEW-RUN's three DBT volumes of one dataset (one ~2x a phone) and one clip; one 4-core cloud
   container, SwiftShader, headless Chromium 158, a userspace relay; the faster pack derived from a G 1 host measurement; no phone.

For the owner, in plain words. I re-ran the arithmetic and checked every quoted source; the answer holds: don't choose the first
picture by the link, keep the AV1 view first on phones. Two things to fix in the write-up. First, the phone test it plans would
record the phone's own speed estimate, but browsers deliberately leave out connections to home-network addresses from that
estimate, and the test serves from a laptop on the home Wi-Fi: the estimate would never see the test's own traffic, so it must be
changed before anyone runs it. Second, the "after last week's faster decode" numbers mix two ways of extrapolating; done the more
physical way, the half-size picture's only remaining advantage (one big volume, fast link) shrinks from about 0.34 s to about 0.15 s,
which makes the recommendation stronger, not weaker.
