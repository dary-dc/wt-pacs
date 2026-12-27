"""TEST-GAPS-2: the planted mutants, on lines aa8e4958e...f85ee6319 adds. Each replaces `old`, which occurs once in `file`, by `new`.
`focus` is the part; `harm` what a reader would suffer if the mutant shipped. Suites: mutate.py."""

M = []


def m(id, focus, suite, file, old, new, harm):
    M.append(dict(id=id, focus=focus, suite=suite, file=file, old=old, new=new, harm=harm))


# ---------------------------------------------------------------- server
m("S01", "admission", "server", "server/src/transport/server.rs",
  "let _admitted = admitted;\n                #[cfg(feature = \"lab-levers\")]",
  "drop(admitted);\n                #[cfg(feature = \"lab-levers\")]",
  "a QUIC session's place is given back at once: the bound on sessions counts nothing and one client can hold the host")
m("S02", "admission", "server", "server/src/transport/server.rs",
  "if !incoming.remote_address_validated() && sessions.admission.crowded(peer.ip()) {",
  "if !incoming.remote_address_validated() && false {",
  "a crowded server asks no dial to prove its address: forged sources take the places readers need")
m("S03", "admission", "server", "server/src/transport/admission.rs",
  "if open.in_all >= limits.max_sessions || crowded",
  "if open.in_all > limits.max_sessions || crowded",
  "one session past the bound in all is admitted")
m("S04", "session", "server", "server/src/transport/server.rs",
  "Ok(None) => Command::EndSession,",
  "Ok(None) => return ControlFlow::Break(()),",
  "a page's goodbye no longer ends its fill: the old session keeps streaming beside the page's next one")
m("S05", "session", "server", "server/src/transport/server.rs",
  "        endpoint.close(STOPPING.into_inner().try_into()?, b\"server stopping\");\n",
  "",
  "a stopping server tells no reader: every viewer hangs to the idle timeout instead of redialling")
m("S06", "session", "server", "server/src/transport/server.rs",
  "let mut config = quinn::EndpointConfig::new(Arc::new(reset));",
  "let mut config = quinn::EndpointConfig::default();",
  "after a restart the old sessions are not reset: each reader stalls to its idle timeout")
m("S07", "order", "server", "server/src/transport/planner.rs",
  "self.exact_from.is_some_and(|n| *f >= n)",
  "self.exact_from.is_some_and(|n| *f > n)",
  "an ask for the first exact frame ends the running fill: the series' remaining slices never arrive")
m("S08", "order", "server", "server/src/transport/link.rs",
  "(false, Some(_)) => take_priority(&mut self.fills).saturating_sub(EXACT_BAND),",
  "(false, Some(_)) => take_priority(&mut self.fills),",
  "beside an exact file the fill outranks the exact asks: the diagnostic frame waits behind the fill")
m("S09", "read", "server", "server/src/transport/server.rs",
  "Planner::new(n + exact.unwrap_or(0))",
  "Planner::new(n)",
  "every exact frame is refused as out of range: the reader never gets the exact series")
m("S10", "read", "server", "server/src/transport/pipeline.rs",
  "exact.as_mut().filter(|_| frame >= n)",
  "exact.as_mut().filter(|_| frame > n)",
  "the first exact frame is read from the view's file: its session panics or is sent the wrong bytes")
m("S11", "read", "server", "server/src/media/read_path.rs",
  "Err(_) if named != span => Ok((None, Vec::new())),",
  "Err(_) if named == span => Ok((None, Vec::new())),",
  "a seek's abandoned read fails the session: the reader loses the frame it asked for instead")
m("S12", "read", "server", "server/src/media/read_path.rs",
  "if !abandoned {\n                        return Err(err);",
  "if abandoned {\n                        return Err(err);",
  "a tile ask fails on an abandoned read, and a failed ring read is passed over silently")
m("S13", "admission", "server", "server/src/transport/websocket.rs",
  "let admitted = if sessions.websocket_behind_proxy {",
  "let admitted = if !sessions.websocket_behind_proxy {",
  "a direct WebSocket takes no place, and behind a proxy every reader shares the proxy's address bound")
m("S14", "admission", "server", "server/src/transport/websocket.rs",
  "let Some((upgraded, url, _reader_place)) =",
  "let Some((upgraded, url, _)) =",
  "behind a proxy a reader's place is given back at the upgrade: WebSocket sessions are unbounded")
m("S15", "bound", "server", "server/src/transport/websocket.rs",
  "set_tcp_user_timeout(Some(USER_TIMEOUT))",
  "set_tcp_user_timeout(None)",
  "a dead WebSocket reader holds its session and place for the kernel's ~15 minutes, not 30 s")
