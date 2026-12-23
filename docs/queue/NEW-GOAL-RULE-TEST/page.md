# The new-goal rule, tested on the cases it was written for

*2026-12-23, one session that wrote none of the rule, its page or the studies tested. **A reading: nothing built, run or
fetched from the web.** Read: `docs/queue/RULED-OUT-RECHECK/page.md` and its `areas/` tables (`claude/work-ledger` at
`3ae610f08`), `docs/lines/coordination.md` §"A new goal starts from zero", the status files named below, the queue file's
history (`git log -S`), and on their branches `docs/native/design.md` and `docs/native/evidence/local-link-cost.md`
(`claude/release-next` `19b9465fa`), `docs/app/README.md` and `docs/app/evidence/ways-into-an-app.md`
(`claude/app-options`). Limits: "would have" is a judgement about sessions that did not exist; each verdict names the
words it rests on so a reader can disagree with the words, not the guess.*

**Decides:** whether the rule of RULED-OUT-RECHECK §4, with the owner's "a new goal starts its own subproject from zero",
goes into `CLAUDE.md`, and in which words.

**The rule as written** (*§4*): each option set aside carries *Judged for* (the goal, quoted, dated, whose), *Out because*
(one kind; only a sourced hard constraint eliminates) and *Back if* (left out when the reason is a sourced constraint
whose source would itself have to change); when a goal changes, whoever records it greps the *Judged for* lines naming
the old goal and lists each *holds*, *re-open* or *moot*. *From zero* (coordination.md, the owner): the new goal has its
own page; earlier findings enter only re-read for it; all routes are tried, not only read; labels of options are no
ranking.

## 1 · The cases, and what decides each

**Which 40.** RULED-OUT-RECHECK §2 names 40 ids; its tables mark 39 "no", and the two sets differ by seven: §2 adds N17,
N43, N52, Q12 (tabled *unclear* or *yes*) and leaves out C39, N60, R13 (tabled *no*) (*derived*, a script over the
tables). All 43 are tested below, with the three later cases. A minor for that page, nothing for this rule.

Codes: **P** prevented (the rule's own step lists it the day the goal or fact moves); **L** later (the rule leaves it
findable, a *Back if* or *Judged for* line, but no step fires); **M** missed. *§4* = the frame alone; *+0* = with from
zero; *new* = the wording of §4 here.

