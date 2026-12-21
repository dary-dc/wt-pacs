state: done
started: 2026-12-21 23:16 UTC
heartbeat: 2026-12-21 23:19 UTC
by: VszjJyfC
outputs: claude/work-ledger 6198ba5cf (findings in the status file); reviewed claude/paths-inventory 720399b03, PR 595, not merged

## Plan

Decided by the row: blind review of PATHS-PROPOSALS-FIX on `claude/paths-inventory` (PR 595), not merged.
(1) Each finding of `docs/queue/PATHS-PROPOSALS-REVIEW/findings.md` (B1, M1-M3, m1-m6, n1-n3): read the fix's diff, judge closed / partly / not, and re-read the claim it changed in the code at `claude/release-v0`'s tip.
(2) Redo the checks, not read off: the gate's line-doc step on the branch; `scripts/check_links.py` on branch and release.
(3) Check the fix stayed in scope (documents only, no proposal changed beyond a finding).
Findings in this status file (B/M/m/n); a blocker appends a fix row. Rules out: editing the reviewed work, merging.

## Findings (2026-12-21)

Reviewed: PATHS-PROPOSALS-FIX on `claude/paths-inventory` `720399b03` (PR 595; B1 at `fe5dc4603`), the diff from `a9eb6ca0e`,
against `claude/release-v0` `aa8e4958e` (the release's tip at this review, unchanged since the findings). **Blind**: this
session (`VszjJyfC`) wrote neither the proposals nor the fix (`AQqFjH2i`). Each closure re-read by `git show`/`git grep` at
`aa8e4958e`; the checks redone, not read off. A reading: nothing built, run or timed; no fixture.

**Verdict: no blocker. All thirteen findings closed. One new minor, four nits; none needs a fix row.**

Checks redone on `720399b03`: the gate's line-doc step (`scripts/gate.sh:88-89`, its command run as written): "line docs within
12 288 bytes", `docs/lines/release.md` 11 921; `scripts/check_links.py`: 3 unresolved, the same 3 as on `aa8e4958e`;
`scripts/comment_budget.sh`: ok. Scope: only `docs/paths-inventory.md` and `docs/lines/release.md` change; no code.

### Each finding's closure

| finding | closed? | checked at `aa8e4958e` |
| --- | --- | --- |
| B1 | yes | the step passes (above); the entries cut (PRs 509, 573, 580, the deploy agent's history) are finished and kept at `git show aa8e4958e:docs/lines/release.md` |
| M1 | yes | `frame-session.ts:79-92`: `take` pops or allocates, `release` keeps while `free.length < cap`: one path; `:106` `options.wireBuffers ?? 0`; `downloader.js:816` `cfg.decoders * cfg.perDecoder + 2`; `client/README.md:460` "hands nothing back gets anyway". C14 is out of group 3 and in the kept-by-function list |
| M2 | yes | `deploy/README.md:868` quoted verbatim; D10 labelled **open**, in no group; the proposal waits on the owner |
| M3 | yes, with m1 below | C9's and S2's rules written, one sentence each, marked proposed and still to be pre-registered |
| m1 | yes | each of the 14 kept-by-function rows has its against and what would change it; C13, C16, D3, D11, D13, S7, S9 now carry deletes/undo |
| m2 | yes | `consumer.js` edited by groups 1 (message, `:244`), 3 (guard, `:243`) and 5 (`LAB_KEYS`, `:35-36`); `deploy/README.md` by 2 (`:131,450`, D1's section) and 3 (`:374,439,441`); `server.rs` and `main.rs` by 3 (S5: `server.rs:59,172,194,358`, `main.rs:96-99`) and 4 (S6). Landing order fixed |
| m3 | yes | `consumer.js:243-245` as quoted; keep scoped to the headers; the scoped guard labelled *theory*, placed in group 3 |
| m4 | yes | `lab-hooks.md:26` on `claude/delete-lab-hooks` `b8e35c57b` quoted verbatim ("−97 ms downloader CPU and −38 MB renderer peak a fill at 16 KB"); `merge-readiness.md:89` H3 names both as open; `frame-session.ts:107,197` |
| m5 | yes | the patch file exists; `patch_crate.sh:17` `WHAT="probe-every-space reply-repeated-initial"`; `patched/quinn-proto/build.rs:3`, `Cargo.toml:3` |
| m6 | yes | `check_equivalence.sh:118-119` runs `cert_chain "$CERT_PEM"`; `deploy/README.md` has no `--cert` |
| n1 | yes | `image.yml:63-64,87`; `deploy/README.md:131,374,439,441,450`; `web-files_test.sh:36` (`VIEWS=element`, `VIEWS=`). `:432`'s `stats` is `lab/host/deploy.sh`'s argument word, not the tag: rightly left out |
| n2 | yes | §Found on the way now says group 1 corrects them |
| n3 | yes | `startOnNeed`: 3 scripts and 2 READMEs under `lab/`; `readMin`: 3 files |

### New

**m1. S2's rule decides on fill time, while T1 names something else and already settles `bbr-bound`.** T1
(`docs/transport/design.md:144`) says what decides it: "the loss mix on real links, read from the server's round-trip samples",
with its protocol at `claude/design-congestion-controller:docs/transport/transport-conclusions.md` §Proposed. The proposed rule
("`cubic-restart` becomes the default if it fills faster than `bbr` in at least 8 of 10 interleaved pairs") does not use
the loss mix. And it keeps `bbr-bound` until a run ("removed unless it beats both"), while that protocol says it "failed its rule (row
107) and nothing builds on it" (its lever D: "retire `bbr-bound`"), and the page's own *Against* says it could go now. *Fix, at the
pre-registration:* write the rule on T1's measurement, or say why fill time replaces it; take `bbr-bound` out of the rule (group 4
or its own small group). Not a blocker: the rule is marked proposed, for a session that runs nothing.

**Nits.**
- n1. C9's rule asks for a lower peak "in every interleaved pair, by more than the pairs' 95 % interval" (a per-pair test and
  an aggregate one in one clause) and a fill "no slower" with no tolerance; M3 asked for a size in MB. The pre-registration
  will need both numbers.
