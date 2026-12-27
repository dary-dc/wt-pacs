# LINKS-LEANEST-FIRST-FIX-REVIEW: findings

Blind review, 2026-12-27, of `claude/links-leanest-first` `390b08a33c..acd58ce3c6` (draft PR 1067 into
`claude/app-docs-gather` at `90916d34fe`), against `docs/queue/LINKS-LEANEST-FIRST-REVIEW/findings.md` B1 and m1 and the
fix's brief. Text only: read and recomputed from `page-kept-whole.md` §1's table; nothing built or run. The reviewer
wrote none of the work.

## Checks

* **Changed:** four files, the sentences the brief names, plus two small edits outside them, each true: the head note
  now names §8's sockets as the loopback's form, and §Fixtures and limits names the S23 links sitting as a phone input.
  Nothing else of the pages changed.
* **B1, §The decision's *Answer*: closed.** The new paragraph says the counts are the loopback's form, the fallback,
  and names what `app-session.ts` removes and adds by §1's pieces (listener, port, launch's key, iOS's reopening; the
  carrier, isolation, iOS's in-process call not built; Android's page server kept), no new line count. Each piece is a
  row of §1's "two designs" table.
* **B1, §In plain words, the two paragraphs named: corrected in place, old words quoted**, the recommendation said to
  be the page's, not the owner's. Figures traced to §1 (*measured*): `journal` 0.367 and 0.771 × `wt` on the S23 ("about
  a third", "about three quarters"); 0.45 and 0.79 of `ws` on the emulator ("about half and four fifths"); the port
  between them on both fixtures (S23 0.497 and 0.841; emulator 0.66 and 0.89). Correct.
* **m1: closed.** Both tables now say 162 (emulator) and 159 (the S23); "not 133" is §1's own line ("Not offered … stock
  WebView 133").
* **Scratch merge onto `90916d34fe`:** no conflict; `check_links.py` 3 unresolved, the base's 3; every line doc within
  12 288 bytes (`docs/lines/app.md` 12 277); comment budget ok. Gate not run in full (documents only); CI did not run.

## Blockers

**B1. §In plain words still gives the socket as the iPhone's design.** The fix's *Done when*: "no section of
`page-kept-whole.md` outside §2 to §7 gives the socket as the leanest or the design." The section's paragraph *Added
2026-12-26, the app away and back (§8)* still reads: "So the iPhone app must open its inside socket again each time it
comes back, and start the page again if iOS threw the page away. In all, coming back costs about 30 more lines across
the Rust piece and the two small apps, and none in the page." Two paragraphs above, the new recommendation says it
"drops … the iPhone's reopening of it at each return". The closing paragraph keeps "Nothing here ran on a real phone"
and "the next real step … says whether the inside-the-phone socket holds on a phone", where the same section now quotes
the S23's links sitting; the added parenthesis does not take back the first sentence. Fix: say in place that the
paragraph is the fallback's return, what the recommended form's return needs (the network's re-dial only, §1's "iOS at
a return" row), and correct "Nothing here ran on a real phone" to what did.

**B2. Where the socket is leaner: the plain words, §1's bullet and its Recommendation understate it against §1's table.**
New in the plain words: "The socket is the leaner only on the app's own screen thread and, with decoding on, in peak
memory." §1 (l. 89–90: "peak memory decode on"; l. 115: "Its one measured lead is the app's UI thread and, decode on,
peak memory") says the same. §1's table (*measured*, S23): decode off peak PSS `ws` 254.5 MiB against `journal` 266.25,
`port` 271.6, `shared` 276.25; decode off renderer main `ws` 0.569 s a GiB against 0.648, 0.663, 0.683. The socket is
lower in peak memory with decoding off too, and on the renderer's main thread with decoding off. Fix: the three
sentences say peak memory both ways and the renderer's main thread decode off, from the table; the recommendation is
unaffected.

## Minors (for the gathering row)

* **m1.** The plain words' "about a third … of the processor the browser's own connection costs" leaves out §1's caveat
  that `wt` stalled in three of its four counted visits, so each × `wt` carries its stalls; the emulator's ratio to `ws`
  beside it does not. One clause.