| cases | what went stale | §4 | +0 | new | the words that decide |
| --- | --- | --- | --- | --- | --- |
| N5, N7, N9, N8, Q12, R147 | judged for "desktop first" (10-11) or the paused native line (11-15); phones and the network change since | L | P | P | *Judged for* makes them findable; nobody recorded "desktop first" as *changed* (phones were the goal from 10-10), so §4's grep has no trigger. From zero's re-read is what fired: `ways-into-an-app.md` §2 marks each, 12-23 |
| N10 (MAUI, RN) | "no Linux", true only for desktop first | M | P | P | §4's exemption drops *Back if* for a sourced constraint, and "no Linux" is one: the hole. New: "a source binds only the goal it was judged for" |
| N36, Q43, C39, N60 | judged for throughput, survival by `stallMs`, the native client; a **new** goal was added, the old one not replaced | M | P | P | §4's grep looks for a goal that changed; throughput did not. Only a fresh survey finds them: candidate-discovery (12-21) did, by `CLAUDE.md`'s own "survey with sources" |
| R66, R119, R138, D33 | each **already had** its back-if in its own words ("Reopen only for a native peer", "Revisit when Chrome resumes…", "only if a phone shows…", "while no series is served as AV1") and stood stale anyway | L | L | P | the measured part of this test: a written back-if alone caught none of four. New: whoever records the fact greps the back-ifs |
| R114, R144, C10, N47, N52 | closed for want of a native peer or a raw-QUIC door; the native QUIC part arrived 12-20 | L | L | P | as above: a fact moved, no goal; from zero's app subproject does not read server levers |
| R122, Q14 | not built or withdrawn for want of a phone | L | L | P | the back-if is "a phone"; the grep fires when the phone sitting is recorded |
| N17 | the loopback ranked first on a 64 KiB holdback the emulator refuted (12-21) | M | L | P | a ranking, not an elimination: §4 allows it; the refutation is a fact moving, so the back-if grep fires |
| later case 1 | the loopback link recommended (`local-link-cost.md`, "Verdict … the loopback WebSocket first on both") before the scheme and the message port were tried; built and run alone (VIEWER-IN-APP-SHELL, 12-23 06:20) before APP-TRIALS-COMPARED's brief gave it "no head start" | M | P | L | not a ruling carried in: written for the new goal (12-21). From zero's "all routes are tried, not only read" decides it. `CLAUDE.md` §Measurement already asks for "a best-effort design per survivor before building … run, give the verdict"; the page labelled its verdict *theory*, as `CLAUDE.md` allows. The new wording leaves this to §Measurement (§3, §4) |
| D2, D44, C30, Q2, C31, C41, D51, Q11, Q8 | superseded by the owner's later word (11-09, 11-30, 12-05) or a later measurement (Q8) | P | P | P | §4's "the owner's word" counts as a goal change; the grep finds the *Judged for* lines |
| D83 | corrected 10-28 in one document, its copy in the ADR not | P | P | P | the grep finds both copies |
| C69, Q13, D99, N43, D52, R13 | a priority, a deferral, an *Open* left open, a later document's design, shipped code drifting: no option set aside | M | M | M | `CLAUDE.md` §Docs already: "a decision moves its question from *Open* to *Decided*", "corrected in place". No new rule; the miss is that rule not being applied |
| R143 | `getStats()` "absent in Chrome", present since (engines.md:105) | M | M | L | a browser fact nobody records moving; the *Back if* makes it findable only. Needs no rule beyond that: a re-check by a study that needs it |
| R93, N72 | `bbr` the default on relay rows against the phone's 9 of 10 for cubic-restart | M | M | M | not a stale ruling but a decision on one fixture over another: the owner's question already (RULED-OUT-RECHECK §6). No rule |
| Q39 | the HTTP/3 `GET` wire, out as "structural", revived 12-22 | M | M | M | caught the day the fact landed by today's practice. No rule |
| later case 2 | the iOS start-up guard put to the owner (APP-OPTIONS 04:53, VIEWER-IN-APP-SHELL 06:20, APP-TRIALS-COMPARED 13:08, 12-23) after PR 665 removed it (done 12-22 20:43, merged into `claude/release-next` 22:23) | M | M | P | not an option and no goal: a question carried in. Re-read "at the current tip" would **not** have caught it if read as `claude/release-v0` (it lacks PR 665, nor do the study branches); it needs "against the newest work, merged or not". New: "each earlier ruling **or owner's question** … re-read against the newest work" |
| later case 3 | .NET MAUI left off APP-OPTIONS' first brief (`bedc9afac`, 12-23 00:30 UTC, lists Tauri, Capacitor, RN, Flutter, Compose, full Rust); RULED-OUT-RECHECK caught it 00:46, the brief gained it at 01:51 (`2e34bce6c`) | M | P | P | as N10: the shortlist was copied from the design, not surveyed. "Options surveyed from their own sources, not from an earlier shortlist" |

**Tally** (*derived*, by the table, 46 cases): §4 alone prevents 10, leaves 17 findable, misses 19. With from zero:
prevents 23, findable 12, misses 11. The wording of §4 here: prevents 35, findable 2, misses 9; of those 9, six are an
existing `CLAUDE.md` §Docs rule not applied, two (`bbr`) the owner's open question, one (Q39) caught the same day.

## 2 · What the rule misses, and the better words

1. **A goal added is not a goal changed.** Most stale rulings here were judged for a goal still held (throughput, server
   CPU) when another arrived. §4's grep looks for the old goal and finds nothing. From zero covers it, *if* its survey
   starts from the platforms' sources rather than the last shortlist (case 3: the shortlist dropped MAUI).
2. **A back-if without a trigger catches nothing.** Four rulings had one in their own words and stood stale for days to
   weeks. The trigger is cheap: whoever records a fact moving (a part built, a phone in hand, a refutation) greps the
   back-ifs for it.
3. **"Sourced" is relative to a goal.** Six of the 40-odd were sourced constraints (`no Linux`, `absent in Chrome`, no
   device, WebKit's status); §4's exemption would have dropped exactly their back-ifs.
4. **Questions go stale as rulings do.** The start-up guard was neither; the rule must name the owner's questions, and the
   newest work, not the release branch, as what they are re-read against.
5. **Ranked is not tried** (case 1). A ranking from theory led the build. `CLAUDE.md` §Measurement's last bullet already
   orders it (a design per survivor, then a run, then the verdict); a theory page's "verdict" is the one word that slips.
6. **Needs no rule:** Open-left-open, superseded copies and drift are `CLAUDE.md` §Docs already; `bbr` is the owner's.

## 3 · The advocate against

*(§3 to follow: `areas/advocate-against.md`.)*

## 4 · The lines for `CLAUDE.md`

*(to follow, after §3.)*
