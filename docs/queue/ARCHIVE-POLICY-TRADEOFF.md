state: done
started: 2026-12-06 18:20 UTC
heartbeat: 2026-12-06 18:19 UTC
by: aqLLJVji
outputs: findings in this file; nothing built, no tag or branch created or deleted, nothing merged
## Resume
Done 2026-12-06 18:19 UTC. Nothing to resume. The policy is the owner's word (Amendment 1); this file gives the trade-off and a recommendation.
## Question
Amendment 1: removed work lives "in the history, and if it was something important, point in the documentation to the commit
where they existed", against the 2026-11-04 rule of an `archive/<name>` tag per dropped experiment. What each costs a reader
and the repository.
## Fixtures and their limits
`origin/main` at `ab2cc0fb0` (unshallowed, 7 999 commits); the remote's 40 tags and 530 branches listed 2026-12-06 18:25 UTC;
the GitHub API's commit-to-PR lookup. Scope: the 16 distinct `git show <commit>` pointers and the `archive/*` tag names cited
under `docs/` and `README.md` on `main` (a grep, so a pointer written in another form is not counted); other branches' docs not read.
Branch containment of the two unmerged tagged commits was not checked against all 530 branches.
## Sources (verbatim, git-scm.com, read 2026-12-06)
* git-gc, NOTES: "git gc tries very hard not to delete objects that are referenced anywhere in your repository. In particular,
  it will keep not only objects referenced by your current set of branches and tags, but also objects referenced by the index,
  remote-tracking branches, reflogs (...), and anything else in the refs/* namespace."
* git-gc, gc.pruneExpire: "When git gc is run, it will call prune --expire 2.weeks.ago".
* git-tag: "Annotated tags are meant for release while lightweight tags are meant for private or temporary object labels."
* Not verified at a source here: how GitHub's own collection treats a commit no ref reaches (GitHub keeps `refs/pull/<n>/head`
  for every PR, *theory*, from practice, not quoted).
## Measured (2026-12-06, the fixtures above)
1. **Commit pointers.** 16 distinct pointers in `main`'s docs: **14 reach from `main`** (a merged removal: safe by the gc rule
   above, forever, whatever is deleted). **2 do not**: `a330783` (`docs/adr/disk-access.md`, kept by six tags) and `aabc46a`
   (`docs/adr/client-window-depth.md`, kept **only** by one `archive/` tag, in no PR). Deleting that tag breaks the pointer
   after gc's grace (*derived* from the source above).
2. **Tags cited.** `archive/arms-2026-10-03` (20 citations), `transport-lab-2026-09` (8), `downloader-opts-2026-10-03` (5)
   and `42-video-containers`: their commits **are in `main`'s history**, so the tag adds a name, not safety.
   `archive/av1-keyparse` (3) and `n6-wasm-vs-ts-2026-09` (2): commits **not in `main`**, in no PR; the tag is what keeps them.
   `archive/variants-2026-10-03` is cited **5 times on `main` and does not exist** (a known rename, `docs/av1/queue.md` row 116,
   fixed on one branch, not on `main`): a broken pointer a tag name invited.
3. **Clutter.** 34 `archive/*` tags; 23 named after a second coding tool's branches, none cited on `main`. Short pointers:
   15 of 22 `git show` hashes are 7 characters; none ambiguous today in this clone (111 713 objects; git now prints 9).
## The trade-off (theory unless labelled)
| | history + commit pointer (Amendment 1) | `archive/<name>` tag per dropped thing |
| --- | --- | --- |
| merged then removed | safe for ever: `main` holds it (measured, item 1: 14 of 16) | adds a readable name only |
| never merged (a dropped branch) | **lost** once the branch is deleted and gc runs, unless a PR or another ref holds it | the tag keeps it (item 2) |
| reader | a hash: opaque, but cannot be renamed or mistyped into a name that never existed | a name says what it is; a renamed or never-pushed tag breaks quietly (item 2: 5 citations) |
| repository | nothing added | one global name each; 34 today, most cited nowhere |
| cost to delete later | none | each tag a decision (no deletion without a yes) |
## Recommendation
**Amendment 1's rule as the default, with one exception named**: removed work is merged first and removed by a merged commit,
and a document points to the removal's parent (`git show <commit>^:<path>`, full or 12-character hash). **A tag only where no
merge holds the commit** (a branch dropped unmerged whose work a document cites) or where a rollback point is wanted by name
(`view/page-last`, Amendment 2): there the tag is the only thing that keeps the pointer true. Three follow-ups, each the owner's
yes: (a) keep every tag a `main` doc cites (the two unmerged ones and `aabc46a`'s holder); (b) fix the 5 `variants` citations on
`main` to `arms`; (c) the 23 uncited tool-named tags: keep (cheap, harmless) or delete after checking no other branch cites them.
## Result
ARCHIVE-POLICY-TRADEOFF: done. On `main`, 14 of 16 commit pointers are safe through history alone; 2 survive only because tags
hold them, one by a single `archive/` tag. Four of six cited archive tags name commits already in `main`; two keep unmerged work
alive; one cited tag never existed. Recommendation: history and a commit pointer by default; a tag only for work never merged,
or a named rollback point. Fixtures: `main` at `ab2cc0fb0`, the remote's tags, grep-found pointers only.

For the owner, in plain words: git never forgets a commit that some named thing (a branch or a tag) still reaches. Anything
merged into `main` and later removed is reached by `main` itself, so pointing at its commit is enough and a tag adds only a
label; that covers 14 of the 16 pointers in our docs. The danger is work that never merged: when its branch is deleted, nothing
reaches it, and git discards it after about two weeks. Two pointers in our docs live only because a tag holds them. So your rule
works, with one exception: before deleting an unmerged branch that a document cites, either merge it or tag it. And names can
lie: one tag is cited five times in `main` but was never created, while a hash cannot point to something that does not exist.
