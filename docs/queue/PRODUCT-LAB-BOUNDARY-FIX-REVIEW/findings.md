# PRODUCT-LAB-BOUNDARY-FIX-REVIEW: findings

Reviewed: `claude/product-lab-boundary` `b32a2cc05` (draft PR 598) against `e4c90544a`, the fix of
PRODUCT-LAB-BOUNDARY-REVIEW ([findings](../PRODUCT-LAB-BOUNDARY-REVIEW/findings.md)). 2026-12-22 02:58-03:20 UTC, by a
session that wrote neither the section nor its fix. Not merged (the row's line).

**Verdict: no blocker.** Every finding is closed; nothing outside the brief changed; two minors, neither blocks.

## What changed

`git diff --stat e4c90544a b32a2cc05`: `docs/paths-inventory.md` (+31 −24, §Product and lab only) and `docs/lines/release.md`
(the line doc, procedure step 7). No code, no gate, no workflow.

## Each finding, re-checked in git (measured, full history: 8 851 commits to `e4c90544a`)

* **M1 closed.** `d8c177f07` (2026-12-09 03:42) edits `lab/server-telemetry/src/path.rs` (adds
  `pub fn sample(&mut self, stats: &wtransport::quinn::ConnectionStats, closed: bool)`) and `server/src/transport/server.rs`
  in one commit; `git merge-base --is-ancestor` finds it in both parents of `a7a6e2d02`; `9d1c98fe4`/`29ed6b663` add
  `sample(&mut self, path: &wtransport::quinn::PathStats, remote: …)`. B1's against now says the clash would have happened
  at the new path too.
* **B1 decided**: "(the owner, 2026-12-22: the server's telemetry is product code, not an experiment; in flight on
  `claude/telemetry-into-product`)", matching the queue file's "*Decided by the owner, 2026-12-22:* the server's telemetry
  is product code, not an experiment"; the branch exists on origin.
* **M2 closed.** The search as printed in the section, rerun at `e4c90544a`, hits `deploy/agent.py:14` (`… / "lab" / "host"`).
  Mutants of that line, run through the same pattern: `os.path.join(ROOT, 'lab', 'host')`, `f"{ROOT}/lab/host"`,
  `ROOT / "lab/host"`, `"../lab/host"` caught; `"la" + "b"`, `os.environ[…]`, `ROOT / LAB / "host"` missed, each in the
  section's stated "cannot hold" list. The brief's condition (catch B13's import, or say it cannot) is met.
* **m1 closed** (`2a36c526e` edits `arms/ring-no-coop.patch`, 22 lines; `3828400d4` renames the patch, 12 lines; the "1 156
  commits" gone). **m2 closed** (14 patches in `lab/`, 8 in the four named directories, `wrapper.patch` targets
  `client/decode/wasm/openjph/htj2k_decoder.cpp`). **m3 closed** (adr line 899, *Next round for the readers* item 4,
  "the port is a proposal"; line 1932 under §13, "**B1 goes to the owner as a proposal**"; noise-point 924 "σ_min waits for
  phase 2's window"). **m4 closed** in B15 (`lab/disk-access-bench/*_ab.py` read the banner: three files).
* **n1** `with_index` dropped from B5; **n2** 6 `cfg` sites (`main.rs` 2, `tuning.rs` 4); **n3** 120/69 and 99/63 with
  the method (`git grep -l` at `e4c90544a`): all reproduce.

## Minors

**m1 — the printed command does not give the printed count.** The section says "Markdown and comment lines left out" and
prints a `git grep` that drops only Markdown: run as printed it names 58 files (223 lines), not 41; 41 comes after a
comment-line filter the section does not give (the fix's `grep.txt` header says "comment lines dropped"). Fix: print the
filter, or quote 58 for the command as written.

**m2 — a dotted module path is neither caught nor named.** `from lab.host.runner import COMMIT` or
`importlib.import_module("lab.host.runner")` (a Python namespace import from the repository root) passes the pattern, and
the "cannot hold" list names variables, the environment, split strings and `..` walks but not this. None exists today
(`git grep -E "(from|import) +lab\."` outside `lab/` and `docs/`: no hit). Fix: add `\blab\.` for Python files, or one
clause in the list.

## Checks

`scripts/check_links.py` on `b32a2cc05`: 0 unresolved. `scripts/comment_budget.sh`: exit 0. `scripts/gate.sh --quick
--no-browser`: stops at its prerequisites in this container (`client/transport/wasm/pkg/transport_wasm_bg.wasm` not
built), as it did for the fix; the change is documents only ([gate.log](gate.log)).

## Fixtures and limits

No fixture; nothing timed. One tree, text search and git history; the mutants are single lines run through the printed
pattern, not edits to the repository. The simpler form: none found; the regex is the shortest that holds B13's line.

ready to merge: `claude/product-lab-boundary`, `b32a2cc05` (after the owner reads it; this row does not merge).
