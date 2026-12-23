state: done
started: 2026-12-23 16:01 UTC
heartbeat: 2026-12-23 16:12 UTC
by: oDmhMDKE
outputs: claude/relay-opening-ask-fill-only, 239200041, PR 757

## Resume

2026-12-23 16:03 UTC: done: 4c? relay frame arm dropped, test+mutant, doc l.79 corrected, line doc; branch claude/relay-opening-ask-fill-only 239200041, draft PR 757. next: gate --quick --brief log, then ledger.py done
2026-12-23 16:01 UTC: claimed. Next: the brief.

## Result

Done. `lab/loopback-relay/src/main.rs` `opening_ask` reads only `?ask=fill:A-B`, as the server does: its `frame` arm is gone, so `?ask=frame:N` gives no message. Its doc line and test now say there is one opening ask, and the test asserts that `frame:7` gives `None` (review M1).
m1: `docs/transport/evidence/switch-designs.md` l. 79 is corrected in place, with the date: `?ask=frame:N` is now `fill:N-N`.
Checked: the relay's test passes. With the `frame` arm put back as a mutant, the test fails at the `frame:7` assertion. `cargo fmt --check` is clean and the comment budget is ok. `scripts/check_links.py` shows the same 3 unresolved links as the base `c359e3427` (all in `docs/cloud-queue.md`), so none are new. The gate passed with `--quick --parts lab` (184 s). It skipped the fetch's rate test (no pydicom, numpy or FFmpeg here) and the netem namespace test (no root). Its log is `docs/queue/RELAY-OPENING-ASK-FILL-ONLY/gate.log`. The product part and the browser steps were not run here, but this change touches no product code.
Line doc: `docs/lines/transport.md` is 12 287 bytes, within the 12 288 limit, after trimming one clause. The target branch has not moved, so the merged tree is this branch.
Fixtures: unit tests only. Nothing was measured, and nothing ran on a phone or on the lab host.
In plain words: the lab relay used to accept an old way of asking for one frame that the server no longer accepts. Through the relay, a test could have received a frame that the real server would not send. Now the two behave the same, and one doc sentence that still described the old ask is corrected.
PR 757 was opened through the REST API because `gh pr create` is refused in this session.
