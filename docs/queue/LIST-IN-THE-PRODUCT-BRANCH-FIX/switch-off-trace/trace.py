# Adds wire-trace logging to a checkout at argv[1]: the server's frames written and FoD read and written, the TS
# client's dial URL, FoD sent and received and frames delivered, and check.mjs forwarding the page's trace to stderr.
import sys, pathlib
root = pathlib.Path(sys.argv[1])
def ed(p, a, b):
    f = root / p; s = f.read_text(); assert s.count(a) == 1, (p, a); f.write_text(s.replace(a, b))
ed("server/src/transport/link.rs", "        let head = Bytes::copy_from_slice(&frame_head(idx, body.len() as u32));",
   "        let head = Bytes::copy_from_slice(&frame_head(idx, body.len() as u32));\n        eprintln!(\"wire-trace server frame-out {idx} {}\", body.len());")
ed("server/src/transport/wire.rs", "    decode_fod_body(&body).map(Some)",
   "    eprintln!(\"wire-trace server fod-in {}\", String::from_utf8_lossy(&body));\n    decode_fod_body(&body).map(Some)")
ed("server/src/transport/wire.rs", "    let bytes = encode_fod_msg(msg)?;\n    send.quic().write_all",
   "    let bytes = encode_fod_msg(msg)?;\n    eprintln!(\"wire-trace server fod-out {}\", String::from_utf8_lossy(&bytes[4..]));\n    send.quic().write_all")
ed("client/transport/ts/session.ts", "    await this.controlWriter.write(encodeFodMsg(msg));",
   "    console.log(`wire-trace page fod-out ${JSON.stringify(msg)}`);\n    await this.controlWriter.write(encodeFodMsg(msg));")
ed("client/transport/ts/frame-session.ts", "  private deliver(frameIndex: number, bytes: Uint8Array, receivedMs: number) {",
   "  private deliver(frameIndex: number, bytes: Uint8Array, receivedMs: number) {\n    console.log(`wire-trace page frame-in ${frameIndex} ${bytes.length}`);")
ed("client/transport/ts/frame-session.ts", "  protected onControl(msg: FodMsg) {",
   "  protected onControl(msg: FodMsg) {\n    console.log(`wire-trace page fod-in ${JSON.stringify(msg)}`);")
ed("client/viewer/check.mjs", "  const tab = await context.newPage();\n  tab.on(\"pageerror\", (e) => fail(`page error: ${e.message}`));\n  await tab.goto(pageOf(url));",
   "  const tab = await context.newPage();\n  tab.on(\"pageerror\", (e) => fail(`page error: ${e.message}`));\n  tab.on(\"console\", (m) => m.text().startsWith(\"wire-trace\") && console.error(m.text()));\n  tab.on(\"worker\", (w) => console.error(`wire-trace worker ${w.url().slice(-40)}`));\n  await tab.goto(pageOf(url));")
ed("server/src/transport/server.rs", "    let opening = parse_opening_ask(&url, store.frame_count());",
   "    let opening = parse_opening_ask(&url, store.frame_count());\n    eprintln!(\"wire-trace server dial {url}\");")
