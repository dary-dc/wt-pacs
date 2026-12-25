# APP-ROUTES-WITHOUT-LINK-FIX-REVIEW: findings

Blind review, 2026-12-25, of `61f8a94e4..721af2dd9` on `claude/app-routes-without-link` (PR 848, a draft into
`claude/app-options`) against `docs/queue/APP-ROUTES-WITHOUT-LINK-REVIEW/findings.md` and the fix's brief; this session
wrote none of it. Theory page: nothing was built or run, by the page or by this review.

**Diff scope.** Three files: `docs/app/evidence/routes-without-a-link.md` (answers 1, 2, 4, 5; §3's processor and code
cells; §4's one clause; §5; §6; Fixtures; plain words), `docs/app/README.md` item 5's last sentence, `docs/lines/app.md`
(its date line and its routes entry). Nothing else changed. Appended rows: WEBVIEW-FETCH-FILL-CELL and its review
(`587cf5a33`, 12 lines of the queue file).

**Each finding, read again at its source** (the page's branch unless named):

* **B1 closed.** Answer 1 now separates time from memory and processor. Read in *RR* (`resources-by-route.md`): §1's
  table "≥ ~57 not known by part. Candidates: link chunks not yet collected (≤ 64.7)", the ring "≤ 9.6", the engine at
  rest "≥ ~79", the provider's "23.8", the app process's "the OkHttp link"; §2 "K ÷ C is 1.71 × (1.65–1.80)" and "the
  renderer's other ~238 ticks: the page's start, its six JavaScript engines, the digests, the link's chunks"; §Defects
  D2 (the relay on the runner, `Carrier.kt` over WebSocket). ≤ 64.7 + ≤ 9.6 ≈ 74 (*derived*, as the page labels it).
  Answer 2, §3's processor cell, §5, the README and the plain words follow; each carries a dated correction note.
* **B2 closed.** Answer 4 and the K-e row cite `frames-over-http3.md` §Verdict with its scope: read there "10 of 10 drops
  and 10 of 10 returns" (the fill) and "at every drop and at half the returns" (frame by frame), and §Results' table
  (5 moved, 5 died at the return); Chromium, not a WebView; *WA* §5.5's 20 of 20 named a quinn stand-in. The door is
  named (`series-server --features lab-get`, 4443). WEBVIEW-FETCH-FILL-CELL's plan read: §The phone cell's arms
  (`built`, `built&change=redial`, `built&change=recycle`, `fetch-fill`, Williams square, read there) with the WebView in
  Chrome's place, and its step 2 asks first how a WebView reaches QUIC without `--origin-to-force-quic-on`, the cell's
  one flag (§The phone cell, read): the right first question. Its shell `claude/app-shell-probe` `349dd3fed` is that
  branch's tip; `app-shell-options.md` §9.4 exists (on `claude/app-client-cost` and others).
* **B3 closed.** §6 states what K-e must beat from *D* §1, read there: "Android's whole gain is under about 0.8 s",
  "a tie with a native re-dial at best", `T + 2.1R` "0.20–0.57 s", and §5's "1.6–2.7 s"; holds and refuted each say what
  follows, and the holds criterion is the phone cell's own ("shorter than the best (a) arm's in most rounds", read). Why
  K-e against K-f first is argued (the part's gain already in `native-migration.md` §5.3's arms).
* **B4 closed.** iOS now *D*'s order; "the right answer on iOS if the iPhone sitting refutes §4" found verbatim in *D*;
  "reverses nothing" corrected in place with its reason.
* **m1 closed** (1.71 ×). **m2 closed**: `lab_get.rs` has `#[cfg(test)]` at line 237 at both `8c7d66454` and `6572aa4cc`
  (the file identical at the two), so 236 lines above its tests. **m3 closed** (§5 names `claude/web-view-own-transport`).

Scratch merge of `721af2dd9` into `claude/app-options` `3c34c7426`: clean. The gate's line-doc size step there: within
12 288 (largest `docs/lines/client.md` 12 278; `docs/lines/app.md` 7 184). `scripts/check_links.py`: 3 unresolved, all
in files the branch does not touch, as before. `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this
container (no WASM build of the client; nothing installed, the procedure's step 6): `gate.log` beside this file.
CI did not run.

## Blockers

None.

## Minors (wording; for the row that gathers minors, no fix row)

* **n1.** `lab_get.rs` is cited at two commits on two branches: `6572aa4cc` on `claude/fetch-fill-phone-tools` (answer 4,
  §6) and `8c7d66454` on `claude/frames-over-http3-design` (§1's K-e row). The file is identical at both; one citation
  would do.
* **n2.** §3's memory cell for the page's own transport still reads "the engine's, as the link's column, less the native
  part", while the processor cell now says "less the link's unseparated share"; the memory cell could say the same of
  the link's chunks.

Ready to merge: `claude/app-routes-without-link`, `721af2dd9` (into `claude/app-options`). Not merged (the brief).
