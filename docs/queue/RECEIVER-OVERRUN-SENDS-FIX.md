state: done
started: 2026-12-26 11:04 UTC
heartbeat: 2026-12-26 11:32 UTC
by: UnMqRsMN
outputs: claude/receiver-overrun-sends, 775e1cb93, PR 958

## Resume

2026-12-26 11:24 UTC: fix bcf6b4235, line doc 775e1cb93 pushed; gate (lab), deploy green; gate (product) still running; next: read it by gh api, then done
2026-12-26 11:06 UTC: fix bcf6b4235, line doc 775e1cb93; local gate stops at its prerequisites (no WASM build here); next: wait CI gate (product) on 775e1cb93 by gh api, then done
2026-12-26 11:05 UTC: B1, m1, m2 fixed in bcf6b4235 on claude/receiver-overrun-sends (PR 958); check_links clean unshallowed; next: scripts/gate.sh --brief, read CI gate (product) by gh api, line doc, done
2026-12-26 11:04 UTC: claimed. Next: the brief.

## Result

B1, m1, m2 closed on `claude/receiver-overrun-sends` (PR 958), documents only, in `docs/transport/evidence/sends-to-a-receiver-behind.md`:
* B1: the opening's relative link to `docs/native/evidence/computer-receive-cost.md` is now that path backticked beside PR 922's commit `6faa7cbba` (`bcf6b4235`).
* m1: §4's `rmem_default` reads 1 048 576, as the rows and the job log do.
* m2: §6's phone and Wi-Fi sentence is marked *theory*, none measured.
Nothing under `lab/overrun-sends/`, `lab/recv-cost/run.py` or the workflow changed; §1–§3 and the rows untouched; m3 left as the findings ask (not in this row).
Line doc `docs/lines/transport.md` (#958 "draft; link fixed", 12 267 B of 12 288) at `775e1cb93`; `claude/release-v0`'s tip is in the branch.
*Checked:* `scripts/check_links.py` 0 unresolved (after unshallowing the clone; shallow, it lists the three removed files the review named).
CI run 51938856782 on `775e1cb93`: `gate (product)`, `gate (lab)`, `deploy`, `gate-passed` all success (read by `gh api`); the run on `bcf6b4235` was cancelled by the next push.
Local `scripts/gate.sh --brief` stops at its prerequisites (no WASM client build in this container); its log is `docs/queue/RECEIVER-OVERRUN-SENDS-FIX/gate.log`.
For the owner: the measurement page linked to a page that is not in the release yet, which turned the gate red; it now names that page by its commit, two small wording errors are corrected, and CI is green. RECEIVER-OVERRUN-SENDS-FIX-REVIEW is next.
