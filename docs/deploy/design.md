# The deploy's design

How a commit becomes the running demo. How to run it, every step and check: [`../../deploy/README.md`](../../deploy/README.md);
the lab host's runner it grew from: [`../design/lab-host.md`](../design/lab-host.md). The reasons: [`evidence/`](evidence/),
one file per question; the work in flight: [`../lines/release.md`](../lines/release.md). Rewritten in place, never appended to.
No `design.html` yet: nothing here is built, and the picture would only repeat the diagram below.

## What it is

```
push to claude/release-v0 ──► image.yml: build amd64 + arm64, server tests, one tag per commit ──► ghcr.io <commit>
deploy request {commit} ──► host's agent ──► deploy.sh <commit>: on a release branch? pull <commit>'s images, start, check, else roll back
```

| part | owns |
| --- | --- |
| `.github/workflows/image.yml` | the images, built once per release commit, named by it |
| `deploy/deploy.sh` | which commit runs: refuses one outside `claude/release-v0` or `main`, or without images (exit 3) |
| the ruleset `main` | who moves `main` |

## Rules

* What runs is named by a commit, and its images are the ones CI built for that commit's tree.
* The host never builds.

## Decided

Nothing new here yet; the deploy's earlier choices are in `deploy/README.md` and `lab-host.md`.

## Open

**How the release reaches `main` by a reviewed PR and the deploy runs `main`'s commit**
([evidence](evidence/main-by-pr.md), 2026-12-21; a design, nothing built, the owner's to decide). Every GitHub merge
method makes a new commit on `main` (**source**), which has no images; today `main` is fast-forwarded past the ruleset's
*Restrict updates*, as a bypass. Options: (a) build images on `main` too, ~5.7 min more and not the bytes the release ran;
**(b) copy the release commit's images to `main`'s commit when the trees are equal, recommended**; (c) `deploy.sh` finds
the release commit by tree; (d) the fast-forward kept, ruled out by the goal; (e) a merge queue, ruled out (needs an
organization). Each needs the ruleset changed to *require a pull request* and the merge-commit method (a squash or rebase leaves
`main` off the release's history, so the next release's PR conflicts: **shown**). What decides it: how often `main`
takes a change of its own, today often (four PRs in the release's last week), so (b) with `main` merged into the
release before each release PR; a probe of the new ruleset on a throwaway branch comes first.
