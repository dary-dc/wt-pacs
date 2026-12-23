import sys
p="client/transport/failed-redial-probe.test.mjs"
s=open("client/transport/downloader.test.mjs").read()
anchor="await aSwitchsSilenceKeepsWebTransport();\n"
probe='''
for (const event of ["change", "offline"]) {
  idb.clear();
  const network = event === "change" ? Object.assign(new EventTarget(), { type: "wifi" }) : undefined;
  const scope = new EventTarget();
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2, connection: network }, configurable: true });
  const quietScope = globalThis.addEventListener;
  globalThis.addEventListener = scope.addEventListener.bind(scope);
  const fire = (type) => { if (network) network.type = type; (network ?? scope).dispatchEvent(new Event(event)); };
  const quic = async (n) => {
    if (n === 1) setTimeout(() => fire("cellular"), 5);
    if (n === 2) { fire("wifi"); throw new Error("refused by the test"); }
    return false;
  };
  const w = await carriersWorld(`probe-failed-${event}`, quic, async () => true, { stallMs: 20, redialMs: 1, tries: 4 });
  await dialledTcp(w);
  globalThis.addEventListener = quietScope;
  console.log(`PROBE ${event}: ${w.dials.join()}`);
}
'''
assert s.count(anchor)==1
s=s.replace(anchor,anchor+probe)
open(p,"w").write(s)
