state: done
started: 2026-12-24 11:18 UTC
heartbeat: 2026-12-24 11:21 UTC
by: RJWNBRLM
outputs: claude/work-ledger docs/queue/TO-DECIDE-12-24.md §Page (7c587ac60)

## Page

What to decide, from the 117 status files changed since 12-24 02:00 UTC (state at 11:20 UTC). No PR below is merged yet; every one is a draft. Numbers are the rows' own, with their fixtures; nothing here is new.

### 1. Decisions, most useful first

**D1. Merge the two release batches.** PR 789 (six reviewed changes: about 50 unused server lines gone, two deploy how-to pages; nothing a reader sees) and PR 816 on top of it (fifteen reviewed changes, each at its reviewed commit). For a reader: a graphics context lost at start now says so and draws again when given back; the native app hangs up its old connection after a network change (extra download 44–80 % down to about 1 %: one Android emulator, a CI runner) and stops redialling every 30 s while idle; the desktop window no longer quits after about 30 s idle; a cine keeps about 1.3 MB less per 10 minutes (headless Chromium, a container); each report gains five memory fields. For us: one server serves a pair, TLS files read once, WebSocket readers behind the tunnel counted one by one, the WebSocket allowed by the page's policy on 443. Bytes for each byte needed: 1.00× the frames needed (*derived* from 802's evidence: one 64-frame cine, loopback and one emulated link). Cost: none past the merge; CI's gate green on 816 (run 51560086261), 40/40 frames exact over both transports. Recommended: yes.
https://github.com/dary-dc/wt-pacs/pull/789 then https://github.com/dary-dc/wt-pacs/pull/816 — *"Yes: merge PR 789, then PR 816, into claude/release-v0."*
After it, two more are ready on 816's tree: PR 805 (lab bookkeeping out of every frame, `d82805bef`) and PR 799 (the nearby window counted in frames; a reconnect now asks a frame once, where it asked it 12 times; `d55cf7c38`). PR 798 and PR 795 follow once their running fix rows (§3) and reviews end. *"Yes: merge PR 805 and PR 799 after PR 816."*
https://github.com/dary-dc/wt-pacs/pull/805 · https://github.com/dary-dc/wt-pacs/pull/799

**D2. Safari before the release reaches Safari readers.** On GitHub's test Macs (virtual GPUs, Safari 27.2) the release receives every picture exact but freezes 13.1–16.9 s at 31 of 72 reader points (every step to frame 3, every jump, 7 of 12 returns). PR 796's hand-off removed the freeze there: 0 of 72 points over 10 s, 12 of 12 checks exact, both forms. Form A (one path, `82eddc317`) costs Chrome about +2 ms a step and +3 ms a cine paint (1024-wide canvas, runners); form B (the tip, `4836f5ec9`) applies to WebKit only. A real Mac or iPhone has not been tried. The rows recommend: step through a few frames on a real Mac or iPhone; if it freezes, release PR 796 as form B first. Whether the restore after a lost context stays: no run reached it; the rows give no recommendation (*theory*: it can go if it was kept for the freeze alone).
https://github.com/dary-dc/wt-pacs/pull/796 — *"Yes: merge PR 796 as form B; the restore stays / goes."*

**D3. The gate's one required check.** PR 793 adds `gate-passed`, which passes only when every part that ran passed (shown on five CI runs, both ways). Then the ruleset should require it (PR 784 item 4). Recommended: yes; cost one click after the merge.
https://github.com/dary-dc/wt-pacs/pull/793 — *"Yes: merge PR 793 into claude/main-by-pr; I will require gate-passed."*

**D4. Visit reports through nginx's tunnel.** REPORTS-BEHIND-TUNNEL (running) builds option (a): reports ride the WebSocket's tunnel through nginx and are counted per reader by `X-Real-IP`, because behind the tunnel every report would otherwise count as nginx's one address. Say no if reports must not pass through nginx.
https://github.com/dary-dc/wt-pacs/pull/795 — *"Yes: reports ride the tunnel, counted by X-Real-IP."*

**D5. The faster-start patch and the loss bound.** The clock patch (PR 785) with the bound on shows the first image 0.16–0.22 s sooner than the release; without the bound it sends 1.42× for each byte needed against the release's 1.30× (1000-40-q10; GitHub runners, two 40 ms netem cells, ten visits a kind and arm). The loss bound trims the extra, not all of it. Recommended: wait for the controller choice (T1). PR 803 fixes the bound's own bug (one tiny lost packet at the start capped a connection at 4 packets); tests and 4 of 5 mutants; ready. **Rows disagree in tone:** E-LOSS-J1-TAIL-TRACE finds the bound removes the one downloader's slow jumps on the lossy link (J1 medians 0.69 against 0.68 s; one container, the relay's LOSS form), while BBR-START-UNDER-BOUND finds the bound slowing the fill 17 % at 1 % loss; its review shows that link loses in clumps of about 11 packets and that part of the slowdown was the bug PR 803 fixes.
https://github.com/dary-dc/wt-pacs/pull/785 · https://github.com/dary-dc/wt-pacs/pull/803 — *"Yes: PR 785 waits for T1; merge PR 803."*

