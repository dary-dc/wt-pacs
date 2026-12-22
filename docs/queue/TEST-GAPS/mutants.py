"""TEST-GAPS: the planted mutants. Each replaces `old`, which occurs once in `file`, by `new`.
`focus` is the brief's part; `harm` what a reader would suffer if the mutant shipped. Suites: mutate.py."""

M = []


def m(id, focus, suite, file, old, new, harm):
    M.append(dict(id=id, focus=focus, suite=suite, file=file, old=old, new=new, harm=harm))


# ---------------------------------------------------------------- server and the wire it shares
m("S01", "identity", "envelope", "common/frame-envelope/src/lib.rs",
  "head[4..].copy_from_slice(&display_index.to_be_bytes());",
  "head[4..].copy_from_slice(&display_index.wrapping_add(1).to_be_bytes());",
  "every frame arrives under its neighbour's index: the wrong slice painted")
m("S02", "integrity", "envelope", "common/frame-envelope/src/lib.rs",
  "if len < INDEX_LEN || len > MAX_FRAME_LEN {",
  "if len < INDEX_LEN {",
  "a client allocates whatever length a stream declares")
m("S03", "order", "server", "server/src/transport/pipeline.rs",
  "self.link.send_frame(frame, body, ask).await",
  "self.link.send_frame(frame, body, !ask).await",
  "asked frames ranked as fill frames: a jump waits behind the fill")
m("S04", "order", "server", "server/src/transport/planner.rs",
  "let after = fill.unserved_from(frame + 1);",
  "let after = fill.unserved_from(frame + 2);",
  "a fill skips every other frame: slices never arrive")
m("S05", "order", "server", "server/src/transport/planner.rs",
  "if !(self.fill_resumes && matches!(ask, Command::Frame(_))) {\n                self.fill = None;\n            }",
  "",
  "an ask no longer ends the running fill")
m("S06", "re-asks", "server", "server/src/transport/planner.rs",
  "} else if from > to || to >= frames {",
  "} else if from > to || to > frames {",
  "a fill one past the series is accepted, not refused")
m("S07", "cancel", "server", "server/src/transport/planner.rs",
  "Command::EndStream => continue,",
  "Command::EndStream => return Ok(Step::End),",
  "end_stream ends the whole session")
m("S08", "session", "server", "server/src/transport/server.rs",
  "Ok(Some(FodMsg::FrameError { .. })) => return ControlFlow::Continue(()),",
  "Ok(Some(FodMsg::FrameError { .. })) => return ControlFlow::Break(()),",
  "a client's frame_error stops the server reading asks")
m("S09", "session", "server", "server/src/transport/server.rs",
  "Ok(None) => return ControlFlow::Break(()),",
  "Ok(None) => return ControlFlow::Continue(()),",
  "a client's goodbye never ends the reader")
m("S10", "integrity", "server", "server/src/media/read_path.rs",
  "Some((s, missed)) if s == span => {",
  "Some((s, missed)) if s.len == span.len => {",
  "a fill sends the prefetched frame's bytes for another frame of the same length")
m("S11", "integrity", "server", "server/src/media/read_path.rs",
  "store.read_at_blocking(&mut buf[from..span.len as usize], span.offset + from as u64)?;",
  "store.read_at_blocking(&mut buf[from..span.len as usize], span.offset)?;",
  "a frame partly in the page cache is completed from its own start: wrong bytes")
m("S12", "identity", "server", "server/src/media/read_path.rs",
  "self.slots.iter().position(|s| s.key == Some(span))",
  "self.slots.iter().position(|s| s.key.map(|k| k.len) == Some(span.len))",
  "an ask is served another frame's bytes of the same length")
m("S13", "integrity", "server", "server/src/media/read_path.rs",
  "slots[s].filled += n;",
  "slots[s].filled = n;",
  "a ring read in two parts loses count: a frame sent with a hole")
m("S14", "integrity", "server", "server/src/media/read_path.rs",
  "let at = span.offset + self.filled as u64;",
  "let at = span.offset;",
  "a ring read's tail is read from the frame's start: wrong bytes")
m("S15", "integrity", "server", "server/src/media/frame_pool.rs",
  "Bytes::from_owner(Pooled(buf, self)).slice(..len)",
  "Bytes::from_owner(Pooled(buf, self))",
  "a reused buffer's old bytes sent after the frame")
