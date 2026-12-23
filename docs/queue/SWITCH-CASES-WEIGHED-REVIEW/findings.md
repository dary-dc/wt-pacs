# SWITCH-CASES-WEIGHED-REVIEW: findings

Blind review (this session wrote none of SWITCH-CASES-WEIGHED nor its advocates' readings) of PR 762,
`claude/switch-cases` at `da8ba198b`, against `claude/native-first-version` at `377388818`, 2026-12-23. The work is
*theory*: nothing built or run, so §Reviews' measurement questions become: can every number be recomputed, are the
sources what they say, does the claim stay inside its fixtures, is either order below its best.

**Verdict: no blocker. Ready to merge: `claude/switch-cases`, `da8ba198b`** (into `claude/native-first-version`, by
the coordinator; not merged here). M1 and m1 to m6 go to the row that gathers minors.

## Checked and holding

* `switch_cases.py` rerun at the default weights: every printed line of §4 reproduced exactly (ΔX 0.081 s; Wi-Fi lost
  0.588 / 0.588 / 0.587 s; Wi-Fi back 0.358 / 0 / 0 s; per reading hour 0.120 / 0.074 / 0.074 s; parts 7 / 11 / 9).
* §5 rerun: 8, 10, 20 Mbit/s give +0.112, +0.081, +0.021 s; 12 Mbit/s with `ack_late=0` +0.101 s; ΔX 0.101 s at
  24 Mbit/s; `move_fails=0.035` −0.105 / −0.118 s; `family_unreachable=0.1 family_noticed=0` −0.300 s. All as written.
* The model against *SD* (`5b6df4623`) §1 and §4: the move's Wi-Fi-lost wait is the dial − h·ΔX + `ack_late`·R, which is
  *NM* §4's `[−ΔX, +R − ΔX]` band; the window (240 000 B), `L`, frame size (607 kB, `dbts_a1`) and the −0.12 to +0.11 s
  band are *SD*'s. The Wi-Fi-back row ("packets in flight still arrive over mobile") is *SD* §4's emulated finding.
* Sources fetched here 2026-12-23: RFC 9308 (§3.2, both quotes), RFC 9000 §9, RFC 6877 §6.1: verbatim, and the first
  12 hex digits of each file's sha256 match the page's (`ebe07ab0c29b`, `f88aae47f8b1`, `8cf48d869481`).
* Repository facts: `server/src/transport/server.rs:150–151` (the `STOPPING` close, 250 ms), `tuning.rs` (no idle
  timeout set), `deploy/README.md` "an event every 60 days or so", `deploy/compose.yml` `RESTART_AFTER` 9d, 126
  first-parent commits on `claude/release-v0` in the 30 days to 12-23, the client's 100 ms "instant" line
  (`docs/client/design.md`): all as quoted.
* The brief's five steps each have their section (§1, §2 with the deploy question answered, §3 with "what must be
  built", §4 with the weights on the command line, §5); the check asked first is §0 and answered with the pairs.
* Scratch merge onto `claude/native-first-version`: clean; every line doc within 12 288 bytes (`native.md` 11 037);
  comment budget ok; the script compiles. No CI runs on this branch; the full gate was not run (no code changes).
* Not checked here: the APNIC, Internet Society, Apple and TN2277 quotes (not fetched).

## Findings

**M1 (major, not a blocker): `docs/native/design.md` contradicts itself on the reopened decision.** §First version now
says "The order is open again", but §Open item 2 still opens "*For the first version, re-dial* (§First version)", and
the decision stays in §Decided with "reopened the same day" appended. `CLAUDE.md` §Docs: a question that is open
belongs in *Open* with its options, what theory predicts, what decides it and the evidence so far. Fix: move the
order into §Open item 2 (move first / reconnect first, the tie and its flips from `switch-cases.md`, what decides it:
the four rates of the page's last paragraph), and leave §Decided's row as the 12-23 decision marked superseded or drop
it to the history.

**m1.** §5 "neither wait there is instant (1.16 s against 1.38 s at 5 Mbit/s)": the script gives the move 1.178 s at
`rate_mbps=5` (1.138 s with `ack_late=0`); 1.16 is neither. Write 1.18.

**m2.** "passes 0.1 s below about 8 Mbit/s" (answer 4, §5, `design.md`): the script crosses 0.1 s near 8.7 Mbit/s
(+0.103 s at 8.5, +0.095 s at 9). "About 9 Mbit/s" is the derived figure.

**m3.** The switch rate's source: a search index's text of the paper (*secondary*, as the page labels its own; the
`dl.ifip.org` PDF returns a challenge page here too) says users change their connection 2.53 times an hour
"automatically or manually", and splits it into 3.88 an hour for users mostly on Wi-Fi and 1.37 for those mostly on
mobile. Give `switches_per_hour` that range. It does not move the verdict: the rate scales every shape alike.

**m4.** The brief: "An advocate for each order reads it before it is pushed." The draft was pushed at `7c1195051`
(No work lost) and read there; the conclusions, `design.md` and the PR came after. The page should say so in §6, one
clause, rather than "read before its push" in its head.

**m5.** §Reviews asks whether either arm is below its best. §4 sets the move M2 against a dial at the signal; each at
its best (*SD* §4: M3, a probed path, against a standby) is −0.07 to +0.11 s, still a tie. One sentence in §4.

**m6.** The default "+0.000 s" is the exact cancellation of `half_received`·ΔX (0.0405 s) against `ack_late`·R
(0.040 s): a midpoint of *SD*'s band, not a finding. `half_received` 0 or 1 gives −0.040 / +0.041 s, both inside the
instant line. Answer 2 should say the tie is the band's, not the midpoint's.

## For the owner, in plain words

The page that weighs "move first" against "reconnect first" holds up: every number in it comes out the same when its
script is run again, its quotes from the standards are word for word, and its conclusion, that the two orders give the
reader the same wait at our pictures and links and that the rare always-reconnect cases cannot decide between them,
follows from the earlier designs it builds on. Two small numbers are slightly off (a crossover near 9 Mbit/s, not 8,
and one wait of 1.18 s, not 1.16), and the switching rate it leans on is really a spread from about 1.4 to 3.9 switches
an hour depending on whether a person lives mostly on Wi-Fi or mostly on mobile; none of that changes the answer. The
one thing to fix before you read the design page as the truth is that it now says the order is open in one place and
still says "re-dial first" in another: the open question should sit in its *Open* section. Nothing blocks merging it.