**D6. The messages the team is shown.** PR 763 recommends: the server keeps memory for the reports only (never to leave a frame out), and `fill_ended` (PR 667) as the one fix still to merge; today a jump during a list sends 1.24–1.29× (the opening's duplicate is already fixed in the release, 1.002×). **Rows disagree:** PR 763 withdraws C (the want on the wire); the trial (PR 812) first confirmed that, then found C lost to its build: C+ wrote 1.000–1.010× in A+'s time (headless Chromium, a 20 Mbit/s relay at 40 and 150 ms, padded frames), for +50 client lines and a bounded send window, and on the 150 ms scroll about a fifth slower than today's messages. Recommended by the rows: yes to PR 763; C reopened is yours.
https://github.com/dary-dc/wt-pacs/pull/763 · https://github.com/dary-dc/wt-pacs/pull/812 — *"Yes: memory for the reports only and fill_ended; C stays withdrawn / reopens."*

**D7. One downloader, and the lossless frames in their own file.** PR 771: one downloader (E) wins or ties the cancelling pause (PRS) on three links; on the lossy link E's slow jumps (4 in 10 visits, to 2.2 s) come from today's controller, not E. Keeping lossless frames in their own file (PR 761) saves a worker, a connection and a dial a page, but adds about 60 lines against today (about 85 by the trial's built count) and a flag on single-series servers. The build is held for you.
https://github.com/dary-dc/wt-pacs/pull/771 · https://github.com/dary-dc/wt-pacs/pull/761 — *"Yes: E; build EXACT-OWN-FILE-BUILD."* (or "PRS", or "do not build").

**D8. Nearby.** (a) Reading down through grouped frames, PR 799 holds 7 to 14 ahead of 15 rather than 3:1, for fewer decodes: keep it, or 3:1 there too. (b) NEARBY-SMALL-WINDOW could not reproduce "nearby not working" (one 64-frame cine, headless Chromium): which series, device and movement showed it? (c) NEARBY-PLAY-TIME found the play falls behind only where decode is slower than the play (4 cores: 18–30 frames/s, nothing late; 1 core: 7.9–10.4/s, late on both trees); your machine's decode rate is unmeasured.
*"Yes: keep the downward split."* and the series, device and movement.

**D9. Phone and consent checks owed.** The memory window (PR 801): keep 256 MiB now; one phone check, about 20 minutes a phone, decides more (at 1 GiB every window died, at 4 GiB none; headless Chromium in a cgroup, no GPU). The visit report's `breaks` (in PR 798) records when a connection broke and its type, beyond the words people agreed to; nobody has been asked again (the ADR's default). The app routes (PR 707, ready) list phone checks in §9 (three arms' memory and battery on one phone; a change with a frame on the wire; an iPhone change).
*"Yes: keep 256 MiB; run the phone checks; the consent words stay / change."*

**D10. Small merges outside the release, each reviewed ready.** PR 758 (deploy by hand with one listen, into claude/deploy-from-zero), PR 707 and PR 806 (app routes and the change-with-frame page, into the app branches), PR 762 (how often switches happen, into claude/native-first-version), PR 809 (play time, into claude/nearby-strip-design), PR 794 (next simplifications, docs). The receipt's file and words (PR 794) are still yours: the page recommends `committed`, `refused retry`, `refused final` at `<root>/status/`.
*"Yes: merge PRs 758, 707, 806, 762, 809, 794 into their bases."*

### 2. Done and needing nothing (beyond D1's merge)

* PATCH-APPLY-SILENT-FIX (790): a git-format crate patch is applied or fails the build. In 816.
* WS-CSP-PORT-443 (791): the CSP names the WebSocket's origin on 443; a test now guards the compose line. In 816.
* WS-TUNNEL-ONE-ADDRESS (792): WebSocket readers behind nginx counted one by one (CI before: a second reader refused; after: admitted). In 816.
* PAINTER-START-LOST and PAINTER-RESTORED-LIMITS (797, 800): a context lost at start is named and recovers. In 816.
* SAFARI-DRAWS-RELEASE (787): the release measured in Safari on runners (D2). In 816.
* VIEW-MEMORY-BY-DEVICE and VIEW-MEMORY-REPORT (801, 807): the study and the report's memory fields. In 816.
* TLS-READ-ONCE (804), CINE-LOG-ON-ASK (808), ONE-SERVER-PAIR (811), TRUNCATED-FRAME-OWED (810): each ready, in 816.
* OLD-SESSION-CLOSED (813), IDLE-SESSION-REDIAL (814), WINDOW-IDLE-SESSION (815), NEARBY-SMALL-WINDOW (802): in 816.
* RELEASE-GATHER-5 and RELEASE-GATHER-6: the two batches of D1, reviewed, no blocker.
* GATHER-6-LEFT-OUT and NEARBY-WINDOW-ON-GATHER-6: 805 and 799 brought onto 816's tree and ready; 798 and 795 sent to fix rows.
* NATIVE-SHARED-SWITCH-PARTS-FIX, SWITCH-CLIENT-REASK-FLAKE, -SLOW-LINK-DROPS, -LOADED-SILENCE (PR 788): the native client retries as the browser does; three lab-test flakes traced to the tests' own relays and fixed (before 12 of 72 failed, after 0 of 72 for one). No product change past the retries.
* APP-ROUTES-JUDGED, APP-CHANGE-WITH-FRAME-OWED (707, 806): corrected and ready (D10); the "paid for nothing" claim retracted in place.
* MAIN-BY-PR-CHECKS-FIX (793), BY-HAND-NO-INNER (758), SWITCHES-HOW-OFTEN (762), NEARBY-PLAY-TIME (809), SIMPLIFY-SEARCH-12-24 (794), MESSAGES-COMPLETE (763), WANT-MESSAGE-TRIAL (812), EXACT-IN-ITS-OWN-FILE (761), E-LOSS-J1-TAIL-TRACE and ONE-DOWNLOADER-RECOUNT (771), BBR-START-UNDER-BOUND (785, 803), SAFARI-BITMAP-HANDOFF (796), NEARBY-STRIP-AGAINST-DESIGN (799): done and reviewed; what is left is D2–D10.
* Minors from every review (wording, test gaps, a "Generated by" footer in the bodies of PRs 789 and 816) wait for the row that gathers minors.

### 3. Blocked or still running

* APP-CLIENT-COST-EMULATED — **blocked**: the measurement is pushed (`claude/app-client-cost` `10d5d65d8`: the page kept ÷ Compose, 1.98× memory at peak, 1.73× processor; one emulator), but the draft PR's creation was refused, so its review cannot start. Open the draft PR `claude/app-client-cost` → `claude/app-options`, or allow the worker's PR step.
* REPORTS-BEHIND-TUNNEL — running (heartbeat 11:03): reading CI on its mirror for PR 795; its review follows (D4).
* VISIT-RECORDS-MACOS-BUILD — running (11:08): the stale macOS build swap dropped in PR 798 (`58bc4e0bd`), the macOS build step green again; waiting on the gate; its review follows.
* SWITCH-CLIENT-RECONNECT-SILENCE — running (11:17): the reconnect test's silence was a real read gap (before 12 of 54 failed, after 0 of 54; one container); it appends SWITCH-CLIENT-PORT-RACE for a free-port race in a test server. PR 788 moves again, so its last "ready to merge" (`b0aea33ac`) will need its review's word.
* E-LOSS-J1-TAIL-TRACE-REVIEW, APP-TRIAL-NAMED-BUFFER-REVIEW: not yet run.
* WS-CSP-PORT-443-REVIEW and VISIT-RECORDS-SWITCHES-REVIEW read **blocked** as written: each found one blocker, since closed by its fix and that fix's review.

## Resume

2026-12-24 11:19 UTC: read 117 status files changed since 02:00 (states and Results); next: PR states, running rows' Resume, then write the page into this file under ## Page
2026-12-24 11:18 UTC: claimed. Next: the brief.

## Result

Done: the page is §Page of this file (117 status files changed since 12-24 02:00 UTC; PR states read at 11:20 UTC, none merged).
Ten decisions, most useful first: D1 merge PR 789 then PR 816 into claude/release-v0 (21 reviewed changes, CI green on 816), then PRs 805 and 799; D2 Safari on a real Mac or iPhone, PR 796 form B and the restore; D3 PR 793 and the required gate-passed; D4 reports through nginx's tunnel (PR 795); D5 PR 785 waits for T1, PR 803 merges; D6 PR 763's messages and whether C reopens; D7 E or PRS and the held own-file build; D8 nearby's downward split and the series that showed the fault; D9 phone and consent checks; D10 six small merges outside the release.
Disagreements said: the loss bound (removes the one downloader's slow jumps against slows the fill at 1 % loss, partly its own bug) and C (withdrawn by PR 763, lost to its build by PR 812).
Blocked: APP-CLIENT-COST-EMULATED (its PR create refused). Running: REPORTS-BEHIND-TUNNEL, VISIT-RECORDS-MACOS-BUILD, SWITCH-CLIENT-RECONNECT-SILENCE.
No new claim; nothing measured or built. Fixtures: the rows' own, quoted with each number.
In plain words: one page tells you what to say yes or no to today, in order; the first yes, merging the two release batches, moves the most.
