**A page reopened after a deploy runs that deploy's code.** Not to merge: the owner chooses between this and `no-cache` on everything.

Today the page and the metadata are `no-cache`, but modules, workers and WASM carry no lifetime, so a browser keeps them fresh for a tenth of their age (RFC 9111 §4.2.2) and a reopened page can run the last build's code, or a mix (`docs/client/evidence/stale-client-code.md`).

What changes:

* `client/`: the product's scripts name their code relative to themselves (`viewer.js`'s imports, `head.js`'s transport and decoder paths, the downloader's default transport, the list's prefetch). Same URLs on every host as before.
* `deploy/nginx/client-key.sh`, run in the image's build: `/client/<key>/` (16 hex digits of a SHA-256 over the client's files) aliased to the code with `expires max`, and the page's `"/client/` rewritten to it (`sub_filter`, HTML only). The template includes that file where it exists; the dev server and the lab's hosts are unchanged.
* Tests: `deploy/nginx/client-key.test.mjs` (a deploy changes a worker's import over month-old files; the reopened page runs the new one; two mutants fail it), `check_equivalence.sh --local` (the page compared without its key; the keyed path's bytes, isolation and lifetime; another key 404), `web-files_test.sh` (no script names `/client/`).

Costs, *theory*: a warm open with nothing deployed asks for the page alone, as today (`no-cache` everywhere: about six round trips); after a deploy the whole client is fetched again (1.4 MiB uncompressed); a tab open across a deploy that loads code late gets 404. Not timed on the viewer: `lab/page-open/run.mjs`, cold and warm, `RTTS=40,80`, the policies interleaved. The image itself was not built here (no container runtime): its `nginx -V` is unchecked; `pkg-oss`'s Alpine build passes `--with-http_sub_module`.