m("S16", "cache key", "server", "server/src/media/series_tree.rs",
  "        open.get(name).filter(|held| held.file == file).and_then(|held| held.store.upgrade())\n    }",
  "        open.get(name).and_then(|held| held.store.upgrade())\n    }",
  "a series written again is served from the old file while a session holds it")
m("S17", "integrity", "server", "server/src/transport/websocket.rs",
  "let chunk = body.slice(at..body.len().min(at + CHUNK));",
  "let chunk = body.slice(at..body.len().min(at + CHUNK - 1));",
  "the WebSocket drops a byte every chunk")
m("S18", "identity", "server", "server/src/transport/link.rs",
  "let msg = FodMsg::FrameError { frame_index: frame, reason };",
  "let msg = FodMsg::FrameError { frame_index: frame + 1, reason };",
  "a refusal names the next frame: the wrong one fails, the refused one hangs")
m("S19", "re-asks", "server", "server/src/transport/server.rs",
  "frame_in_range(frame, frames).ok()?;\n            Some(Command::Frame(frame))",
  "Some(Command::Frame(frame))",
  "an out-of-range opening ask is taken (the planner refuses it later)")
m("S20", "session", "server", "server/src/transport/server.rs",
  "stopped || (gone && closed)",
  "stopped || gone",
  "a session the server broke is logged as the client's close")
m("S21", "integrity", "envelope", "common/fod/src/lib.rs",
  "let body = bytes.get(4..4 + len).context(\"FodMsg truncated\")?;",
  "let body = bytes.get(4..).context(\"FodMsg truncated\")?;",
  "a message's length prefix ignored by the framed decoder")
m("S22", "session", "server", "server/src/transport/link.rs",
  "Duration::from_secs(2), async {",
  "Duration::from_millis(0), async {",
  "a session's last frames get no grace before the connection goes")

# ---------------------------------------------------------------- client
DL = "client/transport/downloader.js"
m("C01", "integrity", "js", "client/decode/decoder.js",
  "if (got === want) return { ...r, exact: true };",
  "return { ...r, exact: true };",
  "a frame that fails its digest is shown as exact")
m("C02", "integrity", "js", "client/decode/decoder.js",
  "if (second === want) return { ...again, exact: true, mismatchOn: r.route };",
  "return { ...again, exact: true, mismatchOn: r.route };",
  "a frame that fails its digest twice is shown as exact")
m("C03", "identity", "js", "client/decode/decoder.js",
  "const want = digests?.[m.index];",
  "const want = digests?.[m.index + 1];",
  "each frame checked against its neighbour's digest")
m("C04", "identity", "js", "client/decode/decoder.js",
  "    index: m.index,\n    pixels,",
  "    index: m.index ^ 1,\n    pixels,",
  "decoded pixels handed on under another frame's index")
m("C05", "integrity", "js", "client/transport/cache.js",
  "if (file.length > DIGEST && new DataView(file.buffer).getBigUint64(bytes.length) === digest(bytes)) return bytes;",
  "if (file.length > DIGEST) return bytes;",
  "a corrupt kept frame is served from the cache")
m("C06", "cache key", "js", "client/transport/cache.js",
  "if (kept !== identity) {",
  "if (kept === null) {",
  "a series re-ingested under another identity keeps the old frames")
m("C07", "cache key", "js", "client/transport/cache.js",
  "if (has(i)) return writing;",
  "",
  "a frame kept twice")
m("C08", "cache key", "js", "client/transport/cache.js",
  "if (current()) listed.add(i);\n      else await dir.removeEntry(String(i)).catch(() => {});",
  "listed.add(i);",
  "a frame dropped while its write waited is kept after all")
m("C09", "cache key", "js", "client/transport/cache.js",
  "if (listed.delete(i)) await dir.removeEntry(String(i)).catch(() => {});",
  "listed.delete(i);",
  "a dropped frame stays on disk and is read on the next visit")
m("C10", "cache key", "js", "client/transport/cache.js",
  "const named = String(digest(new TextEncoder().encode(identity)));",
  "const named = String(digest(new TextEncoder().encode(key)));",
  "the cache names a series by its URL alone: re-ingested frames stale")