m("S16", "session", "server", "server/src/transport/websocket.rs",
  "        tokio::task::yield_now().await;\n",
  "",
  "a reader's Close waits behind the server's writes: a gone page's fill keeps being read and sent")
m("S17", "bound", "server", "server/src/transport/websocket.rs",
  "    response.headers_mut().insert(CONNECTION, HeaderValue::from_static(\"close\"));\n",
  "",
  "a report's connection stays open and holds its admission place past its request")
m("S18", "reports", "server", "server/src/transport/reports.rs",
  "due.insert(client_of(peer), at + EACH);",
  "due.insert(client_of(peer), now + EACH);",
  "no rate per address: one address spends the day's cap and readers' reports after it are lost")
m("S19", "reports", "server", "server/src/transport/reports.rs",
  "                day.bytes += bytes;\n",
  "",
  "the day's cap is never reached: reports grow the disk without bound")
m("S20", "reports", "server", "server/src/transport/reports.rs",
  "file.write_all(format!(\"{}\\n\", line.text).as_bytes())",
  "file.write_all(line.text.as_bytes())",
  "reports written with no line break: the day's file no longer parses, every report in it lost")

# ---------------------------------------------------------------- client
m("C01", "exact", "js", "client/view/controller.js",
  "    if (this.#failedChecks.has(k)) return void (this.#count(f.info), f.ack?.());\n",
  "",
  "a frame withheld for a failed check is stored again when it (or its slice's level picture) arrives again, and may be painted")
m("C02", "exact", "js", "client/view/controller.js",
  "    if (k !== i) this.store.drop(i);\n    for (const j of new Set([k, i])) {",
  "    for (const j of new Set([k, i])) {",
  "a slice whose whole frame failed its check keeps its level picture in the store, shown for a frame withheld")
m("C03", "exact", "js", "client/view/controller.js",
  "await this.client.requestFrame(this.#n + i);",
  "await this.client.requestFrame(i);",
  "the lossless press asks the lossy view frame, not the exact entry n + i: no lossless picture ever comes")
m("C04", "exact", "js", "client/transport/downloader.js",
  "digests: [...Array(from).fill(null), ...digests]",
  "digests: [...Array(from - 1).fill(null), ...digests]",
  "each exact frame checked against its neighbour's digest")
m("C05", "identity", "js", "client/transport/downloader.js",
  "for (let j = key; j < index; j++) {",
  "for (let j = key + 1; j < index; j++) {",
  "a replaced decoder re-decodes a group without its keyframe: the inter frames after it decode against nothing")
m("C06", "identity", "js", "client/transport/downloader.js",
  "return void (isReference(m.index) || records.delete(m.index));",
  "return void records.delete(m.index);",
  "a frame decoded again as its group's reference is forgotten at its ack, and the later frame waiting on it is stranded")
m("C07", "identity", "js", "client/paint/paint-worker.js",
  "const sized = cached.frame?.width === width && cached.frame?.height === height;",
  "const sized = cached.frame?.width === width;",
  "a frame of a new height uploaded into the old frame's textures: a cut or failed picture")
m("C08", "identity", "js", "client/decode/av1-frame.js",
  "s = base + y * stride;",
  "s = base + y * width;",
  "a signed or offset AV1 picture read with the width for its stride: rows sheared, the picture wrong")
m("C09", "cache", "js", "client/transport/downloader.js",
  "toCache(index, bytes.slice(), false);",
  "toCache(index, bytes, false);",
  "the cache keeps the wire ring's buffer, which the next frame overwrites: a later visit reads another frame's bytes")
m("C10", "wait", "js", "client/transport/downloader.js",
  "  owedSince ||= performance.now();",
  "  owedSince = performance.now();",
  "the silence restarts at each check, so a dead session is never condemned: the reader waits for nothing")
m("C11", "wait", "js", "client/transport/downloader.js",
  "    if (!s) return void fail(index, \"no session: its re-dials failed\", true);\n",
  "",
  "an exact frame asked with no session to dial is never failed: the lossless wait never ends")
m("C12", "wake", "js", "client/transport/downloader.js",
  "function mayHaveMoved() {\n  networkMoved = true;\n  watch();",
  "function mayHaveMoved() {\n  watch();",
  "a page back from hidden has its silent session taken for WebTransport's stall: moved to the WebSocket for a day")
m("C13", "wake", "js", "client/transport/downloader.js",
  "if (m.kind === \"check\") return void mayHaveMoved();",
  "if (m.kind === \"check\") return;",
  "the page's return is not heard: a session that died while hidden is found only at the next frame owed")
