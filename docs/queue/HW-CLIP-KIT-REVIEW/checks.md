# HW-CLIP-KIT-REVIEW: what was run, 2026-12-06

Container: 4 cores, headless Chromium 158 (Playwright's build), software decode only; fixtures `uscine_crc1`-3 (552 x 421, 21, 25
and 28 frames, grey, 8-bit), fetched by `lab/av1/fetch_data.py`. Code: `claude/us-element` `2b42b84f8`, a fresh worktree.

## The dry run, re-run

`BUILD=ingest/.build DATA=target/data lab/devices/hwclip.sh dry uscine_crc1 uscine_crc2 uscine_crc3`:

* first try: `ingest/tools.sh` built aom, then stopped at dav1d: meson, `ERROR: prefix value 'ingest/.build/dav1d' must be an
  absolute path` (output hidden by `>/dev/null`; seen by running the line by hand). A second run then saw `aomenc` and skipped the
  build, so the forms would have failed on the missing `payload/libdecode.so`. Finding B1.
* with `BUILD` absolute: green in 5 min 41 s, the same counts as the kit's rows (296 L and 296 V frames judged exact on the
  stand-in arm, 0 of 876 paced frames late, V's chroma 128 in every software frame). Summaries: `dry-rerun-*.summary.json`.

## The RGB branch, forced (measured, headless, software frames)

`hwclip-worker.js` patched locally (not committed) to read every frame with `copyTo(buf, {format: "RGBA"})`, then
`hwclip.py run dry ... --rounds 1 --query hardware=no-preference`, all three clips:

| the stream's colour description | L frames exact (R against the source) | largest step | samples off |
| --- | --- | --- | --- |
| none (today's forms: `fullRange` true, matrix, primaries, transfer null) | 0 of 148 per arm | 20 | 43.2-43.7 % a frame |
| BT.709 primaries, transfer and matrix, full range (ingest patched locally, `uscine_crc1` only) | 42 of 42 per arm | 0 | 0 |

Without a description, R = round((Y - 16) x 255 / 219), clamped (read off one frame: 23 -> 8, 113 -> 113, 238 -> 255): the
conversion takes the frame as limited range although it reports `fullRange: true`. Finding B2. Summaries:
`rgba-readback-*.summary.json`.

## The phone path through a stand-in adb

`fake-adb` answers `get-state`, `reverse`, `logcat` (a software decoder line every 0.2 s, stamped as `-v epoch`), `getprop`,
`dumpsys package` and `dumpsys battery`, and opens headless Chromium on `am start`'s URL.
`echo | ADB=fake-adb ROUNDS=1 OUT=target/hwclip-fake lab/devices/hwclip.sh phone uscine_crc1`: green. The intent's URL kept its
`&` (`?rounds=1&mutate=plane`), the battery read 31.2 C each round, every run named `c2.android.av1.decoder`, so every round
read *not hardware* and the verdict *no hardware round*. Summary: `fake-adb-run.summary.json`. Not tested by it: a real phone,
Chrome's own intent handling, real log lines.

## Mutants

Reading (`hwclip.py`, against `hwclip_test.py`), this session's own twelve: killed: lead of 3 periods; fed late at 2 periods;
the first frame counted; software names ignored; the run's window open-ended; exactness ignored; the window 5 s past the run's
end. **Survived**: the late threshold at 2 % (the 1 % edge is not tested); non-hardware rounds counted beside hardware ones;
`OMX.google.*` not software; the `missing` count dropped.

Page (`hwclip.js`, `hwclip-worker.js`, against `hwclip.sh dry`'s `software` claims, one round of `uscine_crc1`): killed: V's
reference the hardware arm's run; L judged against the next frame. **Survived**: the paced run fed at a third of the rate (124 of
124 frames late, every claim green); the paced run's key flags wrong after the first loop (`k % g` in place of `(k % n) % g`).

Ingest (`ingest.py`, against `lossy_test.py`): killed: 10-bit following `--grey8 420`; `--grey8 420` ignored; limited range;
`--monochrome` dropped. Survived: the Python shape check of the decoded planes removed (the refusal of non-neutral chroma
is held by `decode.cpp`'s -3, which no test data reaches).
