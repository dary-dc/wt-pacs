# PATHS-PROPOSALS-REVIEW: findings, 2026-12-21

Reviewed: `docs/paths-inventory.md` §Proposals and §Groups, the four corrected lines and the line doc, on `claude/paths-inventory`
`a9eb6ca0e` (PR 595), against `claude/release-v0` `aa8e4958e` (the release's tip at this review, and the page's base). **Blind**: this
session wrote neither the inventory nor its proposals. Each proposal's code claims re-read by `git grep`/`git show` at `aa8e4958e`;
the gate's line-doc step, `scripts/check_links.py` and `scripts/comment_budget.sh` run on the PR's tip. A reading: nothing built, run
or timed; no fixture is involved. Not merged (the row: the owner reads it first).

**Verdict: one blocker (B1, mechanical), three majors, six minors, three nits.** The fix loop is appended (PATHS-PROPOSALS-FIX,
PATHS-PROPOSALS-FIX-REVIEW).

## Blocker

**B1. The gate fails on the PR's tip: `docs/lines/release.md` is 12 576 bytes**, over the 12 288 that `scripts/gate.sh:88-89` enforces
(`docs/lines/README.md:10`). The release's tip is 12 191; the PR's three added lines pass the limit. The status file says the gate
could not run (no WASM build), but this step needs none. *Fix:* trim the line doc under 12 288 (finished entries out, as
`docs/lines/README.md` says), and run the step.

## Major

**M1. C14 rests on a branch that does not exist.** The proposal (merge into one) and the row both say removing `0` "deletes the
per-frame branch of `WireBuffers`". At the tip `WireBuffers` (`client/transport/ts/frame-session.ts:79-92`) has one code path: `take`
pops a free buffer or allocates; `release` keeps a buffer while `free.length < cap`. `cap = 0` is a value of that path, not a second
path; nothing would be deleted. The default the proposal cites is `dist/session.js:68`, the built output; the source is
`frame-session.ts:106`. And the session cannot size the ring itself: `decoders × perDecoder + 2` (`downloader.js:816`) is the
downloader's knowledge. `client/README.md:458-460` gives `0`'s reason: "what a consumer that hands nothing back gets anyway". *Fix:*
C14 is one path with one number (the page's own rule for C7 and for `defaults.md`'s values): "kept by function, a value", or say what
a change would actually delete.

**M2. D10 is the owner's open call, labelled a candidate, and "Lost: nothing" is wrong.** `deploy/README.md:868`, verbatim: "the
owner's call: `label=disable` or a policy module granting `io_uring { allowed }`; neither ships. The module's source is
[`wtpacs_io_uring.te`](wtpacs_io_uring.te) (row 262, untried)". Moving the file to `lab/` pre-empts one of the two options for
production on an SELinux host and breaks or redirects that link. *Fix:* label D10 **open** with that source; the proposal is to keep
it beside the deploy until the owner chooses, or say that moving it is choosing `label=disable`.

**M3. Neither measure-first proposal names its rule.** The brief: "*Measure first* names the measurement, its rule and the machine
it needs." C9 says "its rule pre-registered by a session that builds nothing", which is who writes it, not what it is. S2 says "T1's
own protocol", but T1 (`docs/transport/design.md:144`) gives evidence and "real links; a phone", no decision rule. *Fix:* for each,
the rule in one sentence (which reading keeps or removes which path; e.g. C9: by how many MB of peak the shared arm must beat the
transferred one, at what fill-time cost, for shared to stay), still marked for pre-registration by a session that runs nothing.

## Minor

**m1. Not every proposal carries the brief's six parts** (reason, strongest argument against, what is lost, what it deletes, undo,
what would change it). The 13 rows "kept by function" are argued as one line, with an argument against for S3 alone; D3, D13 and
S7 have no argument against; C13, C16, D3, D11, D13 and S9 say nothing of undo or deletes. One line each would do: for a keep,
"deletes nothing; against: …".

**m2. "Each builds and reviews alone; none touches another's files" is false.** Group 3's C14 and group 5's `readMin` both edit
`frame-session.ts:106-107` (adjacent lines); group 1's guard message and group 5's `LAB_KEYS` both edit `client/transport/consumer.js`;
group 3's S5 and group 4's S6 both edit `server/src/transport/server.rs` and `main.rs`; groups 2 (D1, D10, D12) and 3 (D6) all edit
`deploy/README.md`. The conflicts are textual and small. *Fix:* say so, and fix the order they land in.

**m3. X1 does not weigh the option between keep and drop: scope the guard.** At the tip `configOf` (`consumer.js:243-245`) refuses
every decoding downloader on a page without isolation, for a reason the proposal agrees the product no longer has. So a proxy or
host that drops COOP/COEP turns into a product outage. Keeping the headers while the guard refuses only what needs a
`SharedArrayBuffer` (`pixels: "shared"`, the `wait` clock) keeps every lab use and removes that failure. This is the strongest argument
against "keep" as written. The proposal should also say whether "keep" covers the guard or only the headers.

**m4. C10's remove does not say, on this page, what `startOnNeed` and `readMin` were for**, which the brief's *Rules out* asks of every
"remove". It also hides the cost. `claude/delete-lab-hooks` `b8e35c57b` (2026-12-06) differs from the tip in 80 files
(+2 840 −621), so "taking two deletions from it" is a re-port. And `readMin` is product session code (`frame-session.ts:107`,
`ws-session.ts`, `client/contract/dispatch-rig.ts`), not only a lab key.

