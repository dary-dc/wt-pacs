state: done
started: 2026-12-06 01:42 UTC
heartbeat: 2026-12-06 01:47 UTC
by: CY7K4CYw
outputs: claude/us-element at 9b910f552 (from main ab2cc0fb0), no PR (the row names none); docs/lines/codecs.md here at 4945f2189; HW-CLIP-KIT appended at 3aa4d5ea1
## Resume
Done 2026-12-06 01:47 UTC. Nothing left to resume. HW-CLIP-KIT (cloud) builds protocol A's owed tools; HW-WEBCODECS-CLIP now needs it too.

## Result

1. **Named**: *element playback* in `docs/glossary.md` (not "native"), on `claude/us-element`.
2. **Decisions corrected in place**: the 2026-11-02 and 2026-11-10 WebCodecs decisions live in this branch's `docs/lines/codecs.md`
   (not on `main`'s copy): both now say they hold for DBT, and that ultrasound explores element playback beside `prefer-hardware`.
3. **The direction** (`docs/design/us-element.md`): the three paths drawn; a table of what each gives and loses; the standards quoted
   at their sources, opened 2026-12-06. One correction to `V0-INVENTORY.md` §3: PS3.6 2026e does not stop at HEVC Main 10; its
   *video* syntaxes do (JPEG XL `.4.110`-`.112` and HTJ2K `.4.201`-`.204` follow). No AV1 syntax either way.
4. **Two phone protocols pre-registered** (§5 = HW-WEBCODECS-CLIP, §6 = ELEMENT-CLIP-PHONE): fixtures `uscine_crc1`-`3` in a lossless
   and a Q 8 G 8 8-bit 4:2:0 form, `usb_cine_long` as function only; ABBA / E W W E, verdict rules fixed before any run; logcat
   as the only proof of hardware. Owed tools named: the lossy 4:2:0 form and the probe's clip mode (HW-CLIP-KIT), the element
   probe (FMP4-WT and ELEMENT-STEP's `lab/element/`).
5. **Two risks found** (theory): the clips' odd height (421) in 4:2:0; a lossy 4:2:0 stream may predict chroma from luma, so
   chroma can leave neutral and the grey check (R = G = B = Y) fail. Protocol A decides both.
6. **Checked**: `scripts/check_links.py` 0 unresolved and its test, the comment budget. `gate.sh --quick --no-browser` stopped at
   its prerequisites (no `client/transport/wasm/pkg` in this container); docs only, nothing else ran. Nothing measured here.

**For the owner, in plain words.** Today a clip is decoded by software inside the page, which hands us every pixel, so we can
check it and do window and level at full depth. Two other ways reach the phone's hardware decoder. Asking WebCodecs to prefer
hardware keeps our drawing; on one phone, at a small size, a grey picture coded as colour with neutral tint came back exact. The
browser's video element (now called *element playback*) plays the clip itself: we hand it the bytes and it decodes, converts and
draws, so we never see the pixels and cannot prove what is on screen; window and level become an 8-bit filter. No standard forbids
this for a clip on a phone and none approves it (DICOM has no AV1 at all), so the view stays a labelled preview and the exact frame
the only quality claim. Two phone runs are now written down before anyone runs them: does the hardware decode a whole clip exactly
and on time, and does the element play it in hardware without dropping frames, and which shows the first picture sooner. Two small
tools must be built first; a cloud row for them is queued.
