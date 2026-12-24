# APP-FEATURES-BY-ROUTE-FIX-REVIEW: findings

*2026-12-24, blind review of the fix to `docs/app/evidence/features-by-route.md` on `claude/app-features-by-route`
`b24ed4d32` (page) and `a1f558f34` (line doc), PR 838, into `claude/app-options`, against
`docs/queue/APP-FEATURES-BY-ROUTE-REVIEW/findings.md` and the fix row's brief. Reading only. The needs re-read from
`client/` at `2b7610d05` (the product's files: `viewer/`, `view/`, `paint/`, `decode/`, `transport/`, tests, checks and lab
rigs left out) by a grep for built-ins, syntax, APIs and CSS; MDN from `@mdn/browser-compat-data` 8.1.14 fetched again
with `npm pack`.*

**Recomputed.** `bcd.py` on 8.1.14's `data.json` gives the fix's `bcd.txt` byte for byte (*measured*: `diff` empty).
Every file and line the fix cites (`view.js:67`, `view-worker.js:27`, `:65`, `:66`, `store.js:102`, `downloader.js:753`,
`:910`, `:914`, `consumer.js:206`, `head.js:28`, `:42`, `screen.js:27`, `viewer.js:96`, `:107`, `:210`, `:218`,
`cache.js:112`, `session.ts:36`, `frame-session.ts:203`, `:351`, `paint-worker.js:215`, `:220`, `av1-webcodecs.js:83`)
says what the page says it does. `{min}` is read only under `readMin` (`frame-session.ts:202`). P8 fetched again: both
quotes verbatim, and it names neither WebGL nor WebAssembly, as the page says. W1 (WebKit's preferences file) not
fetched again: outside this session's repository access.

## The floor (attacked first)

**Does not hold: the product needs Android's WebView 120, not 119** (B1). Beyond n35's list, a scan of every
`.name(`, `X.name` and `new X` in the product's files against every `api` and `javascript` key of MDN 8.1.14 with a
`webview_android` first version above 119 or a `webview_ios` one above 26 (*derived*; [`scan.py`](scan.py) over
[`files.txt`](files.txt) at `2b7610d05`, rows [`scan.txt`](scan.txt), each hit read by hand) leaves one call that is not WebTransport's (n12) or `AbortSignal.timeout` (n35, caught):
`URL.canParse`, `webview_android` 120, `webview_ios` 17 (*source*). The rest are other interfaces' methods of the same
name (iterator helpers, `Temporal`, WebGPU, …): grep finds none of them used. Everything else the product's files call is
at or below 119 / 26 (*derived*), among it `replaceChildren` (86 / 14), `flatMap` (69 / 12), `FinalizationRegistry`
(84 / 14.5, the HTJ2K glue), `BigInt` (67 / 14), private methods (84 / 15), `removeEntry` (109 / 15.2), CSS `:has()`
(105 / 15.4) and `@starting-style` (117 / 17.5, an entry animation only). The decoders' builds (emsdk 3.1.74,
`-msimd128`, `-fexceptions` as JavaScript exceptions) ask nothing past n4 (*theory* from the flags; the `.wasm` feature
sections not read).

## B2's cell (attacked second)

n2's I-net and I-app cells are "partly", cite both runner pages and VS, and mark the device's answer not known; §In
short and §6 item 11 carry the case; n34 is in §1 and §3. Closed as the finding asked. What item 11 asks of a device is
the step (§12's `?preset=on-demand`, the right arrow) but not what passes (m4).

## Closed

B1 (C1), B2 (C2: a, b, c), M1 (C3: n6, n7, §6 item 1), m1 (P2 now verbatim), m2 (C5), m3 (README), m4 (C4, sourced
from WebKit and Apple, WebAssembly left not known). Nothing outside the brief changed (*derived*: the diff's every
hunk is one of C1 to C5 or the line doc).

## Blockers

**B1. `URL.canParse` sets the floor at 120.** `client/viewer/list.js:90` (`dialPort`, called at `:106` each time the
series list loads, inside its `try`) and `client/viewer/dial-link.js:62` (`href`, under `dialOf` and `checkDial`, which
`viewer.js:8` imports, on a dialling link). On WebView 119 the list would show "error: URL.canParse is not a function"
and draw no series, and a dialling link would refuse (*theory* from the code and MDN, not run). §2's and §In short's 119,
§3's n35 row "from 119", the README's line and the owner's paragraph move to 120; n35 gains `URL.canParse` with its files.
iOS is unchanged (17).

## Minors (none moves a cell; the fix row takes them with B1)

* **m1.** n34's I-net cell says "lost and restored, then lost again (**M** §9, §13)", and n2's "loses the context, every
  round, again after a restore". `where-safari-holds-the-asks.md` §13: "Not read: whether the context was lost a second
  time". What was measured again after the restore is the ~15 s silence, not a second loss. Correct to "lost and
  restored, then stalled again; a second loss not read". "partly" stays.
* **m2.** Top-level `await` in `client/viewer/viewer.js` (`:49`, `:63`, `:64`, `:66`, `:110`) and `list.js:105` is not in n35. MDN 8.1.14
  (*source*): `webview_android` 89; `safari_ios` and `webview_ios` partial from 15 to 26.6, "Doesn't support multiple
  modules simultaneously importing a module containing a top-level await (see … bug 242740)", full from 27. The
  product's two such modules are entries, `viewer.js` (`index.html:126`) and `list.js` (`list.html:41`), each loaded once
  and imported by no other module (*derived*: grep; `modulepreload` and `list.js`'s low-priority `fetch` evaluate
  nothing), so the bug's condition is not met (*theory*, not run).
* **m3.** n34 leaves out the loss before the first paint: on `macos-15-intel` "Safari there loses its context before
  the first paint" (`safari-draws-the-release.md`), where the release's page shows a `TypeError`; fixed on
  `claude/painter-start-lost` `7145610c8` (PR 797) and `claude/painter-restored-limits` `ad5196b11`, neither in
  `claude/release-v0` at `2b7610d05`.
* **m4.** §6 item 11's device check names no pass: take §13's (each step's frame within 2 s; a ~15 s silence of the view
  worker fails), and say which engine answers what (Safari on the device answers WebKit on an Apple GPU; a WKWebView
  shell, VS's, answers I-app's own cell; that they agree is *theory*).
* **m5.** The owner's paragraph and `docs/app/README.md` state Lockdown Mode's WebGL off as fact; the page labels it
  *theory* (WebKit's main branch, no shipped iOS run). The README's "stalls about 15 s a step" is §13's "every second
  paint" (the page's own "every step or two").
* **m6.** `client/decode/wasm-glue.js:9` runs the decoders' glue through `new Function`, so the page needs a content
  policy that allows `'unsafe-eval'` (and WebAssembly's compile, `'wasm-unsafe-eval'` at least); not in §1. In every
  route that keeps the page the app sets that policy (Tauri and Capacitor by their config), so no cell moves (*theory*);
  an app route with a strict default policy must allow it.

## Verdict

Not ready to merge: one blocker. B1 is the same kind as the first review's B1, a floor that does not follow from every
built-in the product's files call (120, not 119; iOS unchanged); it rules no route out. B2's cells name the device's open
answer and are closed; what a device's check passes on is m4. Appended: APP-FEATURES-BY-ROUTE-FLOOR-FIX (B1, m1 to m6)
and its review.
