# LINKS-LEANEST-FIRST-FIX-2-REVIEW: findings

Blind review, 2026-12-27, of `claude/links-leanest-first` `acd58ce3c6..c523860f46` (draft PR 1067 into
`claude/app-docs-gather` at `90916d34fe`), against `docs/queue/LINKS-LEANEST-FIRST-FIX-REVIEW/findings.md` B1, B2 and
m1 and the fix's brief. Text only: read and recomputed from `page-kept-whole.md` §1's table (*measured*, one S23,
loopback, two rounds); nothing built or run. The reviewer wrote none of the work.

## Checks

* **Changed:** two files. `page-kept-whole.md`: §1's bullet *Where the loopback is lower*, §1's *Recommendation*, and
  three paragraphs of §In plain words (the leads, *the app away and back*, the closing one); `docs/lines/app.md` one
  line. Nothing else of the pages changed; §2 to §8 untouched. Author and committer `dary-dc`.
* **B1: closed.** The return paragraph now says the recommended form has no inside socket to reopen on the iPhone, only
  the re-dial to the server (§1's "iOS at a return" row: "no socket of ours to reopen; only the network's own re-dial"),
  and that only the fallback's socket is reopened; the old sentence and its ~30 lines are quoted and said to be the
  fallback's; no new line count. "Nothing here ran on a real phone" corrected in place: the S23 ran the links 12-26
  (§1), the return ran only on the emulator (§8's cell), on no phone; the old words quoted.
* **B2: closed.** Every figure is a cell of §1's table: UI thread 0.069 against 0.797 (off), 0.089 against 0.98 (on);
  peak PSS 254.5 against 266.25 (off), 329.45 against 369.95 (on); renderer main 0.569 against 0.648 (off). The
  renderer decode on is rightly left out (`ws` 1.247, `journal` 1.192). `ws` is also the lowest of the four link arms
  on each of these, so "the leaner" holds against the port and `shared` too. The Recommendation is unchanged.
* **m1: closed.** "that connection stalled in three of its four counted visits, so both ratios carry its stalls" is
  §1's *The reference stalled* bullet.
* *Done when*: no section outside §2 to §7 gives the socket as either system's design (`grep` of the page's head note,
  §The decision, §1 and §In plain words; §8's sockets are the loopback's form by the head note). The plain words'
  link figures are §1's cells (0.367, 0.771 × `wt`; 0.45, 0.79 × `ws` from §1's first bullet).
* **Merge onto `90916d34fe`:** the base is an ancestor of the branch, so the merge is the branch: line docs within
  12 288 bytes (`docs/lines/app.md` 12 286), `check_links.py` 3 unresolved (the base's 3), comment budget ok. Full gate
  not run (documents only); CI did not run on this commit.

## Blockers

None.

## Minors (for the gathering row)

* **m1.** The plain words' "there is no socket of ours inside the iPhone to open again" says the recommended form, not
  the lab's build: §1's table (the Rust part row) says the iOS scheme still reads the loopback relay behind it, the
  in-process call not built; and the QUIC session's own UDP socket may be reclaimed too (§8: one endpoint per page
  session). One clause: "of the link", and that the in-process call is not built.
* **m2.** The closing paragraph no longer names the next step on a phone (the old "25-minute kit" sentence is only in
  the quoted correction): the return on a phone stays owed, unnamed there.

ready to merge: claude/links-leanest-first, c523860f46
