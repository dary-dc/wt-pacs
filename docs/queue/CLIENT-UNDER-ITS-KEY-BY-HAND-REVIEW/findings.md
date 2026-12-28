# CLIENT-UNDER-ITS-KEY-BY-HAND-REVIEW: findings (2026-12-28)

Reviewed: PR 1075, `claude/client-under-its-key` at `cc2adae14a`, the row's change `ca31055f5b..cc2adae14a` (`deploy/BY-HAND.md`,
`deploy/README.md`, `docs/design/deploy-from-zero/server-alone.md` §The client under its build key, `docs/lines/client.md`). Blind: this
session wrote none of it.

## The proof's own cells, rerun (*measured*)

Workflow `by-hand-keyed.yml` as on `claude/client-under-its-key-by-hand` at `bf72479b04`, only its trigger renamed, on the scratch branch
`claude/client-under-its-key-by-hand-review` (not for merging). Four arms, one commit and one push each, in the order
`random.Random(20261228).shuffle` gave; they ran side by side on separate runners.

| arm | commit | run | from `8d8f81d40` | from `f893d7743` |
|---|---|---|---|---|
| mutant-render (render's keyed `sed` removed; redone) | `ae8d35a231` | 52214649748 | red: update's check, keyed `viewer.js` 404 | the same |
| fault (`BY-HAND.md`, `README.md` at `ca31055f5b`) | `a4d0e55c99` | 52214664855 | viewer "no result in 300 s" after the update and the update again; 3/3 exact after the way back | the same |
| fix (`BY-HAND.md`, `README.md` at `bf72479b04`, the same code as `cc2adae14a`) | `c005bf7aba` | 52214710411 | green: viewer 3/3 exact after the update, the way back, the update again, then WT and WS; 4.2, 4.4 s stop to healthy | the same |
| mutant-page (`page`'s `keep-client.sh` run removed; new) | `c919a9b330` | 52214755724 | red: update's check, keyed `viewer.js` 404 | the same |

Raw rows: `run-*/from-*.txt` here (grepped from the job logs). The fault arm's update check passes (the old check fetches no keyed
code), so the fault shows only in the viewer, as the row found; the fix's check now catches it before the viewer does.

## Read

* `render`'s third `sed` matches the template's `alias /srv/wt-pacs/kept/$1/$2;` exactly; `page` runs the image's own `keep-client.sh`
  before the image is removed; `check` reads the key through the live link; step 6's undo removes the folder. Nothing outside the brief
  changed. The earlier runs 52201586064, 52201725811, 52204391318 read: conclusions and findings as the evidence says.
* Simpler forms looked for: an alias straight to the live page's `client/` drops the last build a tab may still be on (README's rule);
  a `kept/` per page folder loses it at the way back. None simpler keeps both builds.
* Merged onto `claude/release-v0` (`8f4e57e668`) in a scratch tree, `e621c675d2`: no conflict, line docs within 12 288 bytes, comment
  budget ok. Local `scripts/gate.sh` not run (no wasm-pack here). CI on `cc2adae14a`: gate (product, lab, native), parts, deploy green.

## Minors (no fix row; for the row that gathers minors)

* **m1** (*read*, not run) `back`'s `touch "/srv/wt-pacs-kept/<key>"` creates an empty file when that folder is absent (a host whose keyed
  page was laid out before this change); `keep-client.sh`'s `mv` would later fail on it. `touch -c` does the same without creating it.
  No such host can exist while PR 1075 is unmerged.
* **m2** (*read*) the evidence's "4.2 to 4.4 s from `docker stop` to `healthy` at each update" is run 52201725811's; run 52201586064
  gave 4.2 to 4.6 s.
* Not run, as the row says: a keyed-to-keyed update and the way back's touch.
