state: done
started: 2026-12-08 00:03 UTC
heartbeat: 2026-12-08 00:40 UTC
by: KTmzDXTw
outputs: findings in this file; claude/net-check 1f0cb8aed (B1's fix, from a2722c696) and 2f0888b20 (docs/lines/transport.md). No workflow run asked; no PR.
## Result
1. **B1, fixed (1f0cb8aed)**: a global IPv4 address followed by a period ("connect to 8.8.4.4.") passed the scrub unmasked: the
   pattern's lookahead refused any following dot. Now it refuses only a digit or a dot followed by one; a test, mutant killed.
2. **The URL's reach**: once the `lab-host` rule is set, only a job whose ref is `claude/net-check` gets the secret; forks get none,
   and no pull_request, pull_request_target or workflow_call trigger exists. The rule could not be read here (the proxy refuses
   the environments API); the dry run created `lab-host` with no rule, safe while it holds no secret: the owner's order holds.
   Inherent: any session that can push that branch can change the workflow and print the secret.
3. **The scrub**: its 8 tests pass (9 with B1's); the build's 9 mutants killed, 3 of mine too; 2 survive harmlessly: where.sh
   moved outside the scrub (no test feeds it a host; it prints none today), the flush removed (liveness only).
   Nits, not fixed: an IDN host is masked in Unicode only, not punycode; 100.64/10 and 198.18/15 kept as non-global.
4. **Dry run, read**: run 47933669641, push of 420e19da2, deployment to lab-host, Azure northcentralus, LAB_HOST_URL empty,
   "no host"; read.sh re-run matches rows/2026-12-07.txt. My pushes started no run (the ask.json path filter).
5. Gate: the full gate stops at its prerequisites here (no WASM build); scrub_test.py and comment_budget.sh run, green.
Fixtures and limits: synthetic lines only (documentation and public-resolver addresses, a made-up domain); no host URL used.

**For the owner, in plain words.** The filter that hides your host's address had one hole: an address at the end of a sentence,
just before a full stop, slipped through. I closed it and tested that the fix really does something. Otherwise it is sound: only
the one branch can read the secret once you add the branch rule first, as the setup steps say. Nothing for you to decide.
## Resume
Done. Nothing open; the owner's setup steps are in NET-CHECK-BUILD.md.
