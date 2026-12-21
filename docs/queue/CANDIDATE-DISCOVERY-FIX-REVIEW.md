state: done
started: 2026-12-21 21:11 UTC
heartbeat: 2026-12-21 21:15 UTC
by: HA5dpYN3
outputs: claude/work-ledger (findings in this status file); reviewed claude/candidate-discovery 4e3bf5b6f, PR 596, not merged

## Plan

Decided by the brief: a blind review of CANDIDATE-DISCOVERY-FIX on `claude/candidate-discovery` (PR 596); findings graded
B, M, m, n here; nothing merged, nothing run.
1. Diff the fix against `1e37f05de` (what the first review read); list each change.
2. Each finding B1, M1-M3, m1-m2, n1: closed as the review asked, or not, and why.
3. Every new quote re-fetched today from its URL; verbatim or not; says what it is cited for.
4. Every new derived number re-derived (k per round from the rows named); labels; no recommendation; no measured claim.
5. Any family still missed after the tunnel; any elimination without a hard sourced constraint.
6. CLAUDE.md doc rules, public-repo rule (no private names), `docs/lines/native.md` updated.
Checked by: each finding with its source and the fix it asks; B blocks the owner's reading, M misleads, m minor, n note.

## Findings

Reviewed: CANDIDATE-DISCOVERY-FIX's commit `4e3bf5b6f` on `claude/candidate-discovery` (PR 596, draft into
`claude/release-v0`), diffed against `1e37f05de` (what CANDIDATE-DISCOVERY-REVIEW read): `docs/native/evidence/candidate-discovery.md`
and `docs/lines/native.md`. Read 2026-12-21 21:11-21:40 UTC by a session that wrote none of the design, the survey or the
fix. Nothing run but arithmetic on ledger rows. Grades: B blocks the owner's reading, M misleads a cell, m minor, n note.

**Closures.** B1 closed: family I in the answer, §2.7, §3, §4 and the plain prose, each cost sourced, the browser-under-VPN
question marked *not read*. M2 closed: the silence is named (switch to the first frame landing after it), the per-round
table re-derived here from `claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/e-migration/handover.jsonl`
(first landing after the Wi-Fi-lost switch 2027, 2115, 2444, 2119, 2417, 2084, 2098, 3090 ms; `k` 3 in 7 rounds, 4 in round
7; longest waits equal `summary.txt`'s `longest_wait_ms`; arrival gap 2471-3534 ms; longest pre-switch wait 166 ms; no ask in
flight at any switch): all hold; the plain prose follows. M3 closed (but m2 below). m1, n1 closed. M1 closed as the first
review asked, but the asked wording overstates (M1 below). m2 closed with an error (m3 below).

**Quotes re-fetched today, verbatim:** RFC 9000 §9.6.1, §9.6.3, §14; RFC 9484 Abstract and the MTU sentence; RFC 9110 §14;
RFC 6877 Abstract; wireguard.com "Built-in Roaming"; Android `VpnService` (both); Apple `NEPacketTunnelProvider` (the
entitlement and "IP destination networks to be routed through the tunnel"); Apple's MPTCP article (both Wi-Fi Assist
sentences); docs.kernel.org MPTCP ("selecting MPTCP instead of TCP", `IPPROTO_MPTCP`); `gki_defconfig` at `android17-6.18`
(no `MPTCP`). Exceptions m1, m2.

**M1. §1's IPv4 <-> IPv6 row now overstates the other way.** RFC 9000 §9.6 frames the preferred address as one move
"shortly after the handshake"; §9.6.1: "Once the handshake is confirmed, the client SHOULD select one of the two addresses
provided by the server and initiate path validation"; §9.6: "Migrating a connection to a new server address mid-connection
is not supported by the version of QUIC specified in this document." §9.6.3 opens "A client might need to perform a
connection migration before it has migrated to the server's preferred address", the case its same-family sentence sits in.
So a move to the other family's preferred address is given only before the client has moved to a preferred address; a
family change later in a session (the reader's case) is a re-dial by RFC 9000's text (*derived*); whether quinn or Chromium
keep the second address is *not read*. *Fix:* "a re-dial, unless the change falls before the client has taken the server's
preferred address (§9.6.3) or the network translates (464XLAT, *theory*)". (This review's predecessor asked for the
overstated wording; the fix followed it.)

