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

A subagent that wrote none of this, briefed with the first draft and told to argue against it:
[`advocate-against.md`](advocate-against.md) (its counts *measured* by `grep` and `git show`, the rest its judgement).

| its point | taken? |
| --- | --- |
| Lines are cheap: `cache-plan.md` sets aside 5, `candidate-discovery.md` 4, two lines each is 8–10 lines a study | agreed; not the cost |
| All 9 of those are sourced constraints, so a back-if there is empty | **taken**: the back-if is asked only where no source bars the option under any goal |
| "A sourced constraint binds only that goal" is false: 70 of 88 sourced entries still hold, many under any goal (Electron desktop-only, no browser migrates a WebTransport session, `sendfile`) | **taken**: that clause is dropped; "no Linux" (N10) is the kind it was for, and the new "unless a source bars it under any goal" keeps its back-if |
| The goal grep is noise: 474 wordings for 537 goals, and it misses N36, R114, C69 | **taken**, and it agrees with §2.1: the grep is on back-ifs for the fact or goal that moved, not on goal words |
| The from-zero re-read table costs 22 lines, three quarters *holds*, and the study's survey found both re-opens without it | **taken in part**: no table of every earlier claim; only what the new study cites or puts to the owner is re-read. Not taken: that the survey suffices, since case 2 (a question carried in) and case 3 (a shortlist copied) were both what the survey started from |
| A floor of a 746-line study for every new goal | not taken: the rule sets what is re-read, not a study's size |
| "Subproject" is not a `CLAUDE.md` word; §Docs' "each subject has one home" is | **taken**: "a new subject" |
| Duplicates `CLAUDE.md` §Docs ("corrected in place") and §Measurement ("eliminate only on a sourced hard constraint") | agreed for the six §Docs cases (§1): no words added for them. Not for the rest: those rules say what may eliminate, not what brings an option back or when to look |
| Its counter-proposal: one clause, "an option set aside on a judgement or a goal, not a source, names that goal and what would bring it back" | it fires no step when something moves, so it prevents nothing §4's frame did not (*derived*, §1: the four back-ifs already written stood stale); it misses cases 2 and 3 and the added goal (N36) |

## 4 · The lines for `CLAUDE.md` (at most four, in its style)

In §Measurement, after "Choose between candidates", and in §Docs after "Each subject has one home":

```
* **An option set aside names the goal it was judged for (dated, whose) and what would bring it back**, unless a
  source bars it under any goal. Whoever records a goal or a fact moving greps those back-ifs for it.
* **A new goal is a new subject, from zero:** its options surveyed from their sources, not from an earlier shortlist;
  nothing earlier is cited or put to the owner until re-read against the newest work, merged or not.
```

**Re-tested on the same 46 cases** (*derived*, §1's table read again with these words): prevents 35, leaves 2
findable (R143, a browser fact nobody records moving; case 1, left to §Measurement), misses 9 (six §Docs rules not
applied, `bbr`'s pair, Q39), the same tally as §1's *new* column. The words that decide moved: N10 by "unless a source
bars it under any goal"; the four written back-ifs and the fact rows by "greps those back-ifs"; N36, Q43, C39, N60 and
case 3 by "surveyed from their sources, not from an earlier shortlist"; case 2 by "put to the owner … against the newest
work, merged or not". What the advocate's sourced holds would cost: nothing, since a source that bars under any goal
asks no back-if and no re-read unless cited. Not settled here: "goal" is not in `docs/glossary.md`; the owner may want it
there.

## 5 · For the owner, in plain words

The rule proposed by the ruled-out recheck would have stopped about a fifth of the 46 cases tested; with your "a new
goal starts from zero" about half; with three changes, about three quarters. The changes: an option set aside on a
goal or an opinion says what would bring it back, and whoever records that something moved looks those up (four options
already said what would bring them back and still stood stale for weeks, because nobody looked); a new goal surveys its
options from the platforms' own pages, not from our earlier shortlist (that is how .NET MAUI fell off); and nothing
earlier is quoted or put to you until checked against the newest work (that is how the start-up guard was put to you
after it had been removed). A skeptic's review cut the rest: no grep on goal words, no table of every earlier claim, and
no back-if where a source rules the option out whatever the goal. The rest that went stale was a rule `CLAUDE.md`
already has, a correction in place, not applied; no new words fix that. **Yours to decide:** whether the four lines of §4
go into `CLAUDE.md`, as written or shorter.
