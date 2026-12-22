# OPENJPH-C-ABI-REVIEW: findings

Blind review, 2026-12-22 21:20–22:10 UTC, of `claude/openjph-c-abi` at `4ea11248f` (draft PR 669 into `claude/release-v0`),
against the brief, its plan, the page `docs/decode/evidence/htj2k-binding.md` and the queue's §Reviews. This session wrote
none of the work.

**Verdict: one blocker (B1), in the page's text only; the code has none. Not merged (the row's output says not merged).
Fix rows OPENJPH-C-ABI-FIX and OPENJPH-C-ABI-FIX-REVIEW appended.**

## What was checked, and how

Fixtures: this cloud container (no timing was taken here), the committed rows of CI run 51166697996, 25 frames committed in
the repository and 48 generated here (`gen_frames.py`, OpenJPH 0.33.0 built natively from the pinned commit).

1. **The page was pushed before its rows.** Measured from git and the API. The page was committed at `ba4ed5242`
   (20:35:02 UTC) and pushed together with the workflow. Run 1 (51163357174, at `d03e1d773`) is marked "not counted": the
   `cabi` arm crashed on a detached heap view, so no times from it are usable. The counted run 2 (51166697996) is at
   `dc3f8878c` and was created at 20:51:13. The open counts were committed at `64d50aed2` (20:39). Between `ba4ed5242` and
   `dc3f8878c`, the protocol changed only in two places. The two branches' commits were pinned
   (`f70997681`, `0f9e7e204`), and the Read line names the arms as the harness writes them. No arm, set, round, throttle or
   rule changed.
2. **The build reproduces.** Measured. `inside.sh`'s OpenJPH step was run outside a container (`ojph.sh`) with the pinned
   emscripten 3.1.74 and node 18.20.3, both checked by sha256, cmake 3.31.6 from `requirements.txt`, and OpenJPH at
   `345a8bc`. It gives `openjph.js` `747cde54…` and `openjph.wasm` `7ff1a87e…`, bit for bit the committed bytes and the
   manifest's. The parent's committed bytes are `1ad0196b…` and `b0ced178…`, the same as `arms.sha256`. CI's gate at
   `dc3f8878c` is green in full: the decoders were rebuilt from their pins to the committed bytes, and the dispatch rig
   passed 755/755 over ts and 85/85 over wasm. The only skip is the allowed one. Commits after `dc3f8878c` change only
   docs and raw rows.
3. **Bit-exactness, rerun.** Measured, behaviour only. There are two parts.
   * From the committed rows: `frame.json` has 12 060 of 12 060 frames exact (one Chromium, 141.0.7390.37), and
     `frame-mutant.json` has 0 of 201. That matches the page.
   * A new differential run, `diffdecode.mjs`. Both builds go through this branch's `htj2k.js` (the parent by its embind
     path, the branch by the C ABI) in Node 22. It covers 50 codestreams: grey 8, 12 and 16-bit from 1×1 to 1000×777 with
     0, 2 and 5 decompositions; RGB 8 and 16-bit with and without the colour transform; signed 12 and 16-bit; and the
     contract's two frames. Each is decoded at levels 0 to 3, on the reused decoder and on a fresh one (`avoid`). Between
     frames come an empty codestream, a README's bytes and a half-truncated codestream.
   * Result: **800 of 800 outcomes equal**. 342 decoded with identical info, pixels (sha256), range, byteCount and route.
     458 were refused by both. The harness is not blind to differences: mutants C and D below give 373 and 304
     differences.
   * Limits: Node's V8, not a browser. These frames are not the six lab sets; the frame check covered those on CI.