**m1. RFC 9484's MTU quote is cited as §10.1; it is in §7 (IP Packet Handling).** §10.1 is the DATAGRAM-frame rule. *Fix:*
§7, in §2.7 and §5.

**m2. G's entitlement quote is not verbatim.** The page reads "Enable the Multipath Entitlement in the Xcode Capabilities
pane for your app target." (the link's text; its key is `com.apple.developer.networking.multipath`). *Fix:* quote the
rendered text, name the key beside it.

**m3. `android17-6.18` is not "the newest branch".** `android18-7.3` exists (tip `7ef39a59f098`, committed 2026-12-21) and its
`gki_defconfig` also has no `MPTCP`; `net/mptcp/Kconfig` there is still `bool`. The elimination holds. *Fix:* name
`android18-7.3`, drop "the newest".

**m4. A family still missed: the operator's multi-access session.** 3GPP TS 23.501 (Rel-18, `23501-ic0`) §5.32.1: "The ATSSS
feature is an optional feature that may be supported by the UE and the 5GC network." and "The ATSSS feature enables a
multi-access PDU Connectivity Service, which can exchange PDUs between the UE and a data network by simultaneously using one
3GPP access network and one non-3GPP access network"; steering by MPTCP or MPQUIC proxies in the UPF (§4.2.10). The
phone's session (and its address) is anchored in the operator's core across Wi-Fi and mobile, so the browser client would
see no change (*theory*). Not the product's to deploy; its reach among readers' phones and carriers is *not found*. *Fix:*
name it in §2.5 beside the OS services, verdict "outside the product's reach", and in §4.

**n1.** I's "both can route only the server's addresses" is sourced for iOS only; Android's is `VpnService.Builder.addRoute`,
"Add a network route to the VPN interface." **n2.** On iOS an OS relay already carries Safari's traffic for some readers
(iCloud Private Relay); whether it carries WebTransport and survives a change is *not read*. **n3.** "Fixtures and limits"
sits unnumbered between §5 and §6.

**Verdict:** no blocker; the first review's seven findings are closed (M1 as worded by the review, which itself overstated);
one M, four m, three n new. Every derived number re-derived and holds. No fix row appended (the fix loop appends on a
blocker); the findings are for the next pass or the owner's reading. Not merged.

## Resume

2026-12-21 21:11 UTC: claimed. Next: the brief.

## Result

Done 12-21: blind review of CANDIDATE-DISCOVERY-FIX (`4e3bf5b6f` on `claude/candidate-discovery`, PR 596), not merged;
findings in this status file §Findings. No blocker. The first review's seven findings are closed: family I (a device
tunnel that roams) added with sourced costs; `k` per round re-derived here from `handover.jsonl` (3 in 7 of 8 rounds, 4 in
one; every number holds). New: M1 the IPv4<->IPv6 row now overstates RFC 9000 (a preferred address of the other family is
usable only before the client has moved to one, §9.6.3; later, a re-dial); m1 RFC 9484 quote is §7 not §10.1; m2 Apple's
entitlement quote not verbatim ("the Multipath Entitlement"); m3 `android18-7.3` exists (no MPTCP either); m4 a family
missed: the operator's multi-access session (3GPP ATSSS, TS 23.501 §5.32), outside the product's reach; n1-n3. Every new
quote re-fetched today and verbatim but m1, m2. No fix row appended (no blocker).
Fixtures: the survey's own (one S23, one carrier, eight Wi-Fi-lost rounds of 2026-12-10), arithmetic only; nothing run.
Plain words: the correction did what was asked and its numbers check out; the viewer needs three pictures held ahead in
most tries to hide a Wi-Fi loss. One sentence about switching between IPv4 and IPv6 still promises more than the QUIC
standard gives, and one more outside idea exists (some mobile operators can keep a phone's connection across Wi-Fi and
mobile themselves), which the product cannot switch on.
