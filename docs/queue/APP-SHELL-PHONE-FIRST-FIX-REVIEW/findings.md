# APP-SHELL-PHONE-FIRST-FIX-REVIEW: findings

*Blind review, 2026-12-24, of `docs/queue/APP-SHELL-PHONE-FIRST/page.md` as corrected at ledger `9dddac821`, read as the diff
from `0abbe678b`, against the brief, `docs/queue/APP-SHELL-PHONE-FIRST-REVIEW/findings.md` and `queue-measure-2026-12-22.md`
§Reviews. This session wrote none of the page, the findings or the correction. Nothing was built or run. The sources were
fetched 2026-12-24 with `curl`, and the HTML was reduced to text before matching.*

## The new quotes at their sources

| quote | at its source | how checked |
| --- | --- | --- |
| Q1 `on_request`: "Sets a hook … add or override headers on the Response, for example to append custom CORS or caching headers." | found, verbatim; the page's crate is 2.4.0 | the docs.rs page's text, exact match; the version is in its sidebar |
| Q2 "Registers a URI scheme protocol available to all webviews." and "It’s a function that takes a request and returns a response." (curly apostrophe); `http::Response::builder()` in its example | found, verbatim; tauri 2.13.1 | exact match; version in sidebar |
| P9 `return bridge.getLocalServer().shouldInterceptRequest(request);` at line 23 | found at line 23 on `main` | raw file, `grep -n` |

## The findings' items

* **B1 closed.** §The answer ranks the plain WebViews and Tauri 2 as level on reading, with Capacitor third. It leaves the
  order to APP-SHELL-TAURI-ARM and to *Q* §5 item 1. §1's Android isolation and serving cells quote Q1 and Q2. §2's
  Android line says both steps are within Tauri's documented mechanisms, and only Q1 answers the serving step. P3's
  caution is now named for both loopback servers, labelled as theory. §3 takes the header from Q1's hook, with no protocol
  of ours, and drops the refutation already met on reading. The plain-words paragraph is rewritten to match.
  No line outside the two "Before" quotes still says Tauri's documented mechanisms miss an Android step (`grep`:
  "outside its documented", "do not reach").
* **m1 closed.** Capacitor's serving is now P9, by interception, the same as Tauri's default path, and its third place
  is unchanged.
* **m2 closed.** The isolation cell names the measured origin (`https://appassets.androidplatform.net`, by interception)
  and marks the loopback origin as **not measured**.
* **Nothing else changed.** The diff touches only the places the brief names, the scope line (the two crate versions
  read), the sources list (Q1, Q2, P9) and a dated note on the correction. In §3, the dropped refutation is replaced by
  a refutation by failure: the localhost-plugin arm fails where the plain shell passes. It is new text, but it is the
  plain negation of the corrected prediction, and the page's rules want a refutation for each prediction. It is not a
  reopening.
* **No shell still ranked below its best.** Tauri's best Android arm is the one the page now reads (Q1 plus a Kotlin
  plugin for the allowlist), and the amended APP-SHELL-TAURI-ARM builds it. Capacitor is third because of the layers it
  adds for no gain (theory), not because of a mechanism it lacks. It is "last, not out", so it is not eliminated without
  a sourced hard constraint.

## Minors (for the row that gathers minors; no fix row)

* **m1** The brief asked for "the Result's verdict" to be corrected. The FIX's Result says it was. But
  `docs/queue/APP-SHELL-PHONE-FIRST.md` §Result still reads "the system WebViews used directly lead, Tauri 2 second"
  and "So the header and the serving path both become our own code in Tauri as well." That Result is pinned to
  `0abbe678b`, and the page carries the correction, so nothing downstream reads it wrong. Still, a dated "corrected"
  line under it, in disk-access §2's form, would keep the two from disagreeing.
* **m2** §The decision lists two outcomes, "Tauri 2 stays" or "another shell leads". The corrected answer is a third
  one, level on reading with the order left to a build, and the decision's list does not name it.
* **m3** The page's note says each correction shows "what it replaced". Only §The answer, §2's Android line and §3's
  refutation do. The four §1 cell corrections and §3's isolation prediction have no "Before:" text. The old text is
  in `0abbe678b`.

## Verdict

No blocker. B1, m1 and m2 are closed as the findings state them. Nothing is to be merged: the page lives on
`claude/work-ledger`. APP-SHELL-TAURI-ARM can start from the corrected page's §3.

Scope: reading only. Tauri docs read on docs.rs on 2026-12-24 (tauri 2.13.1, tauri-plugin-localhost 2.4.0), Capacitor's
`main`, undated. Nothing ran on a phone, an emulator or a simulator.

## In plain words, for the owner

The first review found that the page had undersold Tauri on Android: a Tauri plugin already does what we need there.
I checked the corrected page. The new quotes are exactly what the Tauri and Capacitor sources say. The page now says,
on paper, that using the phone's own web view directly and using Tauri come out level for phones, with Capacitor third.
The tie is to be settled by actually building the viewer in Tauri on the emulator and simulator, and by your open choice
of language for the network part on iPhones. Nothing else on the page was changed. Three small wording gaps are left for
a later cleanup. The main one is that the first row's short summary still shows the old ranking, though the page
itself is correct. Nothing needs your decision from this review.
