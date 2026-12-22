# NATIVE-PARTS-SURVEY-FIX-REVIEW: findings

Blind review of `claude/native-parts-survey` at `0e2e88df9` (draft PR 630, into `claude/release-gather-studies`), the fix of
`NATIVE-PARTS-SURVEY-REVIEW/findings.md`'s B1 and m1–m4, against `c449555c9`. Reviewed 2026-12-22 by a session that wrote none
of it. Docs only; nothing measured.

## What was checked

* **The diff** `c449555c9..0e2e88df9`: two files, `docs/native/evidence/native-parts.md` (+22 −10) and one line of
  `docs/lines/native.md`. Every hunk maps to B1 or m1–m4; nothing else changed.
* **B1, closed.** §2 (b) now lists the app's scheme on Android (`shouldInterceptRequest`) and on iOS (`WKURLSchemeHandler`);
  §2's table row, §7's (b) row and iOS cell, and the plain-words paragraph corrected in place, the iOS paragraph with a dated
  correction note (`docs/adr/disk-access.md` §2's model). Each new number compared with `local-link-cost.md` on the branch:
  Android 4–5 copies (§2.1 table), 0.30–2.8 ms (§3: 0.30–2.78); iOS 3–4 copies (§2.2 table), 0.17–1.8 ms (§3: 0.17–1.77);
  `callOnMainRunLoopAndWait` (§2.2); 4 KiB a JNI call and the 64 KiB held tail (§2.1); "ranked second on both platforms, after
  the loopback WebSocket" (§The answer's verdict). All equal. The Android-only copy-free claim and §8's "iOS has no counterpart
  (not found)" (about shared memory) stand, as the brief asks. No sentence left saying iOS carries only text or only base64
  (the page searched for "base64", "only text", "no binary").
* **m1, closed.** N36 re-fetched 2026-12-22 by this session: "The contents of the slice are copied into a JavaScript TypedArray
  from the Wasm linear memory when returning a boxed slice to JavaScript, and vice versa …"; the survey quotes the first clause
  verbatim.
* **m2, closed.** Labels now read "N1–N43 and N26b".
* **m3, closed.** Size lines added to (b) (both columns), (d) and (e), each **not found**.
* **m4, closed.** The Answer and §4 now scope N21's focus condition to the EU and say Japan's condition was not read.
* **Checks.** `scripts/check_links.py`: 3 unresolved on both the branch and `c449555c9`, the same 3 old links;
  `scripts/check_personal_paths.sh` passes. `scripts/gate.sh` not run: docs only, and its prerequisites (the WASM package,
  wasm-pack) are absent in this container, as the earlier review found. CI: no check run or status on `0e2e88df9` (none
  is triggered for this branch); none read.

## Nit (not a blocker; for whoever next edits the page)

* **n1.** §2's iOS paragraph says a busy main thread "adds its longest task, about a display frame"; `local-link-cost.md`
  (its 2026-12-21 correction and §3) says the longest task *in front of each hop*, about a display frame *when the UI keeps
  its budget*. The fix's shorter wording drops both qualifiers. No number or verdict moves.

## Verdict

ready to merge: claude/native-parts-survey, 0e2e88df9 (into `claude/release-gather-studies`; not merged by this row).
No defect or waste in the product was found (docs only), so no fix row.

In plain words, for the owner: the survey now says correctly that an iPhone app can hand pictures to the page as bytes,
through an address the app itself answers, at a cost of a few copies and about a millisecond or two a frame; only the
copy-free shared memory is Android's alone. The four small corrections are in, and nothing else in the page moved.
