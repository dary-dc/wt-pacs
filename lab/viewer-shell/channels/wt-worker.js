// Our worker's own WebTransport for the WebTransport visit: each ask a new bidirectional stream, a big-endian u64 N
// written, N bytes read back (byte i = i % 251, lab/devices/features-probe/wt_server.py), timed on this worker's clock.
let transport;

async function askOnce(n) {
  const t0 = performance.now();
  const stream = await transport.createBidirectionalStream();
  const writer = stream.writable.getWriter();
  const count = new Uint8Array(8);
  new DataView(count.buffer).setBigUint64(0, BigInt(n));
  await writer.write(count);
  await writer.close();
  const reader = stream.readable.getReader();
  let got = 0;
  let exact = true;
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    for (let i = 0; i < value.length && exact; i++) if (value[i] !== (got + i) % 251) exact = false;
    got += value.length;
  }
  return [Math.round((performance.now() - t0) * 1000) / 1000, got, exact && got === n];
}

onmessage = async (e) => {
  if (e.data.open) {
    try {
      transport = new WebTransport(e.data.open);
      await transport.ready;
      postMessage({ ready: true });
    } catch (err) {
      postMessage({ error: String(err), webTransport: typeof WebTransport });
    }
    return;
  }
  const asks = [];
  for (let k = 0; k < e.data.asks; k++) {
    const start = performance.now();
    try {
      asks.push(await askOnce(e.data.bytes));
    } catch (err) {
      asks.push([null, 0, false, String(err)]);
    }
    const rest = e.data.gapMs - (performance.now() - start);
    if (rest > 0) await new Promise((r) => setTimeout(r, rest));
  }
  postMessage({ asks });
};
