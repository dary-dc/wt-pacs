// Forces a collection in every page whose URL holds `match`, over the DevTools protocol: node collect.mjs PORT MATCH
// The phone's port is `adb forward tcp:PORT localabstract:chrome_devtools_remote`; headless Chromium's is --remote-debugging-port.
const [port, match] = process.argv.slice(2);
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const pages = targets.filter((t) => t.type === "page" && t.url.includes(match) && t.webSocketDebuggerUrl);
if (!pages.length) throw new Error(`no page holding ${match} on port ${port}`);
for (const { webSocketDebuggerUrl } of pages) {
  const ws = new WebSocket(webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.onopen = () => ws.send(JSON.stringify({ id: 1, method: "HeapProfiler.collectGarbage" }));
    ws.onmessage = ({ data }) => (JSON.parse(data).id === 1 ? (ws.close(), resolve()) : null);
    ws.onerror = () => reject(new Error(`no answer from ${webSocketDebuggerUrl}`));
  });
}
console.log(`collected in ${pages.length} page(s)`);