- n2. S8's bullet (and the table row before it) says "about 70 `cfg` sites"; `git grep -o 'feature = "(telemetry|lab-levers|lab-frame-cache)"'`
  over `server/` and `common/` finds 52 (26, 21, 5).
- n3. C10: "differs from the tip in 80 files (+2 840 −621 from their merge base)": 80 files is the branch's own change from
  the merge base; the branch differs from the tip in 428. The conclusion (a re-port) holds, more strongly.
- n4. S6: "changes the shipped binary's dependency" is true of the compiled source, but `patched/quinn-proto/Cargo.toml:3`
  says the patch is "off by default": the shipped behaviour does not change. A clause would say so.

Also seen, not a finding: group 6 removes the `wait` clock source (C8), which group 3's scoped guard names; landing 3 before 6
(the page's order) means group 6 also drops that clause.

**Not done here.** The line doc (`docs/lines/release.md` §In flight still says "a blind review of that fix next") is not
touched: it is on `claude/paths-inventory`, not this row's branch, as PATHS-PROPOSALS-REVIEW also left it. Nothing merged.
Limits: a text reading at one commit; the whole gate not run (only its line-doc step, the link check, the comment budget).

### In plain words

The fix did what was asked. The branch passes the line-doc size check again; C14 is now correctly a single setting; D10 is
your open SELinux choice and waits on you; the two "measure first" items say which result keeps which path. One thing to
watch when S2's rule is pre-registered: it judges the congestion controllers on fill time, while the transport design says
the loss mix decides, and `bbr-bound` has already failed its own rule, so it can simply go. The rest are small number and
wording corrections. Ready for you to read; nothing is merged.

## Resume

2026-12-21 23:17 UTC: B1 checked: line-doc step passes on 720399b03 (release.md 11 921 bytes); check_links 3 = release's 3; comment budget ok. Next: M1-M3, m1-m6, n1-n3 against aa8e4958e.
2026-12-21 23:16 UTC: claimed. Next: the brief.

## Result

Done. Blind review of PATHS-PROPOSALS-FIX on `claude/paths-inventory` `720399b03` (PR 595) against `claude/release-v0` `aa8e4958e`: **no blocker**; all 13 findings (B1, M1-M3, m1-m6, n1-n3) closed, each re-read in the code at `aa8e4958e`. Findings: this status file §Findings.
Checks redone: the gate's line-doc step passes ("line docs within 12 288 bytes", `release.md` 11 921); `check_links.py` 3 unresolved, as on the release; comment budget ok. Only the two documents change; no code.
New m1: S2's proposed rule decides on fill time, while T1 (`transport/design.md:144`) names the loss mix, and `bbr-bound` already failed its rule (`claude/design-congestion-controller` §Proposed); for the pre-registration, not a fix row.
Nits: C9's rule needs its sizes; S8's "about 70" cfg sites are 52; C10's "80 files" is the branch's own diff (428 from the tip); S6's patch is off by default.
Not done: the line doc on `claude/paths-inventory` still says "a blind review of that fix next" (not this row's branch). Fixture: none, a reading; the whole gate not run. Not merged.
In plain words: the fix did what was asked, and the page is ready for you to read. When S2's rule is pre-registered, judge the controllers on what the transport design names (the loss mix), and `bbr-bound` can simply go.
