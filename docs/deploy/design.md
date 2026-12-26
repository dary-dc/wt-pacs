# The deploy's design

How a commit becomes the running demo. How to run it, every step and check: [`../../deploy/README.md`](../../deploy/README.md);
the lab host's runner it grew from: [`../design/lab-host.md`](../design/lab-host.md). The reasons: [`evidence/`](evidence/),
one file per question; the work in flight: [`../lines/release.md`](../lines/release.md). Rewritten in place, never appended to.
No `design.html` yet: the picture would only repeat the diagram below.

## What it is

```
push to claude/release-v0 ──► image.yml: build amd64 + arm64, server tests, one tag per commit ──► ghcr.io <commit>
push to main (a PR merge) ──► main-images.yml: the release commit with main's tree lends its images ──► ghcr.io <main commit>
deploy request {commit} ──► host's agent ──► deploy.sh <commit>: on a release branch? pull <commit>'s images, start, check, else roll back
```

| part | owns |
| --- | --- |
| `.github/workflows/image.yml` | the images, built once per release commit, named by it |
| `.github/workflows/main-images.yml`, `deploy/name-main-images.sh` | `main`'s commit's images: the release commit's with the same tree, named again, never rebuilt |
| `deploy/deploy.sh` | which commit runs: refuses one outside `claude/release-v0` or `main`, or without images (exit 3) |
| the ruleset `main` | who moves `main` |

## Rules

* What runs is named by a commit, and its images are the ones CI built for that commit's tree.
* The host never builds.

## Decided

* **`main` takes the release's images by name, option (b)** (2026-12-24, the owner: "`main` should move by a pull request,
  not by a push"; built to the reviewed design): [evidence §8](evidence/main-by-pr.md). A `main` with a change of its own is refused:
  `main` is merged into the release before each release PR (§6 (ii)). The ruleset's change is the owner's.

* **The server's container keeps a CPU quota, 2 cores by default, raised per host where more readers fill at once**
  (2026-12-26, the evidence's verdict, theory on measured costs, not run under the quota, the owner's to overturn; the cap is the owner's ask of 2026-12-15): below 2
  cores of demand it changes nothing; 2 cores hold about 7–10 fills at once at 103 Mbit/s on the default transport
  ([evidence](evidence/cpu-quota.md) §4, §5).

The deploy's earlier choices are in `deploy/README.md` and `lab-host.md`.

## Open

**Whether the ruleset change works as §4 of the evidence reads it** ([evidence](evidence/main-by-pr.md) §4, §8): a PR
merges with 0 approvals, the image checks on its head count as required, only the merge commit is offered, a laptop push
is refused; theory, the docs quoted there do not say all of it. Decides it: one probe on a throwaway branch, the owner's
(it changes a ruleset). Option (b) itself is built and shown on a throwaway registry (2026-12-24).
