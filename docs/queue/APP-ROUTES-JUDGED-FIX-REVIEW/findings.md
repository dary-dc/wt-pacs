# APP-ROUTES-JUDGED-FIX-REVIEW: findings

2026-12-24, blind (this session wrote none of the work). Read: `claude/app-options` `3c34c7426` (PR 707, draft, base
`claude/app-frameworks`) against `05d449dd9` and `docs/queue/APP-ROUTES-JUDGED-REVIEW/findings.md`. Not merged, no run
beyond the checks named.

## Blockers

None. B1–B3 closed:

* **B1** `routes-compared.md` §1 has the column "copies and threads, socket to screen; what bounds decode", one cell a
  row, each citing *WA*'s section and label. Read against *WA* §5.1–5.11 at the branch (unchanged by the fix): K-a 4–6,
  K-b 4–5 / iOS 3–4 with the main-thread hop, K-c1 3–4, K-c2's per-API copies, K-d one copy, N-rn 0–1 and nine, N-fl
  0–1 and ten, N-co six or seven, N-ma and N-ru 0–1: all *WA*'s own; no new count.
* **B2** Recomputed from `docs/server/evidence/load-by-transport.md` §7 at `a5e352555` (*CPU with the kernel's work*,
  ranges over N = 1 and 16): process only WT 5.4–25.9, NQ 5.8–14.6, WT-bound 1.8–6.8, NQ-bound 3.4–13.1; process + core
  0's softirq WT 1.4–9.3, NQ 1.1–5.9, WT-bound 0.65–2.9, NQ-bound 0.95–5.1: every figure in §3, answer 3, README and
  PR 707's body matches. Memory and sent-a-byte cells against the main grid match. No "6–13 ×" left anywhere.
* **B3** No queue-row name in the page, README or the line doc (the brief's grep matches only BSD-3, LGPL-2, MPL-2);
  checked also against every row name of the measure queue file.

Minors m1–m6: m1 `lines.sh 8d8f81d40` rerun here, output identical to `lines.txt`; its parts sum to 5 829; 3 085 with
tests and 2 256 without reproduced; WA's 963 → 1 111 (+148) and 950 → 792 (−158) at `67bb35c3d` reproduced. m2 195 in
§2; m3 answers 5 and 7 name `uniffi-bindgen-react-native`; m4 "both patched in-tree"; m5 `osv-ours.json`'s pins equal
`Cargo.lock` at `8d8f81d40`, none open at ours, and OSV by version requeried here for quinn-proto 0.11.19, rustls
0.23.46, tokio 1.53.3: `{}` each; m6 each answer two lines.

Nothing else changed: the diff touches only the page, its raw-row folder (`lines.sh`, `lines.txt`, `osv-ours.json`,
`packages.py --ours`), README's one paragraph and `docs/lines/app.md`; the page's other hunks are §10 and the row-name
replacements.

## Minors (none blocks)

* n1: the four pages put in place of row names are linked at branch tips (`blob/claude/app-trial-paint-under-page/...`
  and three more) whose branch names spell the same row names in lower case; each page exists there today. A link
  pinned at a commit, like §3's to `a5e352555`, would neither move nor carry the name.
* n2: the owner's paragraph says QUIC costs "more in every case"; true of the unbounded arms, but with the bounded
  sender the other bound reaches 0.65 (WT) and 0.95 (NQ), parity or under; §3 says it, the paragraph does not.

## Checks run

Merged in a scratch tree onto `claude/app-frameworks` (`--no-ff`, no conflict): every line doc within 12 288 bytes
(`docs/lines/app.md` 2 961), comment budget ok, links 3 unresolved, the same 3 as on the base. The rest of the gate not
run here (no WASM build in this container). Fixtures: the repository at the commits named, OSV's state 2026-12-24.

Ready to merge: claude/app-options, 3c34c7426.
