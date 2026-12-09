# HOST-IW-REAL-FIX-REVIEW

state: done
started: 2026-12-09 13:16 UTC
heartbeat: 2026-12-09 13:18 UTC
by: RZbWwMKK
outputs: claude/work-ledger: this file and docs/queue/HOST-IW-REAL-FIX-REVIEW/mutants.txt. Reviewed claude/host-iw-real at ffe6a56aa (the fix: 72f9c2ca4, ffe6a56aa) and docs/queue/HOST-IW-REAL.md as the fix left it. Nothing pushed to the row's branch, nothing merged, no PR, nothing run against the host (no HOST-LOCK).
## Resume
2026-12-09 13:16 UTC: claimed (HOST-IW-REAL-FIX done 12:51 by im3wXxc9; HOST-IW-REAL by vLLDV2og, its review by jKvDAg57: this session wrote none).
2026-12-09 13:18 UTC: done. Next: nothing on this loop; the default's move is the owner's (see n3).

## Inputs read

The brief (`docs/queue-2026-12-09.md`), `docs/queue/HOST-IW-REAL-REVIEW.md`, `docs/queue/HOST-IW-REAL-FIX.md`, `docs/queue/HOST-IW-REAL.md`
items 1, 6 and the plain words, `git diff bab825f57 ffe6a56aa` on `claude/host-iw-real` (5 files: `docs/lines/transport.md`,
`docs/transport/design.md`, `docs/transport/evidence/host-iw-real.md`, `lab/net-client/jump.test.mjs`, `scripts/gate.sh`),
`lab/net-client/jump.mjs`, `client/view/controller.js`, `docs/transport/link-conditions.md` item 3, `docs/lines/proposals.md` P4.

## Findings

* **B1 closed** (read). No line on the branch or in HOST-IW-REAL.md now says the default moves without the owner's word or the
  queued case: `design.md`'s Decided line reads "quinn's default (12 000 B); 32 packets (38 400 B) stays opt-in, the owner's
  call", whose "measured; the owner"; the evidence's Verdict reads "**The default does not move on this result.**"; T2 reads
  "**the default stays 12 000 B**, the owner's call (2026-10-13)"; HOST-IW-REAL item 6 "no build is owed". Each correction keeps
  the old text in a dated line. Searched for "decided on a real path", "build, owed", "Adopt 38 400", "no owner word": each
  appears only inside a correction line. The RFC 9002 §7.2 quote is the same words as `docs/lines/proposals.md` P4's;
  `link-conditions.md` item 3 does say "*proposed, opt-in* since row 191 (the owner, 2026-10-13): the default is quinn's 12 000".
* **m1 closed**: every summary of the A/A (T2, the Verdict, HOST-IW-REAL item 1) is scoped to the first picture and names D2's
  fill A/A +1.7 % [+1.0, +2.6]; `design.md`'s line quotes no A/A.
* **m2 closed** (measured): `jump.test.mjs` passes on the fix (0.9 s) and fails on four mutants of `jump.mjs`, the fix's two
  (the race removed; the reject not called: both time out at 30 s) and two more of mine (`row.pageError` not set; the error
  without its message): `HOST-IW-REAL-FIX-REVIEW/mutants.txt`. The gate runs it under `$browser` and `skip`s it otherwise
  (both defined in `scripts/gate.sh`). The review's side note (any uncaught page error ends a visit) is left as built with a
  reason in the fix's Result item 3; acceptable: a page that throws during a check is a failed check either way.
* **n1 closed**: true to the code. `jump.mjs` sets `row.firstShownMs = Math.round(shown.t)`, `shown.t` the page's
  `performance.now()`; `row.fillMs` is the controller's `fillMs = now() - this.issuedAt` (`client/view/controller.js`:164).
* **n2 closed**: the Scope names `usb_cine` twice in us-west-2 and `dbts_b1-q8-g8` once in centralus, run D withheld.
* **Nothing else changed**: the diff holds only those five files; the transport line's *Last verified* clause and an *In
  flight* bullet are the line-doc update the procedure asks of a row. `check_links.py` (409 files, 0 unresolved),
  `check_personal_paths.sh` and `comment_budget.sh` pass on ffe6a56aa. The whole gate not run (docs and one lab test changed).

Notes, no fix row:

* **n3** (for the coordinator): the docs say the default moves "on the owner's word, or once that case runs on the host with a
  38 400 B arm" and name HOST-ASK-QUEUE; HOST-ASK-QUEUE is done (12:52) with arms P, R, W and no 38 400 B arm. No row now runs the
  queued case with B, so the default waits on the owner's word alone until one is appended.
* **n4**: the transport line's *In flight* bullet on `claude/host-iw-real` ends "Its fix's review is owed"; now done. Left for
  the branch's next writer or the gather (a review pushes nothing to the author's branch).

## Result

1. **No blocker. B1, m1, m2, n1, n2 closed** against `docs/queue/HOST-IW-REAL-REVIEW.md`; the new test fails without its fix
   (4 of 4 mutants, measured); nothing else changed. `claude/host-iw-real` at ffe6a56aa is ready for a gather into
   `claude/release-v0` (not done here: no merge in this brief).
2. Fixtures: none run against the host; the test on this session's Chromium and node v22.23.5, a local HTTP page that throws.
3. Owner decision: whether to make 38 400 B the default now, knowing the trade, or have a row run the queued case with a 38 400 B
   arm on the host first (n3).

**For the owner, in plain words**: the documents now say what the test showed and no more. The bigger first burst (38 400
bytes instead of 12 000) made the first picture appear 8-10 % sooner on the lab host's real path, and that is recorded;
the default stays 12 000 bytes, your October call, because the one case where the bigger burst was slower (a request
squeezing through a small network buffer, about 12 % slower in the lab) was not part of the test. I checked every changed
line, and broke the test driver's new safety exit four ways: the new test caught all four. One thing to know: the
queued-request test that ran today on the host did not include the bigger burst, so nothing is scheduled to settle that case;
it is yours to decide, or to ask for one more host run.