**m5. S6 under-reads `--reply-repeated-initial`.** Its patch (`patches/quinn-proto-0.11.19-reply-repeated-initial.patch`) is applied
to the quinn-proto every build compiles (`Cargo.toml` `[patch.crates-io]`; `patch_crate.sh`'s `WHAT="probe-every-space
reply-repeated-initial"`). So removing it changes the shipped binary's dependency. That is also the strongest argument *for*: one
patch fewer to carry at the next quinn-proto bump. The deletes should name the patch, the `WHAT` entry and
`patched/quinn-proto/{build.rs,Cargo.toml}`'s lines.

**m6. D11's "an operator runs it by hand" has no source.** `deploy/README.md` does not mention `--cert`. And the same check runs in the
full mode under `CERT_PEM` (`check_equivalence.sh:119`), so `--cert` is a second way into one check. The argument against keeping it is
stronger than "no caller".

## Nits

- n1. D12's deletes miss `image.yml:64`'s comment and `deploy/README.md:131,450`; D6's miss `deploy/README.md:374,439,441` and
  `web-files_test.sh:36`'s two cases.
- n2. §Found on the way leaves "the lab scripts' stale readings … to their owners", while group 1 corrects them. Pick one.
- n3. C10's "5 and 3 lab files" counts READMEs: at the tip `startOnNeed` is set by 3 scripts (2 READMEs), `readMin` by 3.

## Each proposal, for and against (this review's reading)

| row | proposal | for | against | this review |
| --- | --- | --- | --- | --- |
| C2 | keep | the one automatic fallback written; the network-change design may race | in no bundle, no lab user: kept for a future (`CLAUDE.md` §Code) | agree, tied to that design as written |
| C8 | remove four sources | no caller; `timeout` ships | `timeout` won by default, not a verdict | agree; the owner's GPU-run word is the gate |
| C9 | measure first | the trade-off is open; the cost is per frame | the numbers on file may settle it | agree, once M3's rule is written |
| C10 | remove two keys | closed measurements; evidence on a branch | a re-port, and `readMin` is session code (m4) | agree with m4 |
| C12 | keep refusal | stale `page` links fail loudly | a guard for three stale lab scripts | agree; it goes when they are fixed |
| C13 | keep | both product; 0.97 round trips | two open paths | agree |
| C14 | merge | — | no second path exists (M1) | disagree: a value |
| C16 | keep | a phone read by eye | C11's door exists for it | agree; the owner's use decides |
| S2 | measure first | T1 is open | `bbr-bound` could go now | agree with M3; `bbr-bound` alone could be group 4 |
| S5 | remove flag | nothing passes `false` | every fixture's default moves | agree |
| S6 | remove three | no user; closed | a re-port to re-run | agree, stronger with m5 |
| S7, S9 | keep | the mutant; a measured feature | no deploy turns S9 on | agree |
| D1, D2, D12 | remove | nothing builds or pulls them | an unseen workstation or host | agree; the owner's word on use |
| D3 | keep | host in production, published in the gate | two network modes to test | agree |
| D6 | merge | one view decided | a passed `VIEWS` ignored silently | agree |
| D10 | move to `lab/` | one lab user | the owner's open call (M2) | disagree until the owner chooses |
| D11 | keep | needs no image | a second door to one check (m6) | weak; either way |
| D13 | keep | each default fits its runner | two defaults for one value | agree |
| X1 | keep | lab arms, timer | a product outage for no product reason (m3) | agree on the headers; scope the guard |

**Checked and right.** The previous review's M1, m1-m5 and n1-n2 are closed as asked (C10 and group 5 name two keys; C12 names its
users; D8 is decided with its source; S6 names the product-build fields; C16, S12, S13, D11, D12 and D13 are added and the firewall
left out with its reason; X1 has both points; n1 and n2 are in). The four stale lines are corrected and true at the tip (the
default is `bbr` per `adr/stream-shape.md` §Adopted and `defaults.md:34`; `pixels: "shared"` is the lab setting; no lab user of the
race was found; no slot-ring setting exists). S5's fixtures (`server.rs:602,804`) and gates (`server.rs:358`, `websocket.rs:171`); C8's
`view-worker.js:118` and `clock.js`'s 85 lines; D1's 15 lines and its three callers; D2's 41 lines; D6's `Containerfile:89`; the
`-stats` line; S2's 9 of 10 pairs (`transport/design.md:96,144`); the race's four seconds and `ARCHITECTURE.md` §Race it. The link check
is 3 unresolved, as on the release; the comment budget passes; no queue-row name in `docs/`.

**Limits.** A text reading at one commit; the "deletes" counts were not re-measured beyond those named; the whole gate was not run
(only its line-doc step, the link check and the comment budget).

## In plain words

The proposals are mostly sound, and most of the cheap removals (dead build scripts, unused server switches, unused clock modes) hold
up. Four things need fixing before the owner reads it. The branch fails the gate, because its line doc is over the size limit.
One proposal (C14) merges two paths that are really one setting. One (D10) moves a file the owner still has an open decision on. And
the two "measure first" items do not say what result would decide them.