m("C14", "wake", "js", "client/viewer/viewer.js",
  "addEventListener(\"pageshow\", (e) => e.persisted && location.reload());\n",
  "",
  "a page restored from the back-forward cache has no sessions and is not reloaded: nothing arrives again")
m("C15", "memory", "js", "client/viewer/viewer.js",
  "addEventListener(\"pagehide\", () => view.close());\n",
  "",
  "a left page's sessions and decoders stay until the idle timeout")
m("C16", "fallback", "js", "client/transport/downloader.js",
  "if (proved && !idle && !networkMoved && cfg.fallback && !overWebSocket)",
  "if (proved && !idle && cfg.fallback && !overWebSocket)",
  "a silence caused by a network switch moves the page to the WebSocket for good")
m("C17", "fallback", "js", "client/transport/downloader.js",
  "  if (reached) await remember(host, false);",
  "  if (reached) await remember(host, true);",
  "a host whose WebTransport works again is never forgotten: every page stays on the WebSocket")
m("C18", "fallback", "js", "client/transport/downloader.js",
  "wsUrl: keepExact(ws_url, dial.url) };",
  "wsUrl: ws_url };",
  "a paired view's WebSocket session after a transport file lacks `exact=`: no lossless frame over the fallback")
m("C19", "dial", "js", "client/transport/downloader.js",
  "const moved = type !== linkType && type !== \"none\";",
  "const moved = type !== linkType;",
  "losing the network counts as a new one: the page dials into nothing at once, spending its tries")
m("C20", "window", "js", "client/transport/downloader.js",
  "while (at > 0 && place(q[at - 1]) > place(index)) at -= 1;",
  "while (at > 0 && place(q[at - 1]) < place(index)) at -= 1;",
  "queued frames decode in the reverse of the want's order: the slice under the hand comes last")
m("C21", "budget", "js", "client/view/controller.js",
  "(channels === 3 || bitsStored <= 8 ? 1 : 2)",
  "(channels === 3 || bitsStored <= 8 ? 1 : 1)",
  "a 16-bit series' frames counted at half their bytes: the decoded window doubles past its 256 MiB")
m("C22", "refusal", "js", "client/viewer/viewer.js",
  "labelOf(pairRefused && quality === \"optimal\" ? \"unpaired\" : quality)",
  "labelOf(quality)",
  "a refused pair's label still promises a lossless copy that will never come")
m("C23", "other", "tel", "client/telemetry/percentiles.ts",
  "Math.max(1, Math.ceil((p / 100) * n))",
  "Math.max(1, Math.floor((p / 100) * n))",
  "percentiles one rank low: the telemetry under-reports tail latency")
m("C24", "other", "tel", "client/telemetry/percentiles.ts",
  "const sorted = [...values].sort((a, b) => a - b);",
  "const sorted = [...values].sort();",
  "values sorted as strings: min, max and every percentile wrong")

# ---------------------------------------------------------------- ingest and common
m("I01", "integrity", "ingest", "ingest/receiver/src/package.rs",
  "        bundle.series == header.unit,\n",
  "        true,\n",
  "a bundle of another series is stored and served under this unit: the wrong patient's frames")
m("I02", "integrity", "ingest", "ingest/receiver/src/package.rs",
  "                series == header.unit,\n",
  "                true,\n",
  "an instance or series group of another series is recorded under this unit")
m("I03", "verification", "ingest", "ingest/receiver/src/package.rs",
  "        count(Level::Exam) == 1 && count(Level::Series) == 1,",
  "        count(Level::Exam) >= 1 && count(Level::Series) == 1,",
  "a package with two exam groups is stored: the patient's identity is whichever row lands last")
m("I04", "verification", "ingest", "ingest/receiver/src/package.rs",
  "        if g.level == Level::Private {",
  "        if g.level == Level::Instance {",
  "a private group with no instance group is stored, orphaned from any frame")
m("I05", "verification", "ingest", "ingest/receiver/src/lib.rs",
  "        header.kind != Kind::Series || header.revision == 1,",
  "        true,",
  "a series package at a later revision replaces the stored series and its frames")
m("I06", "integrity", "ingest", "ingest/receiver/src/merge.rs",
  "                merged.get(key) == added.get(key),",
  "                true,",
  "an addition with other geometry or spacing is merged: its frames painted at the series' size")
m("I07", "integrity", "ingest", "ingest/receiver/src/merge.rs",
  "    for key in merged.keys().chain(added.keys()) {",
  "    for key in merged.keys() {",
  "a metadata key only the addition carries is dropped unchecked: its frames' property is lost")
m("E01", "order", "envelope", "common/fod/src/lib.rs",
  "to: to.parse().ok()? })",
  "to: from.parse().ok()? })",
  "an opening fill ask reaches the server as one frame: the rest of the asked range never pushed")
