# One name each: the transport file, the client's module, `levels`, `decode`

*Proposed 2026-12-22, nothing built* (CLAUDE.md: a structural rename is proposed first). From the surface census
(`claude/surface-census:docs/surface-census.md` §Merges, PR 677; its `client.md` C8, C12, M2, M3; its `page.md` M7).
Everything below is **read** from `claude/release-v0` at `524e57ed0`; counts are `git grep` over `client/`, `lab/` and
`scripts/` with the pattern named, recorded rows (`*.json`, `*.jsonl`, `*.txt`) left out, so each is to within a few
lines. Nothing was run. Visible to a deployment means: the served file's name and path, its keys (`wt_url`,
`ws_url`, `cert_sha256`, `client`, written by `deploy/server-start.sh:32`), a URL parameter, or a key of
`DownloaderClient.connect`'s documented start (`client/README.md` §"`PRODUCT_KEYS`", `docs/design/api-v0.md` §5).
No item below changes the file's name, path or keys.

## 1. *transport* is the transport file's URL and its contents

**Today.** The transport file's URL is keyed `transport` in `globalThis.viewerSeries` (`client/viewer/head.js:9-10`,
read at `head.js:30`, `viewer.js:278,310`), in `pairOf` (`pair.js:17`) and `deliveryOf` (`pair.js:50`), read at
`viewer.js:311,316,323,333`; the same key then holds the file's **contents**: `delivered` returns the fetched JSON as
`transport` and the URL as `transportFile` (`viewer.js:316,323`), and `pairFetched` overwrites the URL with the JSON
(`viewer.js:339`), which is why `connectExact` spells the URL again (`viewer.js:363`). The downloader's start already
calls the URL `transportFile` (`consumer.js:16`, the glossary's *transport file*).

**Spellings of the URL** `/wt/…/dev-transport.json` in the page: five, not the census' four: `head.js:9` and `:10` (the
host's own series and a named one), `pair.js:17`, `pair.js:50`, `viewer.js:363`; and a sixth, `list.js:106`, the series
list reading the host's own.

**Proposed.** The URL is `transportFile` everywhere, the contents `transport` (as `viewer.js:76` already reads
`delivery.transport`). `pair.js` gets one `seriesAt(id)` → `{ id, metadata, transportFile }` for its lines 17 and 50;
`pairFetched` adds the contents beside the URL instead of over it, and `viewer.js:363` reads `pair.transportFile`.

* **Touches** about 14 lines in 4 files: `head.js` (3), `pair.js` (2, +1 for `seriesAt`), `viewer.js` (8),
  `pair.test.mjs` (2). No lab script reads these keys; no doc names them.
* **Spellings left**: `head.js` (2), `pair.js` (1), `list.js` (1). `head.js` is a classic script that starts the
  transport file's fetch before any module runs (`index.html:26`, `head.js:30`); it cannot import `pair.js`, and making
  it a module defers it. *Theory, not measured:* that moves the fetch behind the page's parse. The census' "4 → 1"
  needs that change, so it is not proposed.
* **Deployment:** nothing visible.

## 2. *transport* is also the client's module

**Today.** The downloader's start key `transport` is the URL of the module exporting `TransportSession`
(`consumer.js:15`, read at `downloader.js:834`), set from `headTransport.module` (`viewer.js:293,362`). The glossary's
word for that module's owner is **client** (`ts`, `ws`, `wasm`: an implementation of the transport).

**Options.** (a) Rename the key `clientModule`. (b) Leave it.

* **(a) touches** about 45 lines in 19 files: the key in `consumer.js`, `downloader.js`, `viewer.js` (2), 14 lines of
  `downloader.test.mjs` and one of `window.test.mjs`, the contract rigs (`dispatch-rig.ts` 4, `downloader-rig.ts`,
  `ask-during-fill.html`, `fake-session.ts`'s comment), `crafted.mjs`'s `opts.transport` refusal and
  `viewer-names.test.mjs`'s note, and eight lab files (`harness/shell.js`, `harness/index.html`,
  `loopback-relay/page.js`, `page-open/downloader.html`, `proposals/r3_arm.test.mjs`,
  `av1/delivery/total-time/run.mjs`, `top-first/run.mjs`, `page-open/boot.mjs`), the last of which matches
  `downloader.js:834`'s source text (`boot.mjs:19,27,34`) and throws when it changes. Docs: `client/README.md:610`, `ARCHITECTURE.md:1889`, `design/api-v0.md:111`, `merge-readiness.md:741`.
* **Deployment:** none on the host. It is a key of the documented start, so an embedding application that sets it
  would have to follow; none outside this repository is known.
* With item 1 done, `transport` in `viewer.js` means the file's contents and, in two lines, this key beside
  `headTransport.module`, which already says *module*.

## 3. `levels` reaches the decoder apart from `groupLength`

**Today.** `startOf` puts a level series' layout in the start twice: `levels` for the downloader (`viewer.js:298`, read
`downloader.js:265-278,333`) and inside `decoder` (`viewer.js:288`, read `htj2k.js:40`). Its sibling `groupLength`
reaches the codec module as its own field of the decoder's `init` (`downloader.js:768` → `decoder.js:22`).