4. **The new exports' mutants are killed.** Measured. Each mutant was rebuilt at the pins (`mutants.diff`).
   * A: `htj2k_decode` returns 0 when OpenJPH throws. Killed by the dispatch rig over ts: 2 checks fail ("undecodable, the
     product's build … reported (none)", "… neither arrives as a frame (0,1,2)"). The node tests pass it.
   * B: `FrameInfo`'s `componentCount` and `isSigned` swapped. Killed by `level.test.mjs`: it stops at the length check,
     "undecodable: … bytes for a header declaring …".
   * C: `htj2k_decode` ignores `level`. Killed by `level.test.mjs`, 3 checks fail.
   * D: `htj2k_range` returns min and max swapped. Killed by the dispatch rig: "range: the product's build takes a grey
     frame's range as it packs (59289..1310 …)". The node tests pass it.
   * The worker's own mutant (the heap view read before `_htj2k_encoded`) is killed by `htj2k.test.mjs`'s stand-in, as
     the page says. That stand-in kills none of A–D, by design.
5. **The sizes recompute.** Measured, gzip -6.
   * Glue 55 574 → 16 869 B, 14 526 → 5 149 gz. Module 259 546 → 246 943 B, 77 840 → 73 089 gz.
   * The page's figures are 6 B higher on every file. That is consistent with `gzip -c` storing the file name.
   * The open, from `open-counts-{par,cabi}.json`: the unique files to the first picture come to 170 947 → 157 003 B gz,
     and the page adds `client/viewer/index.html` (3 670 B gz, 11 680 raw). That gives **174.6 → 160.7 KB gz** and
     542.6 → 492.6 KB raw, as the page says. The page doesn't say the document is included (n2).
6. **The decode-time table recomputes.** `summary.mjs` on the committed `frame.json`, run with the page's Read line,
   prints `frame-summary.txt` byte for byte.
7. **Nothing outside the brief changed.** These files changed: the wrapper, `htj2k.js` and its test, `inside.sh`, the
   manifest and the built bytes, one line of `docs/decode/README.md` and one line of the build README, the page and its
   rows, `run.sh`, the workflow, `summary.mjs`'s `--aa` option and the line doc.
   * The workflow follows §Rules of this file: it is triggered by a push to this branch only, has
     `permissions: contents: read`, uses no secret and pins its actions by commit.
   * `comment_budget.sh` is ok.
   * `scripts/gate.sh --quick` stops at its prerequisites here: there is no `transport_wasm_bg.wasm`, because wasm-pack
     is not installed (`gate.log`). CI's full run, above, is the gate of record.
8. **A simpler form was looked for.** None that drops a part. The embind path in `htj2k.js` stays because the contract
   rig still runs npm's package. `built()` could return its range directly rather than through `rangeOf` (n3).

## Blocker

**B1. The page's "derived" chance argument is contradicted by its own rows, and it tilts the owner's choice.**

The page's Verdict says: "*Derived, not measured:* each of the 12 cells is a test whose band drops only the extremes of
ten A/A ratios, so a few cells resolved by chance on either side are expected". It adds that nothing in the change
touches OpenJPH's code or the wrapper's loops. The Result goes further: "plausibly chance across 12 tests".

* **Measured from the committed rows** (`chance.py`, `chance.txt`). The rule tests a *median of ten* ratios against the
  trimmed range of ten *single* A/A ratios, and a median rarely leaves that range. Two nulls were used. In the first,
  `cabi` and `parA` are exchanged within each round (all 1 024 swaps). In the second, all three arms are exchanged
  within each round (20 000 draws). Either way, the expected number of resolved cells out of 12 is **0.47 / 0.44**, and
  **0.27 / 0.27** on the slow side. Observed: 3 resolved, 2 of them slow. Under a Poisson approximation, two or more
  slow cells by chance has a probability of about 0.03 (*derived*).
* **Theory, from the builds.** The wrapper's source loops are unchanged, but their compiled body is not. These are
  local `--profiling-funcs` builds of both sources, at the same flags otherwise. The parent has `readHeader` (10 606 wat
  lines) and `decodeLevel` (12 135). The branch inlines both into `HTJ2KDecoder::decode` (22 779). So code layout and
  register allocation in the per-line clamp-and-interleave loop can differ. The added cost from exceptions is one
  `invoke_vii` a frame, which is negligible. This is a candidate mechanism, not a measured one.

The verdict "not adopted as is" stands. What has to change is the sentence the owner decides on: two slow cells are
unlikely to be chance under this rule.

The fix is OPENJPH-C-ABI-FIX:
* Correct the sentence in place, as `docs/adr/disk-access.md` §2 does, with the computation committed beside the rows.
* Name the compiled-body difference as theory.
* Restate the owner's choice: 13.9 KB gz on every first HTJ2K open, against a likely 1–2.5 % slower decode on two of
  six sets.

## Minor, and nits (no blocker)

* **m1.** Mutants A and D (a refused codestream reported as decoded; the range swapped) are killed only by the browser
  dispatch rig. `scripts/gate.sh --no-browser` passes both. A node check would close that: an empty codestream must
  throw, and `grey-16.j2c`'s range must equal `finish()`'s.
* **m2.** Five lab tools still call embind on the product's build. The page names them. Each would fail loudly at
  `new M.HTJ2KDecoder()` on this tree, so no line of the work ledger should send a row to them without a note.
* **n1.** `FrameInfo`'s width could be enforced by the type: `static_assert(sizeof(FrameInfo) == 24)` beside the
  comment that asks for it.
* **n2.** The open's totals include the document (3.7 KB gz), but the page doesn't say so. Also, `htj2k.js` was counted
  at `d03e1d773`, 51 B gz lighter than the tip. No figure changes at one decimal.
* **n3.** In `built()`, `rangeOf` is a closure over values already read. Returning the range would be simpler.
* **n4** (pre-existing, outside this change). Both builds link OpenJPH's encoder: `ojph_encode_codeblock64` and `32`
  are about 21 600 wat lines. That may be waste the module carries; it is not measured here.

The line doc (`docs/lines/codecs.md`) is updated in the fix row, because the branch is not this row's to push.

## For the owner, in plain words

The change does what it says. Every frame decodes to the same pixels: on the lab's 12 060 frames, and on 800 more
decodes tried here, including broken frames, which both versions refuse alike. The build reproduces exactly, and
deliberately broken copies of the new code are caught by the tests. The page is also right that it saves 13.9 KB
(gzipped) on a first HTJ2K visit.

One sentence needs correcting. The page says the two slower results "are expected by chance". Its own data says
otherwise: if the two versions were truly the same speed, this test would flag fewer than one of the twelve cases on
average, and two slower ones would happen about 3 times in 100. A likely reason is that the compiler laid out the
decoding loop differently. The real choice is therefore 14 KB less on every first visit against a decode that is
probably 1–2.5 % slower on some image types. The page's own rule says not to adopt it as is until you decide.