m("C11", "cache key", "js", "client/viewer/dial-link.js",
  "identity: canonical([m.frameCount, m.digests ?? m.lossy, m.sourceFingerprint])",
  "identity: canonical([m.frameCount, m.digests ?? m.lossy])",
  "a lossy series re-ingested from another source keeps the old frames")
m("C12", "cache key", "js", "client/viewer/dial-link.js",
  "identity: canonical([m.frameCount, m.digests ?? m.lossy, m.sourceFingerprint])",
  "identity: canonical([m.frameCount, m.digests, m.sourceFingerprint])",
  "a lossy series coded at another Q or G keeps the old frames")
m("C13", "integrity", "js", DL,
  "if (copy && (exact === true || exact === \"unchecked\")) toCache(index, copy, false);",
  "if (copy) toCache(index, copy, false);",
  "a frame that failed its digest is kept and served on the next visit")
m("C14", "re-dial", "js", DL,
  "      await connect();\n      reaskOwed();",
  "      await connect();",
  "after a re-dial the asks in flight are never asked again")
m("C15", "re-dial", "js", DL,
  "for (const [i, rec] of [...records]) if (rec.state === \"wire\") fail(i, reason, true);",
  "",
  "a lost session's owed asks never fail: the view waits forever")
m("C16", "re-dial", "js", DL,
  "if (!next || ep !== epoch || resuming || !session) return void next?.close();",
  "if (!next || resuming || !session) return void next?.close();",
  "a recycle that crossed a re-dial adopts a second session")
m("C17", "re-asks", "js", DL,
  "if (rec?.state !== \"wire\") return;",
  "if (!rec) return;",
  "a frame's second copy decoded again")
m("C18", "re-asks", "js", DL,
  "  const bytes = await cache.read(index);\n  if (records.get(index) !== rec) return;",
  "  const bytes = await cache.read(index);",
  "a cache read of a frame forgotten meanwhile is delivered")
m("C19", "re-asks", "js", DL,
  "  const s = await live().catch(() => null);\n  if (records.get(index) !== rec) return;",
  "  const s = await live().catch(() => null);",
  "a frame forgotten while the session came back is asked anyway")
m("C20", "re-asks", "js", DL,
  "if (rec.attempts >= ATTEMPTS)",
  "if (rec.attempts > ATTEMPTS)",
  "one decode attempt more than the bound")
m("C21", "identity", "js", DL,
  "if (index >= F) return prefixes.has(index - F)",
  "if (index > F) return prefixes.has(index - F)",
  "a level series' first rest taken as a prefix")
m("C22", "integrity", "js", DL,
  "bytes.set(rest.bytes, head.length);",
  "bytes.set(rest.bytes, head.length - 1);",
  "a level frame joined one byte short")
m("C23", "order", "js", DL,
  "for (let j = takenOn(i) ? i : key; j < Math.min(key + g, cfg.frameCount); j++) out.push(j);",
  "for (let j = i; j < Math.min(key + g, cfg.frameCount); j++) out.push(j);",
  "a group decoded from mid-group without its keyframe")
m("C24", "order", "js", DL,
  "for (const i of unsent.slice(0, Math.max(0, cfg.askDepth - owed))) {",
  "for (const i of unsent.slice(0, Math.max(0, cfg.askDepth))) {",
  "asks past their depth while others are owed")
m("C25", "re-dial", "js", DL,
  "if (!proved && !session.stats().closed) return false;",
  "if (!proved) return false;",
  "a closed session is not re-dialled: its asks fail")
m("C26", "re-dial", "js", DL,
  "if (ep === epoch && !lost(e?.name === \"FrameTimeoutError\")) {",
  "if (ep === epoch && !lost(true)) {",
  "any refused ask re-dials the session")
m("C27", "session", "js", "client/transport/consumer.js",
  "if (!w) return void (this.#delivered.has(index) || this.#onError({ frameIndex: index, reason, lost }));",
  "if (!w) return;",
  "a fill frame's failure is swallowed")
m("C28", "cancel", "ts", "client/transport/ts/frame-session.ts",
  "    if (fill && owed) {",
  "    if (fill) {",
  "a frame an ended fill still sends is delivered as if owed")
m("C29", "session", "ts", "client/transport/ts/frame-session.ts",
  "if (fill) for (const index of fill.pending) fill.onError(index, this.closedReason);",
  "",
  "a lost session drops what its fill owed without naming it")
