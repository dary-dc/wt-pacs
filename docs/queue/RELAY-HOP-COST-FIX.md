state: done
started: 2026-12-22 02:07 UTC
heartbeat: 2026-12-22 02:32 UTC
by: HyKcZMsE
outputs: claude/relay-hop-cost, d487a748b, PR 611

## Resume

2026-12-22 02:23 UTC: d487a748b pushed; waiting on gate run 50951795544 on claude/release-relay-hop-cost; result drafted; next: ledger.py done
2026-12-22 02:12 UTC: d487a748b pushed to claude/relay-hop-cost and claude/release-relay-hop-cost; next: read the gate run there at d487a748b, then ledger.py done
2026-12-22 02:09 UTC: pushed d487a748b on claude/relay-hop-cost: B1, B2, m1-m4; next: read CI gate at that commit, then done
2026-12-22 02:07 UTC: claimed. Next: the brief.

## Result

Done 12-22: `claude/relay-hop-cost` at `d487a748b` (PR 611, draft, also pushed as `claude/release-relay-hop-cost` for CI's gate), one commit over `269a3f1e5`, four files.
* B1: the first-frame claim corrected in place (§Predictions, the Results bullet, the verdict, the plain words), each marked "corrected 2026-12-22, on review": the direct arm ran without the product's opening ask, so its `want` went a round trip after the CONNECT; `docs/WIRE.md` §The raw QUIC mapping's table (row *the opening ask*, measured 2026-10-28) predicts a tie with it (theory, not measured). No rerun: the rule never judged the first frame, so the verdict (ties on all four cells) is unchanged.
* B2: `lab/loopback-relay/README.md` names `lab/scripts/link_impair.py`; `docs/lines/native.md` links the native design on `claude/lab-tools`. `scripts/check_links.py` here: those two gone; 3 left, all outside the branch's diff and from this shallow clone (removal history not fetched).
* m1: fill stated as medians (at most 1.6 %), the intervals' tops given (1.8–2.1 %, 4.5 % at 200 Mbit 0 %, 5.3 % at 20 rounds). m2: "the hop's own cost" now "the relayed arm's extra", which holds the hop and quinn against Chromium's QUIC, not split. m3: the 20 more rounds' reused seeds and order (1–20) and the pooling after the undecided look disclosed under the table. m4: `summarize.py` reads every link log of a cell (`link-<cell>.log` and `link-<cell>-*.log`); checked by mutation (a VOID written into the `-more` log turns that cell's verdict to `void (host)`); the table reprints unchanged.
* Not run here: `scripts/gate.sh` (no `wasm-pack` in this container); comment budget and check_links run locally; CI's gate green at `d487a748b` (run 50951795544, `claude/release-relay-hop-cost`).
Plain words for the owner: the test said a page fed through an app's go-between got its first picture about 45 ms sooner; that was the test's doing (the direct page asked late), not the go-between's, and the page now says so. The verdict, no measurable cost on a desktop, stands.
**Owner's decision:** none.
