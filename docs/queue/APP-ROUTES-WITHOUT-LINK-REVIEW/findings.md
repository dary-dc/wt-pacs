# APP-ROUTES-WITHOUT-LINK-REVIEW: findings

Blind review, 2026-12-25, of `docs/app/evidence/routes-without-a-link.md` on `claude/app-routes-without-link`
`61f8a94e4` (PR 848, a draft into `claude/app-options`); this session wrote none of it. Every number was read again at
the section the page names, on the same branch (`viewer-over-its-own-webtransport.md` on `claude/web-view-own-transport`).
Theory page: nothing was built or run, by the page or by this review.

Read and found as the page quotes them: *LL* §6 (3.52 / 59.0, 10.98 / 299.5, 1.30 / 27.8 ms, at most 13.8 ms, "no link
binds", 53–65 ms and 6.9–8.4 s); *RR* §1–§2 and §6 (1.98 ×, ≥ ~79, 131.6, ≥ ~57, 23.8, 766 / 443 ticks, ~238 of ~323,
317.9 / 217.7 MiB, 0.87–1.82 ×, "at least about 100–210 MiB"); *WA* §5.5 (20 of 20), §5.13 (TN2277), §9.1 a10, §9.3
("Marshalling across the JNI layer has non-trivial costs", O113); *D* §4's pros and The skeptic's case; *RC* §2 (195, 135,
87, 1 312, 422); the owner's 2026-12-23 words in `viewer-over-its-own-webtransport.md` §Results. README's K-f row
correction matches that page's run 51355742467.

Gate: `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container (no WASM build of the client;
not installed, by the procedure's step 6). Run alone: the line-doc size step on a scratch merge into `claude/app-options`
(largest line doc 12 278 bytes, within 12 288; `docs/lines/app.md` 7 090) and `scripts/check_links.py` (3 unresolved,
all in files the branch does not change, the same on `claude/app-options`). CI did not run.

## Blockers

* **B1. The headline puts the resources in the engine beyond what *RR* says.** The page's answer 1 ("our pages put almost
  all of the resources in the second"), answer 2 ("only one half saves resources"), §3's processor cell ("the engine's:
  ~238 ticks"), §5 ("the link is the smaller cost, the engine the larger") and the plain words ("nearly all the extra
  memory and processor time we saw is the web engine"). *RR* names the link inside those wholes: the ≥ ~57 MiB of the
  fill's transient is "**not known by part**", "Candidates: link chunks not yet collected (≤ 64.7)"; the ring is ≤ 9.6;
  the app process's 110.3 holds "the OkHttp link"; and the ~238 ticks are "the page's start, its six JavaScript engines,
  the digests, the link's chunks". So the link's share of memory and processor is not separated from the engine's: up to
  about 74 MiB at the peak could be the link's (≤ 64.7 + ≤ 9.6, *derived*), and an unknown part of the 238 ticks. What
  the evidence does support: the link is small **in time** on one S23 (*LL* §6); the engine's floor at rest (≥ ~79 MiB,
  and the provider's 23.8) stays with every page-kept route. The emulator run's link was the relay over OkHttp, not the
  S23's port or scheme: say which link each number is. Fix in place (`docs/adr/disk-access.md` §2's model).
* **B2. The deciding Android cell is not ready as the page says.** The page: "its refutation costs one phone cell
  already planned" and "No row appended: the deciding trial already exists". The sitting's list
  (`docs/queue-measure-2026-12-22.md` §The phone: one sitting) gives that cell as "the owner's decision, after
  EMULATOR-SWITCH-ORDER: with stock nginx it is expected to read `died` at every switch". Run as listed, it reads
  *refuted* for the door's reason, not the WebView's. The page asks for "a door that accepts a moved connection" but names
  none, and does not cite `docs/transport/evidence/frames-over-http3.md` §Verdict on `claude/app-routes-without-link`: on the
  product's own server, its lab HTTP/3 path, the fill as one ranged `GET` moved at 10 of 10 drops and 10 of 10 returns;
  frame by frame it moved "at every drop and at half the returns" (*measured*, emulator, behaviour). *WA* §5.5's 20 of 20
  was a quinn stand-in (`lab/http3-get`), not the product's server. Fix: cite it with that scope (fill against frame by
  frame), name the door the cell must use, and append the row that re-specifies the cell on it (by the file's rule, a
  problem found gets its action the same day), or say why the cell as listed decides.
* **B3. Android's order rests on the move, which *D* ranks last.** *D* §1: on Android "noticing gains only the page's
  dial's delay, and with that dial fast Android's whole gain is under about 0.8 s (*derived*, §1) and the choice of
  network; migration not first: ... a tie with a native re-dial at best". The page picks K-e first because "it may move"
  and never weighs that. From both sides: for no link at all, K-f already works on WebView 133 and 162 and re-dials as the
  browser does (*measured*, emulator), so K-e's move earns its place only by beating a re-dial; for the page with its link,
  the gains *D* does credit on Android (a connection held ready, the choice of network) are the part's, and neither K-e
  nor K-f has them. §6 also says what follows only if K-e is refuted, not if it holds. Fix: §6 states, from *D* §1, what
  K-e's move must beat and by how much, what follows if it holds and if it is refuted, and why K-e against K-f is a
  better first trial than K-f against the page with its link (or reorders).
* **B4. iOS's order contradicts the page that it says it reverses nothing in.** The page: iOS "**no web view** ...
  first, *provisional*", and "This reverses nothing in *D*'s provisional 'the network native, the page kept'". *D*'s
  answer to the skeptic for a complete native app: "It is the right answer on iOS if the iPhone sitting refutes §4", and
  §4: iOS the page kept "**if** an iPhone runs it at an acceptable memory, decode time and paint". The page's own
  refuting trial for iOS is that same test of the page kept, and it says "none can refute it without an iPhone": a first
  route that nothing tests first. Strongest case for the page with its link on iOS: the scheme streams (simulator),
  every no-web-view route on iOS is theory (no change and no paint ran there), and every screen is written again. Fix:
  either give iOS's order as *D*'s (the page kept, tried first on an iPhone; no web view if refuted), or say in place that
  the page reverses *D* on iOS, on what, and correct "reverses nothing".

## Minors

* **m1.** "1.73 × its processor": *RR* derives K ÷ C as **1.71 × (1.65–1.80)**; 1.73 × (1.68–1.75) is B ÷ C, and the run's
  1.73 × (1.65–3.56) "carries C's 'two values'". Quote 1.71 × for the page kept.
* **m2.** K-e's door "150–250 lines (*theory*)": a lab HTTP/3 path exists on the product's server (`frames-over-http3.md`);
  its lines can be read and labelled *read*, or the page says why the product's door would differ.
* **m3.** §5 cites `viewer-over-its-own-webtransport.md` without its branch (§1 names `claude/web-view-own-transport`).

Not merged (the brief). The fix and its review are appended to the queue file: APP-ROUTES-WITHOUT-LINK-FIX and
APP-ROUTES-WITHOUT-LINK-FIX-REVIEW.
