# RESEND-HOW-OFTEN-FIX-REVIEW: findings

2027-01-01, blind review of the fix to `docs/queue/RESEND-HOW-OFTEN/page.md` (`8cc28f69cd`, by `fzxrEbYN`; this session
wrote none of the page, its review or its fix), against `RESEND-HOW-OFTEN-REVIEW/findings.md`. Code read at
`claude/ordered-list-only` `27eebeff2a`, the commit the page names. *Reading only:* nothing built or run, no browser.

**Verdict: holds.** B1 is closed and reached by this reading; m1–m4 are closed; every hunk of `51239c5f33..8cc28f69cd`
belongs to B1 or one of m1–m4. Two wording minors below; neither moves a case, a count or a verdict.

## B1, reached by this reading (read)

* `downloader.js` at `27eebeff2a`: an exact decoder's `failed` drops the kept copy and fails the frame (l. 717–722);
  `fail` clears `named` and `exact.asked` (l. 96–98); a `done` with `exact: false` is never kept (`keep`, l. 646); a frame
  failed on its way goes into `hadHere` before `fail` (l. 431–437); every frame that lands goes into `hadHere` (l. 235).
* `controller.js`: `#fetchExact` marks the slice failed on `info.exact !== true` or a refusal (l. 433, 440, 445–446);
  `showExact` returns early only for a slice asked and not failed (l. 406), so a press asks it again; `#askExactAhead`
  skips a failed slice (`owed`, l. 415), so only the press does (the fix's added sentence, holds). The product's own test
  says so: `controller.test.mjs` l. 619–627, "a failed exact request can be asked again on the same frame".
* Again in `askExact`: no copy (l. 664), `named` (l. 668), `exactHeld` false once named (l. 659), not `held` (no record
  for an exact frame, l. 422), so `listed` keeps it and `sendList` names it in `resend` (l. 419). C8 is real as written.
* What the page says of it holds: who (everyone pressing lossless), how often **not known**, the second decode most likely
  failing again labelled theory (`decoder.js` l. 29–42, a mismatch already decoded twice on two routes), removable by the
  page alone (theory). The struck item now names only key and G 1 view frames; C7's last sentence now names only view
  frames and points to C8. Table, §2(b) and (c), §3, §4, the proposed `WIRE.md` lines and the owner's lines carry C8.

## m1–m4

* **m1 closed.** C3's cell, §2(b), §2(c) and the table add "those done and not yet acknowledged under C1, C2, C6";
  `replace` l. 588, the record kept until `ack` l. 61 and 974, kept on `done` l. 704, all as cited. `isReference`
  (l. 614) keeps only records already re-asked (`decoder === null`), so it adds none bound to the lost decoder.
* **m2 closed.** C4 cites `#wait` l. 439, 456–461 (`setTimeout(() => this.#askExactAhead(), this.#retryMs)`).
* **m3 closed.** `dbts_a_max` 84 × 1215×2761 and `dbts_c_max` 82 × 1833×2971 at `docs/FIXTURES.md` l. 509, 511, both 12
  of 16 bits; 722 / 282 / 447 Mpx recomputed (derived); coded sizes "not in the docs"; the claim narrowed to "no series
  the page sized"; the two-group floor `controller.js` l. 154 and `docs/adr/stream-shape.md` l. 331, 16 at G 8 = 2 × 8.
* **m4 closed.** C5's cell and §2(a) add another tab under another identity (`cache.js` `seriesDir` l. 108–109: a
  manifest not the identity empties the directory) and a data clear; "not known" stands.

## Minors (wording; no fix row, §Rules of this file)

* **n1. "Four of the eight cases the page could remove itself"** (the owner's lines): the table marks five cases
  removable (C2, C3 with C3′, C4, C6, C8), by four changes (§3's bullets: C3/C3′/C4 share one). The line doc repeats
  "four removable". The pre-fix "Three of the seven" counted the changes the same way. Read: "five of the eight cases,
  by four changes".
* **n2. §5's mapping** ("C1 under `memory`, C5–C7 under `disk`, C2 under `none`") does not place C8, nor C3 and C4,
  which occur under any store value; so `resent > 0` under `"disk"` does not by itself tell C5–C7 from C3, C4 or C8.
  The proposal is a count, not a cause: a sentence saying so is enough. Outside the fix's brief (it names no §5 change),
  and true before it for C3 and C4.

*Fixtures and limits:* the repository's sizes as the page cites them; the client at `27eebeff2a` only; no run of any kind.
