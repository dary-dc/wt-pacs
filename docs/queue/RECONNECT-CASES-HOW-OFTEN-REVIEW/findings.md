# RECONNECT-CASES-HOW-OFTEN-REVIEW: findings

2026-12-24, blind (this session wrote none of the work). Reviewed: PR 821, `claude/reconnect-cases` `a10c465ab`, against
RECONNECT-CASES-HOW-OFTEN's brief in `docs/queue-measure-2026-12-22.md` and §Reviews. Not merged (the brief).

## Checked and holding

* **Quotes.** Every quoted string of [Y24], [C12], [AOSP], [H14], [L17] and RFC 9308 found verbatim in files fetched
  2026-12-24 by this session. Hashes: [H14] `8a85b4a8372d`, RFC 9308 `ebe07ab0c29b`, [L17] `e0e622044a20` equal the
  page's (L17 fetched from Google's own copy, `research.google.com/pubs/archive/46403.pdf`, not a course mirror); the
  three HTML pages differ in hash (served pages vary), their words do not. *SC* and *SHO* at `6bf157237`: "five seconds",
  "purposely not documented", "an event every 60 days or so", the 9-day timed restart, 3 s, 71.56 s, 0.007–0.685 s found.
* **Derived numbers recomputed:** 1.1 phone calls an hour (47/225 × 5.2 = 1.09); 43 h observed (225/5.2); 1/216 an
  hour and 0.0019 s; the regrowth (quinn's 12 000 B initial window, 300 kB path, about 3 round trips more, 0.3 s with the
  handshake's `R`); 5.2 × 0.3 = 1.56 s; 108–180 s an hour; the PING packet's 29 B (header protection's sample needs
  pn offset + 20 B), 57/77 B, 41–55 kB and 16–22 kB an hour; 2.6–5.2 × 125 s × 1.05 W = 341–683 J. All hold but B1.
* **Code.** `pauses_test.py` passes; 12 mutants redone: 8 killed, 4 survive (the hide-at-next-step survivor the page
  names; a blank-line skip, equivalent; m2's two). Comment budget ok. Links: the 3 unresolved are `claude/release-v0`'s
  own, unchanged. Line docs within 12 288 B (`native.md` 11 509 B); `claude/release-v0` has not moved since the
  branch's base, so the merged tree is the branch's.
* **CI:** run 51616927419 on `claude/release-reconnect-cases` at `a10c465ab`: parts, deploy, gate (lab, native,
  product) all success.
* **Scope:** six files: the page, `design.md` Open 2's one line, `lines/native.md`, the script, its test, its gate step.
  No product code. The simpler form was looked for: the script is the plain loop over the kept lines; none simpler found.

## Blocker

**B1. A source's claim stretched, and the page's headline rate with it.** The page says, in its answer 1, §1's table
and the owner's paragraph, that "every kind's median lasted longer than the 30 s idle timeout", and derives the lower
bound 2.6 an hour as half of 5.2. [Y24] gives medians for three of its four kinds only: "The median interruption time
for phone was 1 min and 52 s, in-person was 1 min and 12 s, and Teams was 49 s"; the 46 "other" have none. *Derived*
from the source as it stands: at least half of the 179 named-kind interruptions outlast 30 s, 0.5 × 179/225 × 5.2 =
**2.1 an hour**, so the range is **2.1 to 5.2**, not 2.6 to 5.2; the plain words' "most longer than 30 seconds" is not
in the source (the mean of all is 2 min 5 s; "many" is). `docs/native/design.md` Open 2 carries the same 2.6. The
seconds-an-hour bound (0 to 1.6) and the ranking do not move.

## Minors (ride along with the fix)

* **m1. A phone left alone locks.** A reading-room interruption of about two minutes on a phone outlasts a common
  screen lock; once locked, the app is backgrounded and frozen or suspended (§1's second row), so much of the "in front"
  pause is the absence case, which no keep-alive serves. The page's §4 prices a keep-alive on the whole pause. One
  sentence in §1 and §4 naming the screen lock as the split between the two rows, its share **not known** (the phone
  owed cell R122 measures a screen lock).
* **m2. Two test gaps in `pauses_test.py`.** (a) The summary's per-hour rate is not checked (`front / hours` mutated to
  `hidden / hours` survives); (b) the fixture's later reports carry no `fillMs`, but the page's every report after the
  fill does (`reportOf`, `fillMs: ms(page.progress.fillMs)`), so `hides()` picking the first such report is untested in
  the shape the page sends (choosing the last survives). A hide during `sendFilled`'s `await view.telemetry()` is sent
  before the fill's report with `fillMs` set, so `hides()` would take it for the fill (*theory*, a narrow window): name it
  in §5's limits.
* **m3. Populations in rank 1.** [L17]'s 4.4 % counts "QUIC or UDP is blocked or the path's MTU is too small", of
  video clients; RFC 9308's 3–5 % are networks. "averaged over all readers, 3–5 %" mixes the two; say so in the row.
* **m4. The brief asked for Android's and iOS's two latest versions;** the page reads Android 14 and later and leaves
  iOS 18 and 26 **not read**. Labelled, so a minor; read them if cheap.

## Verdict

Not ready to merge: B1. RECONNECT-CASES-HOW-OFTEN-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.
