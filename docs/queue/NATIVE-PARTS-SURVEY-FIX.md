state: done
started: 2026-12-22 16:16 UTC
heartbeat: 2026-12-22 16:18 UTC
by: ZUkaFZ4o
outputs: claude/native-parts-survey, 0e2e88df9, PR 630

## Resume

2026-12-22 16:16 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: `claude/native-parts-survey` at `0e2e88df9` (draft PR 630 updated), docs only, `docs/native/evidence/native-parts.md` corrected in place, one line in `docs/lines/native.md`.
* B1 closed: §2 (b) now lists the app's scheme as a WebView's own binary route on both platforms (Android `shouldInterceptRequest` 4–5 copies, 0.30–2.8 ms; iOS `WKURLSchemeHandler` 3–4 copies, 0.17–1.8 ms a 262 144-byte frame, the main-thread wait), each number equal to `local-link-cost.md` §2.1, §2.2, §3 (theory there); the iOS paragraph carries a dated correction note; §2's table, §7's iOS cells and the plain-words sentence ("iOS sends only text") corrected. Android-only copy-free (shared memory) claim unchanged.
* m1: N36 quoted as the page reads ("The contents of the slice are copied … to JavaScript"), re-fetched and matched 2026-12-22.
* m2: Labels name N1–N43 and N26b. m3: size rows for (b), (d), (e), each **not found**. m4: Japan's focus condition stated as not read (the Answer and §3).
Checks: `check_links.py` the same 3 old unresolved links as the base; `check_personal_paths.sh` passes; `gate.sh` not run (docs only; its prerequisites, wasm-pack and the WASM bundle, absent in this container, as the review found). CI read on the PR.
For the owner, in plain words: the survey had said iPhones can pass pictures from app to page only as text; that was wrong, the app can answer the page's requests with raw bytes at a few copies, as the earlier study found. Only Android can share memory with no copy; that stands. NATIVE-PARTS-SURVEY-FIX-REVIEW is next.
