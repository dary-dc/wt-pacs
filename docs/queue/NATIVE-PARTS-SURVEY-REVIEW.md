state: done
started: 2026-12-22 16:11 UTC
heartbeat: 2026-12-22 16:14 UTC
by: D45EZBvq
outputs: docs/queue/NATIVE-PARTS-SURVEY-REVIEW/findings.md on claude/work-ledger; fix rows NATIVE-PARTS-SURVEY-FIX(-REVIEW); PR 630 not merged

## Plan

Blind review of PR 630 (`claude/native-parts-survey` at c449555c9, two commits, docs only) against the NATIVE-PARTS-SURVEY brief and §Reviews.
1. Brief coverage: options (a)-(f) by boundary; per option: what is built and who maintains it, copies and CPU a frame, what may move later, Android and iOS, store rules, size, what is lost, fallback; two or three trials with the smallest emulator trial each; one plain page.
2. Sources: every quote marked verbatim is spot-checked against the official page (as many as fetchable); each elimination rests on a sourced hard constraint, not taste.
3. Claims about this repo (the three message boundaries, `TransportSession`, the downloader) checked against the code.
4. Labels: theory/derived/measured; nothing run is claimed run; no private names; CLAUDE.md docs rules (design.md one line, line doc).
5. Gate --quick on the branch tree (what this container can run, named).
Ends "ready to merge: claude/native-parts-survey, <commit>" (not merged, per the row) or fix rows appended with their review.

## Resume

2026-12-22 16:12 UTC: 16:20 UTC: repo claims checked (boundaries, crates, LL numbers match). One finding so far: iOS binary via the app's scheme (LL §2.2) dropped from (b), §7 and plain words. Next: spot-check sources N1,N5,N19-N21,N26b,N27,N36-N38 by fetch; gate --quick; verdict.
2026-12-22 16:11 UTC: claimed. Next: the brief.

## Result

Blind review of draft PR 630 (`claude/native-parts-survey` at c449555c9, docs only): **not ready to merge**, one blocker and four minors in `docs/queue/NATIVE-PARTS-SURVEY-REVIEW/findings.md`; fix row NATIVE-PARTS-SURVEY-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.
Checked: the brief's six options and per-option fields; the repo claims at c449555c9 (three boundaries, decoded frames crossing the downloader's, three `TransportSession`s, the two Rust sessions sharing only `common/fod` and `common/frame-envelope`); §1's numbers equal `local-link-cost.md` §3; 25 quotes re-fetched and matched verbatim (N1, N5, N19–N22, N26b, N27, N29–N31, N35, N37–N39, N42).
B1: iOS's binary route, the app's scheme (`WKURLSchemeHandler`, 3–4 copies, 0.17–1.8 ms a frame, theory, `local-link-cost.md` §2.2), is missing from (b), and §7 and the plain words say iOS carries only text (base64). The Android-only copy-free claim stands.
m1 N36 not verbatim ("is" for "are"); m2 Labels name N1–N38, sources run to N43; m3 no size line for (b), (d), (e); m4 the focus condition read for the EU only, applied to Japan too.
Links: the same 3 old unresolved as the base; personal paths pass. `scripts/gate.sh --quick` stops at its prerequisites here (the WASM client's pkg missing, wasm-pack absent): not run, CI's run on the PR to read.
For the owner: the survey is sound and well sourced, and its ranking (the page unchanged over a local link first, one Rust transport second, Android shared memory third) holds. One sentence is wrong in a way that matters: it says an iPhone can pass the page only text, which would rule out a native decoder on iPhone. The app can in fact answer the page with raw bytes through its own address scheme, with a few copies; only the copy-free path is Android's alone. The fix row corrects that and four small slips; nothing in the product is affected.
