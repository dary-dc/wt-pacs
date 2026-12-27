# CLIENT-UNDER-ITS-KEY-REVIEW, 2026-12-27

Blind review of PR 1075, `claude/client-under-its-key` at `e585a3bea5` (based on `claude/release-v0` at `2c2fc1849e`, its tip
today: no merge needed). This session wrote none of the work.

## Fixtures and limits

`deploy/nginx/client-key.test.mjs` as committed, run in this container: nginx 1.24.0 from Ubuntu noble's
`nginx_1.24.0-2ubuntu7.23` and `nginx-common` packages, unpacked with `dpkg-deb -x` into the scratchpad (`NGINX_ROOT`), not
installed; Playwright's headless Chromium; loopback; one persistent profile per run. Two environment gaps, neither in the
branch:

* The worktree must sit where nginx's `nobody` workers can read `fixtures/` (a worktree under a `0700` directory gives
  `/series/metadata` 403 and no worker mark). Run from the repository's own checkout, detached at `e585a3bea5`.
* `client/transport/ts/dist/ws-session.js` is not committed and is not built here (no `node_modules`; nothing installed):
  without it the WebSocket fallback answers 404, and a 404 is not kept, so the third visit asks for it again. For the
  runs a copy of `dist/session.js` stood at that path, untracked, removed after. The claim is about headers, not that
  file's content. CI builds it and passed the test there.

The image's nginx 1.29 (Alpine) was not run here (no container runtime); CI's deploy job did, on the image.

## Claims rerun

| run | first visit | open tab over deploy 2 | second visit | third visit | open tab over deploy 3 | build 1's key | exit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| keyed (as committed) | page 1, module 1, worker 1 | strip 200, dav1d 200, ran 1 | page 2, module 2, worker 2 | no code asked | 200, 200, ran 2 | 404 | 0 |
| `--unkeyed` (today's headers) | 1, 1, 1 | 200, 200, **ran 2** | **page 2, module 1, worker 1** | same mix, no code asked | ran 3 | 404 | 1 |

The mix the brief asks the mutant to show is there: page 2 over module 1 and worker 1.

## Mutants redone (one edit each, restored after)

| mutant | fails at | exit |
| --- | --- | --- |
| `expires max;` removed from the keyed location | the third visit asks for code again | 1 |
| `keep-client.sh` keeps one build (`tail -n +2`) | the open tab: build 1's late code 404 | 1 |
| `client-key.sh` writes a fixed key | the second visit runs page 2 over module 1, worker 1 | 1 |
| `viewer.js`'s strip import made absolute (`/client/viewer/strip.js`) | **passes** the browser test; `deploy/web-files_test.sh` refuses it ("these scripts name /client/ ...: client/viewer/viewer.js") | 0 / 1 |

Raw output: `run-keyed.txt`, `run-unkeyed.txt`, `m-*.txt` beside this file.

## Read

* CI on `e585a3bea5`: gate (product, lab, native), parts and deploy green (run 52168538474). Product job: the
  equivalence check "the code under its key" and `client-key: a deploy's code runs whole ...` printed. Deploy job, on the
  image: `/client/<key>/viewer/viewer.js` and `openjph.wasm` 200 with the same isolation headers, content type and bytes as
  unkeyed, `max-age=315360000`; another key 404.
* The keyed `location ~` is a regex location beside the plain prefix `location /client/` (not `^~`), so it is matched
  first; `alias` uses its captures as nginx requires; the server-level `add_header`s still reach it (`expires` is not an
  `add_header`), as the deploy job's headers show.
* `client-key.sh` runs in the image's last `RUN`, after every `COPY` into `/srv/wt-pacs/client`. `keep-client.sh` copies
  through `.new` (not listed by `ls`), touches the current key and keeps the two newest; a rollback to a kept key makes it
  newest. The web container runs as root, so the volume is writable.
* Every served page naming `/client/` is one of the two rewritten (`web-files.sh`'s output holds only `index.html` and
  `list.html`); the committed `dist/session.js` names no `/client/`; the remaining late-load sites (`decoder.js`'s
  `import("./av1.js")`, `view-worker.js`'s `./clock.js`, `controller.js`'s `../decode/wasm-glue.js`, the downloader's
  `new URL(..., import.meta.url)`) are relative.
* Measurement: protocol `a0a6c7423` / `2312a40fa0` (20:08, 20:09) before the harness `7f457117b` (20:22) and the rows
  (20:26). 84 rows = 5 rounds × 2 RTTs × 3 policies × 3 opens − 2 void cells × 3. Medians recomputed from
  `header-policy.jsonl`: requests and bytes as the table; first pictures as the table but for n = 4 cells, where the
  harness takes the upper middle (key warm 40 ms 132 vs 130, key cold 40 ms 451 vs 450.5). The quoted ratios hold:
  cold bytes 206 320 / 204 003 = 1.01×; after a deploy 206 008 B, +2.95 RTT at 40 ms and +2.9 at 80 ms; `no-cache` warm
  +5.8 / +5.9 RTT.
* Nothing outside the brief changed (code in `client/` is the relative names only; `deploy/`, the gate's step, the lab's
  preload reading, the harness, docs). Comment budget ok; `docs/lines/client.md` 12 234 B, under 12 288.
* Simpler form: PR 502's serve-time `sub_filter` needs nginx's sub module in the slim image (the row's plan, not checked here); loading late code at the start
  costs every cold open 98–337 KB (derived in the evidence). Keeping the last build is the least that covers eviction.
  None simpler found.

## Minors (for the gathering row; no fix row)

* **m1.** The open-tab half of the test loads its late code by URLs it resolves itself (relative to the page's module),
  not through the product's own load sites; a product script naming `/client/` absolutely passes it (mutant 4). The
  guard for that case is `web-files_test.sh`'s grep, which did refuse it. The evidence's "Tested" paragraph could say
  that the two checks together carry the claim.
* **m2.** `header-policy.mjs`'s median is the upper middle for even n; the table's n = 4 first pictures are up to 2 ms
  off the conventional median. No conclusion moves.

## Verdict

No blocker. ready to merge: claude/client-under-its-key, e585a3bea5
