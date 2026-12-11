# 2026-12-09 to 12-11: the client's two APIs, from the owner's reading

Opened 2026-12-09 02:40 UTC by the session in which the owner read the client's code against
`claude/release-v0:docs/design/api-v0.md` (goal 2 of `docs/lines/coordination.md` §The week toward V0). At the owner's word
("queue them, and also queue the recommended work for the client improvement in docs/design/api-v0.md"): the page's
recommendations, and four follow-ups from the reading. The standing rules of [`queue-2026-11-30.md`](queue-2026-11-30.md), its
amendments and the worker's procedure it cites hold here unchanged (status file `docs/queue/<ROW>.md`, a review from a session
that wrote none of what it reads, every branch from `claude/release-v0` unless a row says otherwise, nothing into `main`).

Closes 2026-12-11 23:59 UTC. The workers read it after `queue-2026-12-09.md` (`docs/lines/coordination.md` §Queue files). No row
here holds the lab host: nothing is timed on it.

**The owner's decisions behind these rows** (the page's §For the owner, *Your decisions*): (1) D1's two deletions: yes, said
in the session; (2) `recycleAtBytes` kept: nothing to do; (3) D2's lab door: probed here, decided after; (4) D3's typed config:
built here; (5) the exact path stays A: nothing to do; (6) the native protocol off by default: already in `claude/release-v0`
(`b7c4f8213`). Also said in the session, binding on every row: **no structural change to the client's modules unless a row
shows a strong reason**; the opening's overlap (decoder builds, the view worker's boot, the dial before the metadata, the pair
fetched beside `connect`) is **never** traded away, and a row that moves opening code proves it with the page's boot stamps,
interleaved against its parent; `?window=v0` (keep-ahead) and `?fill=0` (on demand) both stay switchable.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| V0-SIMPLIFY-CLIENT (appended by the coordinator, 12-09 02:40 UTC, the owner's yes) | 12-09 02:40 | — | `claude/v0-simplify-client` from `claude/release-v0`: `docs/queue/V0-SIMPLIFY-SEARCH-CLIENT.md`'s S1 (the `copyBuffer: "kept"` lab switch), S2 (the `pack: "loop"` lab switch), S3 (the strip line's inline bottom) and R7 (the README's `--phones` paragraph), one commit each, each with the capability check the search names; the gate whole; its status file; not merged | 12-09 10:00 |
| V0-SIMPLIFY-CLIENT-REVIEW | 12-09 02:40 | V0-SIMPLIFY-CLIENT done | findings in its status file; fixes only for a blocker it states | 12-09 13:00 |
| V0-SIMPLIFY-SERVER (the same) | 12-09 02:40 | — | `claude/v0-simplify-server` from `claude/release-v0`: `docs/queue/V0-SIMPLIFY-SEARCH-SERVER.md`'s S2 (the WebSocket `refused` flag) and S3 (the dev server's schema-1 visit reports), one commit each, each with its capability check; the gate whole; its status file; not merged | 12-09 10:00 |
| V0-SIMPLIFY-SERVER-REVIEW | 12-09 02:40 | V0-SIMPLIFY-SERVER done | findings in its status file; fixes only for a blocker it states | 12-09 13:00 |
| API-V0-D1 | 12-09 03:00 | — | `claude/api-v0-d1` from `claude/release-v0`: the two probes merged `--no-ff`; conflicts resolved; their reviews' minors; `ARCHITECTURE.md` §Messages; the gate whole; its status file; not merged | 12-09 20:00 |
| API-V0-D1-REVIEW | 12-09 03:00 | API-V0-D1 done | findings in its status file; fixes only for a blocker it states | 12-10 08:00 |
| VIEWER-REFUSALS | 12-09 03:00 | — | `claude/viewer-refusals` from `claude/release-v0`: the page's refusals in one place, `lab` no longer holding them; no behaviour change; its status file; not merged | 12-09 20:00 |
| VIEWER-REFUSALS-REVIEW | 12-09 03:00 | VIEWER-REFUSALS done | the same | 12-10 08:00 |
| CLIENT-DOC-POINTERS | 12-09 03:00 | — | `claude/client-doc-pointers` from `claude/release-v0`: every client comment pointing into `docs/adr/frame-path.md` repointed at its section's new home; its status file; not merged | 12-09 20:00 |
| CLIENT-DOC-POINTERS-REVIEW | 12-09 03:00 | CLIENT-DOC-POINTERS done | the same | 12-10 08:00 |
| API-V0-D3-CONFIG | 12-09 03:00 | API-V0-D1 done | `claude/api-v0-d3` from `claude/api-v0-d1`: the typed configuration (option C2); tests per refusal, mutated; the gate whole; its status file; not merged | 12-10 12:00 |
| API-V0-D3-CONFIG-REVIEW | 12-09 03:00 | API-V0-D3-CONFIG done | the same | 12-10 20:00 |
| API-V0-D2-PROBE | 12-09 03:00 | — | `claude/api-v0-d2` from `claude/release-v0`: `tick` out, then the lab door (option V2) and `valueAt`, one commit each; what broke and why; its status file; not merged: the owner reads it | 12-10 12:00 |
| API-V0-D2-PROBE-REVIEW | 12-09 03:00 | API-V0-D2-PROBE done | the same | 12-10 20:00 |
| SINGLE-SERIES-PROBE | 12-09 03:00 | — | `claude/single-series-probe` from `claude/release-v0`: the one-series host's path deleted, commit by commit; what broke and why; its status file; not merged: the owner decides | 12-10 12:00 |
| SINGLE-SERIES-PROBE-REVIEW | 12-09 03:00 | SINGLE-SERIES-PROBE done | the same | 12-10 20:00 |
| API-V0-CANDIDATES | 12-09 03:00 | — | `claude/api-v0-candidates` from `claude/release-v0`: four candidates from the reading added to `docs/design/api-v0.md`, options and what decides each, nothing built; its status file; not merged | 12-10 08:00 |
| API-V0-CANDIDATES-REVIEW | 12-09 03:00 | API-V0-CANDIDATES done | the same | 12-10 20:00 |
| API-V0-CANDIDATES-FIX-REVIEW (appended by API-V0-CANDIDATES-REVIEW, 12-09: B1 fixed by the review itself, as its brief allows) | 12-09 14:20 | API-V0-CANDIDATES-REVIEW done | a session that wrote neither `d0b95fcbf` nor the fix `3cd50677e`: B1 closed (H1's line and the recommendation H2 against `docs/glossary.md` and `client/transport/downloader.js`, `first` and `after` free), nothing else changed; findings in its status file | 12-10 20:00 |
| API-V0-D3-LEVERS (appended by the coordinator, 12-09 15:25 UTC, from VIEWER-FLOW's design pass) | 12-09 15:25 | VIEWER-FLOW-REVIEW done | on `claude/api-v0-d3`: `startOf`'s `const { refuseWebCodecs, copyBuffer, pack, ...levers } = options;` shadows the release's module-level `levers` (named by VIEWER-REFUSALS), so `levers.transport` would read `options.transport` after a merge: merge `claude/release-v0` into it `--no-ff`, rename the local, drop `copyBuffer` and `pack` (gone with V0-SIMPLIFY-CLIENT), a test that fails if the shadow returns (mutated); the gate whole; its status file; then API-V0-GATHER takes it | 12-10 06:00 |
| ELEMENT-CODEC-CPU (appended by the coordinator, 12-09 18:00 UTC) | 12-09 18:00 | — | on the branch that holds `lab/devices/hwclip.py` (find it; `claude/us-element` at the 12-08 sittings): its codec-service pattern `media\.(?:sw)?codec` misses `media.hwcodec`, where the S23's hardware AV1 decoder runs, so every hardware arm of the 12-08 cells read about 0 for it; the pattern fixed with a test that fails without it (mutated); `docs/design/view-decision-2026-12.md` says in place, as `docs/adr/disk-access.md` §2 does, which 12-08 CPU readings undercount the hardware arms and by what is known; its status file; not merged | 12-10 12:00 |
| ELEMENT-CODEC-CPU-REVIEW (appended by the coordination check, 12-09 21:55 UTC: ELEMENT-CODEC-CPU done, code changed, no row reviews it; a lab tool, not an input of API-V0-GATHER, which does not wait on it) | 12-09 21:55 | ELEMENT-CODEC-CPU done | a session that wrote none of `claude/element-codec-cpu`: the pattern fix `7365d4546` (`lab/devices/hwclip.py` `CODEC`) read for what else it now matches or still misses, and its test `hwclip_test.py` failing with the old pattern and holding on the tip (mutate it again); the claim that `lab/element/phone_play.py` shares the match checked in the code; the in-place correction of `docs/design/view-decision-2026-12.md` on the work ledger (`4839b5586`, `f96ccf3ce`) read against `docs/adr/disk-access.md` §2: old numbers kept and marked, measured, derived and theory labelled, no claim past the 12-08 rows and the owner's local run; `docs/lines/codecs.md` (`0c63e4350`) names the owed phone re-runs; the gate re-run on `0c63e4350`; findings in its status file; fixes only for a blocker it states | 12-10 06:00 |
| API-V0-D3-LEVERS-REVIEW (appended by the coordination check, 12-09 17:55 UTC: API-V0-D3-LEVERS resolved code conflicts and added a test after API-V0-D3-CONFIG-REVIEW; moved with its row above API-V0-GATHER, which takes the branch) | 12-09 17:55 | API-V0-D3-LEVERS done | a session that wrote none of `claude/api-v0-d3`: the merge `25f93a352` read against both parents (`viewer.js` taken from the release with `startOf`'s rest re-applied as `forDownloader`, `view.js` keeping the release's pointer and D3's `configOf` import, `docs/lines/client.md`), `levers.transport` reading the lab's pinned pair again; `viewer-names.test.mjs` failing on each of its three mutants and on none of the tip; the gate re-run on `8e56854ea`; findings in its status file; fixes only for a blocker it states | 12-10 06:00 |
| API-V0-GATHER | 12-10 08:00 | every review above done, or its fix loop's | the reviewed branches with no open blocker merged `--no-ff` into `claude/release-v0` (standing yes, Amendment 25); the probes left for the owner; the gate whole on the tip; one line each in coordination §Decisions this week | 12-11 20:00 |
| API-V0-GATHER-REVIEW (appended by the coordination check, 12-10 09:55 UTC: API-V0-GATHER done, merged into `claude/release-v0` and added a commit, no row reviews it) | 12-10 09:55 | API-V0-GATHER done | a session that wrote none of API-V0-GATHER: `claude/release-v0` `5e818c787..71a3c6d7e` read against `docs/queue/API-V0-GATHER.md`; the merge `13e9682b3` equal in tree to `claude/api-v0-d3` `8e56854ea` merged onto `5e818c787` (no conflict claimed: check it), the tip the commit both its reviews read; `ca06f5d4d` (EARLY-REVIEW m1, `lab/page-open/README.md`) and `71a3c6d7e` (`docs/lines/client.md`, `release.md`) true against the code; `claude/api-v0-candidates` and the probes left out; the gate re-run on the tip (the decoders' rebuild through the pinned digest as the row did, said so); nothing merged, nothing into `main`; findings in its status file; a fix row for a blocker | 12-11 20:00 |
| API-V0-GATHER-EARLY (appended by the coordinator, 12-09 02:40 UTC: the owner shows the API from `claude/release-v0` on 12-09 afternoon) | 12-09 12:00 | — | the branches of this file whose review is done with no blocker open by its start (API-V0-D1, VIEWER-REFUSALS, CLIENT-DOC-POINTERS, V0-SIMPLIFY-CLIENT, V0-SIMPLIFY-SERVER; never a probe, never API-V0-D3-CONFIG before its review) merged `--no-ff` into `claude/release-v0`; the gate whole on the tip; those not ready named and left to API-V0-GATHER; its status file | 12-09 15:00 |
| API-V0-GATHER-EARLY-REVIEW | 12-09 12:00 | API-V0-GATHER-EARLY done | the merges read against their reviews; the gate re-run; findings in its status file | 12-09 18:00 |
| VIEWER-FLOW (appended by the coordinator, 12-09 15:25 UTC, the owner's yes; before every other unclaimed row of this file) | 12-09 15:25 | — | `claude/viewer-flow` from `claude/release-v0`'s tip: `client/viewer/viewer.js` reorganised by `docs/queue/VIEWER-FLOW-PLAN.md` (the opening in data-flow order, every overlap started where it is today); the order trace with its three mutants; the timed before/after if the session's host allows it, else named owed with its command; the gate whole; its status file; push after every step; not merged | 12-09 17:30 |
| VIEWER-FLOW-REVIEW | 12-09 15:25 | VIEWER-FLOW done | the trace and the gate re-run, the diff read with moved-lines colouring against the plan's placement list; with no blocker, merged `--no-ff` into `claude/release-v0` (standing yes, Amendment 25), the gate whole on the merged tree; findings in its status file | 12-09 19:00 |
| ELEMENT-SCROLL-SEARCH (appended by the coordinator, 12-09 15:25 UTC, the owner's ask; research only) | 12-09 15:25 | — | in its status file, no code: can a `<video>` follow a scroll without a seek per step? Survey, from official sources quoted verbatim (WHATWG HTML media, Media Source Extensions, WebCodecs, video-rvfc, Chromium and Gecko source or bug trackers, MDN only as a pointer): playing a short run at a `playbackRate` set by the scroll speed and pausing on a frame, negative rates, `fastSeek`, `seekToNextFrame`, appending only the wanted frames to a SourceBuffer, a second MediaSource per direction, `preservesPitch`-like knobs, anything engines offer for frame-accurate scrubbing; for each: whether it exists in Chromium and Firefox, what frame it lands on, whether it re-decodes from the key frame, and the theory of its cost against today's seek per step (`docs/design/us-element-exact.md` §4 D, the element-step evidence); labelled source, theory, derived; a ranked short list with the measurement that would decide each; push after every step | 12-09 17:15 |
| US-PATHS-SEAM (the owner, 12-10: two ultrasound paths may be built and compared, the worker decoders and the media element over HTTP; neither should carry the other, and shared parts must not be copied) | 12-10 14:00 | — | an inventory, nothing moved: on `claude/release-v0` and `claude/us-element-play`, every module the ultrasound view touches (ingest and store, server routes, the client's transport, decoders, painter, cache, the viewer's page), each marked shared by both paths, owned by the worker path, or owned by the element path, with its size in lines; the narrowest interface the two paths could share (what a path is asked and answers: play, step, the exact frame, its metrics), each implementation owning everything specific to it (its workers' start, sessions, decoders, its own teardown; the owner, 12-10); the same for the delivery under a path (WebTransport today, the WebSocket mapping, HTTP/3 `fetch()` once TRANSFER-OPTIONS' arms exist): what `delivery` already abstracts in `viewer.js` and the downloader, what a second delivery would need from it, and whether a path that loads its own bytes (the element's `src`) fits the same seam; how a build could ship one path only (build time, not a URL flag) and what that costs; the parts that would drift if copied. A table and one screen of prose in its status file, for the owner's organization decision; no recommendation on the decision itself | 12-11 06:00 |
| US-PATHS-SEAM-REVIEW | 12-10 14:00 | US-PATHS-SEAM done | blind: the inventory against the code (every module the view loads listed, sizes right), the interface complete for both paths; findings in its status file | 12-11 12:00 |
| MODES-ONE-WINDOW (the owner, 12-10: one window approach in place of fill mode and on demand, if it is no worse on every metric we care about; a huge simplification) | 12-10 16:30 | — | a decision page, nothing built: the metrics that count (first picture, a jump inside and outside what is held, the whole series' time, memory, data used, the exact frame) for the window (`?window=v0`), fill mode and on demand, from what is measured (`docs/client/evidence/ask-model.md` §12.14, WINDOW-V0-TIMED: a jump while the keep part runs x3.5 LTE and x4.6 LOSS later, inside it x0.73 and x0.57; RELEASE-ASKS-FIRST and its fix: ranked streams, jumps 2x and 4-7x faster, the rest of a download 6-12 % slower behind a deep queue; HOST-ASK-QUEUE: a tie on the real path's clean link, form L unrun) and what is not (each labelled); a jump as a new want with its order and decode set, and what the wire then needs: today's ask that ends a run and re-issues the remainder, ranked streams, or the client's ordered want re-ranked by the server (`docs/WIRE.md` §Proposed: one queue, row 249), each with what it deletes; the lab's fill as the window reaching the series' end (a lab setting, not a mode); the full list of what goes if both modes go (code, tests, docs, switches, lab cells), with sizes; the measurements still owed to decide, each as a row with its rule written first. Fixtures and their limits named. In `docs/client/evidence/ask-model.md` (a new section, no new file); its status file | 12-11 08:00 |
| MODES-ONE-WINDOW-REVIEW | 12-10 16:30 | MODES-ONE-WINDOW done | blind: every number against its source, nothing the modes do missed from the deletion list, the owed measurements decide what they say; findings in its status file; a fix row for a blocker | 12-11 14:00 |
| MODES-ONE-WINDOW-FIX (appended by MODES-ONE-WINDOW-REVIEW, 12-10: blockers B1, B2; m1, m2) | 12-10 17:30 | — | on `claude/modes-one-window`, `docs/client/evidence/ask-model.md` §13 corrected in place, a dated correction line each, the old text kept: B1, §13.1's list of series where "V runs P's path" loses `dbts_c1-q8-g8-cut` (§12.14: V's keep part ran there and read the frame from the cache, J1 ×1.57 LTE, ×2.14 LOSS; J2 ×1.89 LTE; §12.13: only `dbts_a1` and the clips run today's path), §13.2's J2 row gains `dbts_c1` (×1.89 LTE, ×1.08 LOSS) and LTE's ×1.06 marked worse past its ±5.4 % tolerance as `jump-1202-summary.txt` calls it, and §13.2's read-across and §13.8 say V costs a jump even where the series is held whole; B2, each owed row decides what it says: O1 either builds the keep part's pause on the exact press first (§13.5's *to build*) or leaves X out with why, and times F's jumps on P's and V's clock (or leaves F out of the J cells, said); O3's cells are every cell where F beat P in §13.2 (`g1` LOSS R, T, B; `g1` CLEAN B; `g8` R LTE and CLEAN; J2 on all three forms; J3 LTE and CLEAN; CLEAN's first picture), or its rule says the setting replaces the switch only on the cells it ran; m1 and m2 as `docs/queue/MODES-ONE-WINDOW-REVIEW.md` states them; nothing built, nothing run; its status file | 12-11 08:00 |
| MODES-ONE-WINDOW-FIX-REVIEW (appended by MODES-ONE-WINDOW-REVIEW, 12-10) | 12-10 17:30 | MODES-ONE-WINDOW-FIX done | a session that wrote none of MODES-ONE-WINDOW, its review or its fix: B1 closed (no line says V runs P's path on a series it timed differently; every V ratio on `dbts_c1` carried), B2 closed (each owed row's rule can pass or fail on what it runs, and covers what it would license), m1, m2 against `docs/queue/MODES-ONE-WINDOW-REVIEW.md`, nothing else changed; findings in its status file | 12-11 12:00 |
| MESSAGES-REVIEW (the owner, 12-10: the messages are as much the design as the classes; a complete review for simplifications that lose no capability we keep) | 12-10 17:00 | — | every message set of `claude/release-v0`, end to end: the page and `View` (calls and events), `View` and the view worker, the view worker and the downloader (10 in, 11 out after D1), the downloader and the decoders and painter, and the wire between client and server (`docs/WIRE.md`: FoD messages, the envelope, the stream modes, refusals). For each message: who sends it, the capability it serves, whether another message already carries that, and the path a jump, an open, the exact frame and a close take through all of them (one sequence diagram each, read from the code). Candidates for simplification, each with what it deletes (lines, tests, docs) and the capability it costs, if any; a capability the owner may not want kept (the fill's own messages, an ask that ends a run) is named as such, not decided; the wire's want (`docs/WIRE.md` §Proposed, row 249) among them. Nothing built; in `docs/design/api-v0.md` (a new section); its status file | 12-11 12:00 |
| MESSAGES-REVIEW-REVIEW | 12-10 17:00 | MESSAGES-REVIEW done | blind: every message in the code listed, each sequence diagram true against the code, each candidate's cost stated; findings in its status file; a fix row for a blocker | 12-11 18:00 |
| KEEP-WHAT-ARRIVES (the owner, 12-10: a frame that reaches the client is never wasted: kept, given to a new want, evicted only when the eviction policy says) | 12-10 19:00 | — | read, nothing built: what `claude/release-v0` does today with a frame that arrives after it left the want (a jump, a window that moved), in fill mode, on demand and `?window=v0`: kept in the store, the cache, dropped, or decoded and thrown away, with the code that decides; whether any document already states the rule or rejected it with a reason (search `docs/`, the ADRs and the queues); what keeping every arrival would change and cost (memory, the cache's budget, the eviction order); its status file, a paragraph for the owner | 12-11 08:00 |
| KEEP-WHAT-ARRIVES-REVIEW | 12-10 19:00 | KEEP-WHAT-ARRIVES done | blind: each claim against the code; findings in its status file | 12-11 12:00 |
| KEEP-WHAT-ARRIVES-FIX (appended by KEEP-WHAT-ARRIVES-REVIEW, 12-10: blocker B1; m1, n1-n4) | 12-10 22:50 | — | `docs/queue/KEEP-WHAT-ARRIVES.md` corrected in place, a dated correction line each, the old text kept, by `docs/queue/KEEP-WHAT-ARRIVES-REVIEW.md`: B1, `FrameSession.deliver` routes a frame by index to whatever owes it now, so a frame of the ended run landing after its re-request is used as that request's frame and the request's own copy is dropped (`docs/queue/KEEP-WHAT-ARRIVES-REVIEW/stray.txt`): §1's rows 3 and 4, §3's "never asked again" and "lands once instead of twice" and the plain words narrowed to the frames landing between the ask's landing and their re-request, that share said not measured; m1, the test *aLateFrameOfAnEndedRunIsStillWanted* asserts arrival only, not the drop (`mutant.txt`), said so; n1-n4 as the review states them; nothing built, no product code; its status file | 12-11 12:00 |
| KEEP-WHAT-ARRIVES-FIX-REVIEW (appended by KEEP-WHAT-ARRIVES-REVIEW, 12-10) | 12-10 22:50 | KEEP-WHAT-ARRIVES-FIX done | a session that wrote none of KEEP-WHAT-ARRIVES, its review or its fix: B1 closed (no line says a late frame is dropped once it has been requested again, nor that keeping strays saves a crossing already re-requested), m1 and n1-n4 against `docs/queue/KEEP-WHAT-ARRIVES-REVIEW.md`, nothing else changed; findings in its status file | 12-11 18:00 |
| VIEW-DK-DESIGN (the owner, 12-10: the modes become D and K; O0 answered: a low-data option, a preset) | 12-10 22:30 | MODES-ONE-WINDOW-REVIEW done | a design page, nothing built: the view worker knows one order around the reader and two numbers, D (frames decoded) and K (frames fetched ahead and kept coded), and nothing of fill, on demand or window; one place in the code holds the named presets (today's default, on demand, the window, the fill as K to the series' end, and the owner's *low data*, D = 1 and K = 0 or small, a user's choice), and nothing else names them; how a want carries D and K to the downloader and how the downloader translates it to the wire (today's messages, unchanged names); a sequence diagram for an open, a step, a far jump and the exact frame; what moves from where (lines, tests, docs), what the modes' switches become (`?fill=0`, `?window=v0` as presets or removed), and what capability each preset keeps; the owed measurements of MODES-ONE-WINDOW (O1 to O4) with their rules, O1 after RANKED-LEVERS on its adopted levers; written for the owner to understand before deciding (a plain section first). In `docs/client/evidence/ask-model.md` (a new section); its status file | 12-11 12:00 |
| VIEW-DK-DESIGN-REVIEW | 12-10 22:30 | VIEW-DK-DESIGN done | blind: the presets reproduce today's three behaviours exactly (read from the code), nothing else knows a mode, the owed rows decide; findings in its status file; a fix row for a blocker | 12-11 18:00 |
| VIEW-DK-DESIGN-FIX (appended by VIEW-DK-DESIGN-REVIEW, 12-10: blocker B1; M1, m1, m2, n1) | 12-10 23:15 | — | on `claude/view-dk-design`, by `docs/queue/VIEW-DK-DESIGN-REVIEW.md` §Result: `docs/client/evidence/ask-model.md` §14 corrected in place, a dated correction line each, the old text kept: B1, K clamped to n − D (K = 0 when the memory window holds the series, as today's `#keepAhead` needs `budget < n`), the presets' table and §14.2's `order` saying it, `docs/queue/VIEW-DK-DESIGN-REVIEW/exact.mjs` run with the clause and its output kept; M1, the D = 1 branch with K > 0 (the rest of the order kept coded) or §14.3 and O6 saying it waits on that; m1, the memory window of one frame said or the `[c]` branch keyed on the preset; m2, `lab/viewer/hooks.js` in §14.6's list; n1, which guard keys on D = 1; the plain section changed to match; nothing built; its status file | 12-11 12:00 |
| VIEW-DK-DESIGN-FIX-REVIEW (appended by VIEW-DK-DESIGN-REVIEW, 12-10) | 12-10 23:15 | VIEW-DK-DESIGN-FIX done | a session that wrote none of VIEW-DK-DESIGN, its review or its fix: B1 closed (every preset's want equal to today's on `exact.mjs`'s inputs and the page's rule saying why), M1, m1, m2, n1 against `docs/queue/VIEW-DK-DESIGN-REVIEW.md`, nothing else changed; findings in its status file | 12-11 18:00 |
| IMAGES-DEV-PROD (the owner, 12-10: dev and prod images, with flags for what to build) | 12-10 22:30 | — | a proposal, nothing built: from `deploy/Containerfile`, `deploy/nginx` and the gate's image steps, what each image would carry (prod: the product, one candidate per seam, no lab levers, telemetry as `docs/` decides; dev: every candidate, the lab levers, telemetry), the build arguments that choose (the server's features as today's `SERVER_FEATURES`; which client candidate's pages are copied and served), how the gate builds and checks both, and what in today's images changes; its status file | 12-11 12:00 |
| IMAGES-DEV-PROD-REVIEW | 12-10 22:30 | IMAGES-DEV-PROD done | blind: against the Containerfile and the gate; findings in its status file | 12-11 18:00 |
| VIEW-DK-BUILD (the owner, 12-11: proceed with VIEW-DK-DESIGN) | 12-11 02:45 | VIEW-DK-DESIGN-FIX-REVIEW done | VIEW-DK-DESIGN as reviewed and fixed, on a branch from `claude/release-v0`, with the owner's names: four presets, **on demand** (D 1, K 0), **window** (today's default: D the memory window, K 0), **read-ahead** (today's `?window=v0`: K the link's goodput x 10 s), **whole series** (K to the series' end; not called fill, which `docs/glossary.md` gives to the wire's run); no separate low-data preset (on demand covers it); the default stays **window**; a user-facing setting on the page, *Data usage*, its four choices in order of data used, one line each saying what it costs and gives, its choice kept by the browser; `?fill=0` and `?window=v0` removed or mapped to presets as the design says; `docs/glossary.md` defines the four names once; the test that records what each preset asks for, proving today's three behaviours unchanged, mutated; `scripts/gate.sh` green (say what it skipped); its status file | 12-11 20:00 |
| VIEW-DK-BUILD-REVIEW | 12-11 02:45 | VIEW-DK-BUILD done | a session that wrote neither: the presets reproduce today's behaviours (the recorded asks against the parent's), no other code names a mode, the setting works on a phone-sized page; then merged into `claude/release-v0` (`--no-ff`, the gate green on the merged tree); findings in its status file | 12-12 06:00 |
| KEEP-ARRIVALS-BUILD (the owner, 12-10: a frame that reaches the client is never wasted; KEEP-WHAT-ARRIVES found today's fill and window throw away what arrives after the jumped-to frame) | 12-11 02:45 | VIEW-DK-BUILD-REVIEW done | first, before any code (the owner, 12-11: keeping has a cost, and a simple behaviour may be right for what may be an edge case): from KEEP-WHAT-ARRIVES and the relay, how often a jump throws arrivals away and how many bytes are asked again per jump, per preset and link form (a reading, the rule written first), against what keeping costs (decode or cache work competing with the frame the reader waits for, memory, the eviction it forces); if the bytes asked again are small, stop here with the reading and keep today's behaviour. Otherwise, on a branch from `claude/release-v0`: every frame that arrives is kept within the budget of the current D and K, processed after the frame the reader waits for (decoded or coded as its place in the order says) and evicted only by the eviction order, never thrown away unread; a held frame is never asked again; tests for a jump in each preset, mutated; the bytes asked again per jump counted before and after on the relay (a reading, the rule first); its status file | 12-12 12:00 |
| KEEP-ARRIVALS-BUILD-REVIEW | 12-11 02:45 | KEEP-ARRIVALS-BUILD done | blind; findings in its status file; a fix row for a blocker | 12-12 18:00 |
| IMAGES-DEV-PROD-FIX (appended by IMAGES-DEV-PROD-REVIEW, 12-10: blocker B1; M1, m1, m2, n1) | 12-10 23:40 | — | `docs/queue/IMAGES-DEV-PROD.md` §Result corrected in place by `docs/queue/IMAGES-DEV-PROD-REVIEW.md` §Result, a dated correction line each, the old text kept: B1, item 10 and the plain words quote the owner's 2026-10-16 word in `docs/CLIENTS.md` ("We want two product clients"; the WASM client "is considered another product path. We keep them.") beside the 12-10 "one candidate per seam", say a dev-only answer reverses it and breaks compose's `CLIENT=wasm`, and recommend prod keeping `wasm` unless the owner reverses it; M1, items 1 and 9 name `client/viewer/check.mjs`'s `**/lab/**` route and what a dev web image changes for it; m1, `deploy/Containerfile.prebuilt`, `build-arm64.sh` and `compose.yml`'s `x-build` args; m2, which lab parameters the CSP lets a dev host honour; n1, `WTPACS_CC_TRACE` and `WTPACS_LOSS_TRACE`; `claude/images-dev-prod`'s `docs/lines/release.md` clause changed to match; nothing built; its status file | 12-11 12:00 |
| IMAGES-DEV-PROD-FIX-REVIEW (appended by IMAGES-DEV-PROD-REVIEW, 12-10) | 12-10 23:40 | IMAGES-DEV-PROD-FIX done | a session that wrote none of IMAGES-DEV-PROD, its review or its fix: B1 closed (the owner's 10-16 word quoted verbatim, the decision framed as a reversal), M1, m1, m2, n1 against `docs/queue/IMAGES-DEV-PROD-REVIEW.md`, nothing else changed; findings in its status file | 12-11 18:00 |
| MESSAGES-REVIEW-FIX (appended by MESSAGES-REVIEW-REVIEW, 12-10: blockers B1, B2; m1 to m5) | 12-10 18:20 | — | on `claude/messages-review`, `docs/design/api-v0.md` §9 corrected in place, a dated correction line each, the old text kept: B1, §9.2's jump diagram redrawn from `downloader.js` `serveWant`, `landed` and `ask` as `docs/queue/MESSAGES-REVIEW-REVIEW.md` states it (only the head asked while the ended run's records stand; the rest on the head's landing, one run only where the want ascends `askDepth` or more, else asks `askDepth` at a time), with M9's text checked against it; B2, M5 and §9.1's `stats()` row naming every reader that status file lists, and the route counts as moved, not kept; m1 to m5 as it states them; nothing built; its status file | 12-11 12:00 |
| MESSAGES-REVIEW-FIX-REVIEW (appended by MESSAGES-REVIEW-REVIEW, 12-10) | 12-10 18:20 | MESSAGES-REVIEW-FIX done | a session that wrote none of MESSAGES-REVIEW, its review or its fix: B1 closed (the jump diagram true against the code; re-run `docs/queue/MESSAGES-REVIEW-REVIEW/jump.mjs`), B2 closed (every `stats()` reader found by search named), m1 to m5, nothing else changed; findings in its status file | 12-11 18:00 |

## Briefs

### API-V0-D1

Decision (1) of `docs/design/api-v0.md` §For the owner, taken by the owner. On `claude/api-v0-d1` from `claude/release-v0`'s tip, merge
`--no-ff` the branches themselves, no porting: `claude/delete-fill-cancel` at `363632e45` (the downloader's `fill`, `cancel` and the
request generation; DELETE-FILL-CANCEL-FIX-REVIEW: no blocker) and `claude/delete-own-worker` at `7a5c4c600` (the consumer's own
Worker; DELETE-OWN-WORKER-REVIEW: no blocker). Both start from `claude/release-2026-12-04` and share `downloader.test.mjs` and
`dispatch-rig.ts` (the page's §3, *the cost*): resolve the conflicts so every test of both sides survives or is deleted by name with
its reason. Then, one commit each: DELETE-OWN-WORKER-REVIEW's M1 and M2; the page's §3 minors (lab rigs naming deleted options,
`client/README.md` on `opts.worker`, a `?tree=` arm booting two workers); the `fill: undefined` left in `view.js` and `view-worker.js`;
`ARCHITECTURE.md` §Messages listing the ten messages in and the replies out that remain. `recycleAtBytes` stays (decision 2). The gate
whole on the tip, nothing failing, its skips named; the viewer check and the contract rig (TS, WASM, WebSocket); the perf counts
against the parent. Nothing timed: no product path sent what is deleted.

### API-V0-D1-REVIEW

Blind. The merge resolutions read hunk by hunk against both probes and their reviews: nothing either probe kept on purpose lost (the
start's index −1 failure dropped by name, the AV1 decoders' chain check keyed on the index, a refused `connect` leaving no Worker).
The gate re-run on the tip. Two mutants of your own on what the merge resolved.

### API-V0-D3-CONFIG

Decision (4), option C2 of the page's §5, from `claude/api-v0-d1` once API-V0-D1 is done (the deleted keys gone first). A JSDoc type
naming every product key the downloader's `start` reads, each with its unit; one `configOf` grown from `refuseUnstartable` that
refuses an unknown key by name; the lab's keys (`survival` deadlines, `readMin`, `startOnNeed`, `recycleAtBytes`, `decoderWorker`,
`pixels`, the page's §5 list) accepted only from the lab's levers, listed beside the product's. The downloader no longer copies every
key into its `cfg`. A test per refusal, each mutated. `?opts` stays the lab's; the URL switches as they are (`?fill=0` and
`?window=v0` both stay). The viewer check, the contract rig and the gate whole on the tip.

### API-V0-D3-CONFIG-REVIEW

Blind. Every key the downloader reads at the tip is in the type or refused; every lab key a lab page or rig sends still reaches it
through the levers (run the lab's own unit tests, `lab/viewer/levers.test.mjs` and the rigs the gate runs); the refusal tests'
mutants re-run.

### API-V0-D2-PROBE

Decision (3), a probe, not a decision. On `claude/api-v0-d2` from `claude/release-v0`: first `tick` out (`git cherry-pick -x fa44282b1`
from `claude/delete-lab-hooks`, adapted if the tip moved); then option V2 of the page's §4, one commit: one lab door (the constructor's
`lab` and one `View.lab(kind, args)` carrying `ledger`, `check`, `cine`, `repaint`, `close`) in place of the five methods; then
`valueAt` out, one commit. After each commit the gate whole, what broke and why, as DELETE-LAB-HOOKS did (it found `ledger` and `check`
needed by the viewer check: a door must keep that check passing, not delete it). The product surface before and after, counted. Not
merged: the owner reads it.

### API-V0-D2-PROBE-REVIEW

Blind. Each commit's claim re-run; the door's callers in `lab/` and `client/viewer/check.mjs` all moved; nothing the product calls
went behind the door.

### VIEWER-REFUSALS

From the owner's reading of `client/viewer/viewer.js` lines 44 to 64: `lab` there holds the lab's levers, the transport and the page's
one refusal, and the checks are several `if (!lab.refused && …)` with a `try` around `dialOf`. Make it one block: the levers and the
transport under their own names, one function returning the dial or throwing the first refusal by name, one place that shows it and
stops. The same refusals, in the same order, with the same words (the viewer check and `crafted.mjs` read them). No behaviour change,
no await moved (the opening's overlap: this file's heading). Tests for each refusal already present stay green; mutate the order of
two checks and see a test fail, or add the test that does.

### VIEWER-REFUSALS-REVIEW

Blind. Every refusal string and its order before and after; the awaits' order unchanged; the viewer check on a dialling link and on
`?fill=0`.

### CLIENT-DOC-POINTERS

`docs/adr/frame-path.md` is now a map of where its sections moved (in `docs/client/`), and eight client files still point into it by
section (`grep -rln frame-path.md client`, among them `view.js`, `view-worker.js`, `consumer.js`). Repoint each at the section's new
home, one line each, by the map; a pointer whose section no longer exists is said in the status file, not guessed. Comments only; the
comment budget's script and the gate `--quick` green.

### CLIENT-DOC-POINTERS-REVIEW

Blind. Each new pointer opened and its section found saying what the line relies on.

### SINGLE-SERIES-PROBE

The owner asked whether the one-series host (no `?series=`: `client/viewer/head.js` opening `/series/metadata` and
`/wt/dev-transport.json`) is still needed; they think not. A deletion probe, commit by commit: the path in `head.js` and `viewer.js`
(the `list` link's hiding), what `deploy/server-start.sh` copies to the root for it, `deploy/check_equivalence.sh`'s uses, the
checks and lab pages that open `/` without `?series=`, the docs that describe it. After each commit the gate whole (with
`deploy/check_equivalence.sh` if it runs where you are; say so if not), what broke and why. The result: what the path still does that
nothing else does (Chesterton's fence), or that nothing is lost. Not merged: the owner decides.

### SINGLE-SERIES-PROBE-REVIEW

Blind. Each "nothing broke" re-run; every user of the root paths found by search, including `deploy/` and `lab/`.

### API-V0-CANDIDATES

Add to `docs/design/api-v0.md` §4 (and §8 where it is not decided there), as candidates with their options and what decides each,
labelled **read** or **theory**, nothing built (the owner: no structural change now unless a strong reason):

1. **One way to start a downloader.** The view's downloader is made, linked, started and dialled by the page (`View.dial`, static, so
   a dialling link dials before the view exists); the exact one is made and linked by the page (`connectExact`) but started and
   dialled by the view worker's `DownloaderClient.connect`. The Worker-making code is twice in `view.js`. The configs already differ
   in `viewer.js` (`startOf` and `connectExact`'s `opts`), so one page-side start could serve both. What it would change in the order
   of the exact one's dial.
2. **The first want computed by the page.** `viewer.js` imports `wantFrom` and `memoryWindow` from `controller.js` to compute the
   dial's first want, the controller's policy outside it; `View` could compute it from `meta`.
3. **The slice's wrap twice**: `(i + n) % n` in `View.show` and `Controller.show`.
4. **"fill" means three things**: the page's fill mode (`fillMode`, `fillMs`, `#fillSize`, the report's `fill`), the downloader's fill
   priority (`queue.fill` against `queue.ask`), and the `fill` command (gone with D1). Name the priority apart from the mode
   (`docs/glossary.md`: one concept, one name); options for its name, no rename built.

### API-V0-CANDIDATES-REVIEW

Blind. Each **read** claim against the code at the tip; each candidate's options honest about the cost (the overlap stays).

### API-V0-GATHER

When every review above is done (or its fix loop's), merge `--no-ff` into `claude/release-v0` the branches reviewed with no open
blocker: `claude/api-v0-d3` (which carries `claude/api-v0-d1`), `claude/viewer-refusals`, `claude/client-doc-pointers`,
`claude/api-v0-candidates`. Not the probes (`claude/api-v0-d2`, `claude/single-series-probe`): the owner reads them. The gate whole
on the tip; one line each in coordination §Decisions this week; `docs/lines/client.md` and `docs/lines/release.md` updated.