m("C30", "integrity", "ts", "client/transport/ts/frame-session.ts",
  "if (!(await fillTo(reader, buf, len - 4))) return { ok: false, index, lost: `truncated: ${buf.length} of ${len - 4} bytes` };",
  "await fillTo(reader, buf, len - 4);",
  "a truncated frame delivered as whole")
m("C31", "integrity", "ts", "client/transport/ts/frame-session.ts",
  "if (body.filled < len - 4) return",
  "if (body.filled < 1) return",
  "a truncated frame delivered as whole (the BYOB reader)")
m("C32", "session", "ts", "client/transport/ts/frame-session.ts",
  "if (env.index >= 0) this.failWaiter(env.index, env.lost);",
  "",
  "a frame cut mid-stream waits for its timeout")
m("C33", "cancel", "ts", "client/transport/ts/frame-session.ts",
  "    this.fill = null;\n    await this.sendFod({ op: \"end_stream\" });",
  "    await this.sendFod({ op: \"end_stream\" });",
  "an ended fill's frames still delivered")
m("C34", "integrity", "js", "client/view/controller.js",
  "if (info.exact !== true) failed = info.exact === false",
  "if (info.exact === false) failed = info.exact === false",
  "an unchecked frame shown as the exact one")
m("C35", "identity", "js", "client/view/controller.js",
  "      else if (this.#asked.get(i) === slice) {",
  "      else {",
  "an exact frame held after its slice was asked again")

# ---------------------------------------------------------------- ingest
R = "ingest/receiver/src/lib.rs"
m("I01", "verification", "ingest", "ingest/receiver/src/study_db.rs",
  "got.hash == row.hash && xxh3_64(&got.bytes) == row.hash && got.series == row.series",
  "got.hash == row.hash && got.series == row.series",
  "a stored row whose bytes changed passes verification")
m("I02", "verification", "ingest", "ingest/receiver/src/study_db.rs",
  "current(&db, *level, uid)?.is_none(),",
  "true,",
  "a removed row that reads back passes verification")
m("I03", "verification", "ingest", "ingest/receiver/src/study_db.rs",
  "recorded || stored.is_none(),",
  "true,",
  "an addition overwrites a stored instance")
m("I04", "verification", "ingest", "ingest/receiver/src/study_db.rs",
  "stored.is_some_and(|r| r.hash == g.hash),",
  "stored.is_some(),",
  "an addition with another exam or series group is taken")
m("I05", "verification", "ingest", R,
  "xxh3_64(&group.bytes) == group.hash,",
  "true,",
  "a group that reads back changed from disk is stored")
m("I06", "verification", "ingest", R,
  "header.unit == named.unit && header.revision == named.revision,",
  "header.unit == named.unit,",
  "a package whose header and name disagree on the revision is taken")
m("I07", "verification", "ingest", R,
  "Seen::New { last } if header.revision == last + 1 => {}",
  "Seen::New { last } if header.revision > last => {}",
  "a revision gap is taken")
m("I08", "verification", "ingest", R,
  "        hash == bundle.hash,\n        \"the bundle reads back",
  "        true,\n        \"the bundle reads back",
  "a bundle that reads back changed is served")
m("I09", "verification", "ingest", R,
  "        frames == declared,",
  "        true,",
  "a bundle with fewer frames than its instances is served")
m("I10", "integrity", "ingest", "ingest/receiver/src/merge.rs",
  "let source = if *is_added { &new_list } else { &old_list };",
  "let source = if *is_added { &old_list } else { &new_list };",
  "a merged series' digests belong to other frames")
m("I11", "integrity", "ingest", "ingest/receiver/src/merge.rs",
  "(\"min\", i64::min as fn(i64, i64) -> i64), (\"max\", i64::max)",
  "(\"min\", i64::max as fn(i64, i64) -> i64), (\"max\", i64::min)",
  "a merged series' min and max wrong: the default window wrong")
m("I12", "verification", "ingest", "common/series-bundle/src/format.rs",
  ".filter(|&end| offset >= data_base as u64 && end <= file_len);",
  ".filter(|&end| end <= file_len);",
  "a frame index pointing into the header is served")
m("I13", "integrity", "ingest", "ingest/receiver/src/merge.rs",
  "        if is_added && merged_before {\n            old.take(n);\n        }",
  "",
  "a group added again shifts every later frame")