**Proposed.** `levels` once: `downloader.js:768` adds `levels: cfg.levels` beside `groupLength`, `decoder.js:22` passes
it on the same way, `viewer.js:288` stops adding it to `decoder`.

* **Touches** 3 lines in 3 files, net 0. `client/decode/level.test.mjs:13` calls `htj2k.init` with `levels` directly
  and is unchanged; no lab file or doc puts `levels` inside `decoder`.
* **One behaviour change, lab only:** a `?opts` that replaces `decoder` on a level series today loses `levels`
  (`viewer.js:285-286`); after it, the levels still arrive.
* **Deployment:** nothing visible.

## 4. `decode` is a count in the view's start and a yes-or-no in the downloader's

**Today.** The data usage preset's **D** (glossary: frames of the want order decoded and held, at most the memory
window) is `decode` in `presets.js:8-11`, `viewer.js:102,113,211,259,455`, `view.js:34,54`, `view-worker.js:51,53` and
the controller (`controller.js:69,149,157-158`). The downloader's lab key `decode: false` means "deliver coded"
(`consumer.js:33`, `downloader.js:306,403,802,813`). The controller turns D into each want's `decodeFirst`
(`controller.js:300,316`), which is a different number (D cut to the memory window and to whole groups), so D cannot
take that name.

**Options.** (a) D becomes `heldFrames` (the glossary's *decoded and held*), the view's side only; bare `held` is taken: `wantOrder`'s set of held groups (`controller.js:35`), beside `#heldGroups` (`:104`). (b) The downloader's key
becomes `coded: true`. (c) Leave both.

* **(a) touches** about 45 lines in 14 files: `presets.js` (4 and its comment), `viewer.js` (5), `view.js` (2),
  `view-worker.js` (2), `controller.js` (8, the private `#decode` and `#parts().decode` may stay), tests
  (`controller.test.mjs` 9, `view.test.mjs` 4, `window.test.mjs` 2, three others 1 each), and `lab/view-dk`'s
  `dk-exact.mjs` (5) and `order-compare.mjs` (2); `viewer.js:259` hands `decode` to the lab's hooks, which read it
  under that name. The glossary's *data usage preset* gains "(`heldFrames`)" after **D**.
* **(b) touches** about 60 lines in 15 files, 26 of them in `client/contract/dispatch-rig.ts`, and seven lab files
  including the device kit's `lab/devices/visit.js`, which is changed only to maintain it.
* **Deployment:** neither. `decode: false` is a lab key the deployed host refuses (`consumer.js:31`), and D is set by
  `?preset=`, whose names stay.

## The smallest set worth doing

**Items 1 and 3: about 17 lines in 6 files, no lab script, no doc, nothing a deployment sees.** Item 1 ends the one
confusion that already cost a line (the URL rebuilt at `viewer.js:363` because the key was overwritten); item 3 is
three lines with one source for `levels`.

Item 4 (a) is next if a reader is to find D by one name across the preset and the view (about 45 lines, two lab
files). Item 2 is left: about 45 lines in 19 files, a lab script that matches the downloader's source text, and a key
of the documented start, for a word that item 1 already leaves meaning one thing in the page and that sits beside
`.module` where it is set.

**For the owner, in plain words.** The page uses one word, *transport*, both for where the server's address file lives
and for the file's contents, and once even overwrites one with the other, which is why the address is typed out a
fifth time. Giving the address one name and fixing that overwrite is about 17 lines and changes nothing anyone outside
the code sees; moving one setting (`levels`) so it travels the way its sibling does is three of those lines. Renaming
the other two (the module key and the word *decode*) costs two to three times as much, reaches lab scripts and tests,
and is a readability gain only; I would do the first two now, the *decode* one if you want it, and leave the module
key.
