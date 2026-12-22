state: done
started: 2026-12-22 02:39 UTC
heartbeat: 2026-12-22 02:45 UTC
by: hUsGy6c6
outputs: findings: docs/queue/PHONE-DECODE-MEMORY-PROTOCOL-REVIEW/findings.md on claude/work-ledger; fix rows PHONE-DECODE-MEMORY-PROTOCOL-FIX, -FIX-REVIEW; PR 606 at f1177f383 reviewed, not merged

## Plan

Decides: whether PR 606 (claude/phone-decode-memory f1177f383, the page and cells E, M) is ready to merge or needs fix rows.
Read: the diff a684cfa5a..f1177f383 against its brief (queue-measure-2026-12-22 §PHONE-DECODE-MEMORY-PROTOCOL) and §Reviews.
Checks, simplest first: (1) the page pushed before any counted run (008750ca1 precedes the code; no rows exist yet);
(2) the page holds the decision, outcomes, predictions and refutations, C9's rule with frame sizes named, fixtures and limits;
(3) the driver measures what the page says (cells E, M, the rule in --read computed as written); (4) the claims rerun: tests, mutants
redone, the desktop dry run if this container can; (5) no arm below its best; nothing outside the brief changed; the simpler form.
Ends "ready to merge: branch, commit" or fix rows (-FIX, -FIX-REVIEW) appended to the queue file. Not merged.

## Resume

2026-12-22 02:44 UTC: findings pushed (docs/queue/PHONE-DECODE-MEMORY-PROTOCOL-REVIEW/findings.md: B1 PSS sums every app's sandboxed_process, M1 thermal pause absent, M2 six surviving mutants, m1-m3); dry-run tools building; next: dry run E,M --pairs 2, then fix rows appended to queue-measure-2026-12-22.md, ledger done --state done
2026-12-22 02:43 UTC: gate --quick cannot run here (no WASM client build; its toolchain not installed); tests 33 OK, comment budget OK; building the dry run's tools (ingest/tools.sh, client/transport/ts/build.sh) to rerun viewer_cells_dry.sh --cells E,M --pairs 2; then findings.md and done
2026-12-22 02:43 UTC: read page+driver at f1177f383; 33 tests pass; mutants redone (6 survive on M's rule, cores, the shell); findings drafting; next: gate --quick on f1177f383, findings.md in docs/queue/PHONE-DECODE-MEMORY-PROTOCOL-REVIEW/
2026-12-22 02:39 UTC: claimed. Next: the brief.

## Result

Blind review of PR 606 (`claude/phone-decode-memory` f1177f383): the page was pushed (008750ca1) before any counted run, its numbers recompute from their sources, C9's rule is read and coded as `docs/paths-inventory.md` proposes; one blocker, so fix rows appended (PHONE-DECODE-MEMORY-PROTOCOL-FIX, -FIX-REVIEW). Findings: `docs/queue/PHONE-DECODE-MEMORY-PROTOCOL-REVIEW/findings.md`.
B1: the phone's renderer memory sums every process named `sandboxed_process`, so other apps' WebView renderers too, not Chrome's alone as the page says; under memory pressure Android kills those first, biasing toward shared (theory).
M1: the page's battery pause (over 40 °C) is not in the driver. M2: six mutants of the new rule and read survive the 33 tests (the fill clause's bound among them); the code is right, the tests do not hold it. m1-m3: `--read` lacks Q1's refutation checks, the crossover's frame count, the achieved sampling interval.
Checks run: 33 tests OK, comment budget OK, 18 mutants redone. Not run here, named: `gate.sh --quick` (no WASM client build) and the desktop dry run (OpenJPH needs `meson`); no CI gate on this branch.
The sitting's decode and memory cells now wait on the fix's review (queue table updated). Not merged.

For the owner: the protocol is sound and pre-registered properly; before the phone runs it, the memory sampler must count only Chrome's own renderer processes, since it now also counts other apps' web views, which Android kills first when memory runs short and so could make shared frames look cheaper than they are. The fix is a one-line filter plus tests; nothing in the page's predictions or rule changes.
