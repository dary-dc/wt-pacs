// Clears Chrome's HTTP cache and closes the round's localhost tabs over DevTools (the card: cached site data cleared once a
// worktree change). Works in an about:blank tab the caller opened (Android's Chrome refuses /json/new). Usage: node cdp-clear-cache.mjs [DEVTOOLS=http://127.0.0.1:9222]
const devtools = process.argv[2] ?? "http://127.0.0.1:9222";
const list = await (await fetch(`${devtools}/json/list`)).json();
for (const t of list.filter((t) => t.type === "page" && /^https?:\/\/(localhost|127\.0\.0\.1)/.test(t.url))) await fetch(`${devtools}/json/close/${t.id}`);
const page = (await (await fetch(`${devtools}/json/list`)).json()).find((t) => t.type === "page" && t.url === "about:blank");
if (!page) throw new Error("no about:blank tab: open one first (am start -d about:blank)");
const ws = new WebSocket(page.webSocketDebuggerUrl.replace(/^ws:\/\/[^/]+/, devtools.replace(/^http/, "ws")));
await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = () => no(new Error("no DevTools socket")); });
const call = (id, method, params = {}) => new Promise((ok, no) => {
  ws.addEventListener("message", function on(e) { const m = JSON.parse(e.data); if (m.id !== id) return; ws.removeEventListener("message", on); m.error ? no(new Error(JSON.stringify(m.error))) : ok(m.result); });
  ws.send(JSON.stringify({ id, method, params }));
});
await call(1, "Network.enable"); await call(2, "Network.clearBrowserCache");
for (const [i, port] of [8765, 8791, 8723, 8443].entries())
  await call(10 + i, "Storage.clearDataForOrigin", { origin: `http://localhost:${port}`, storageTypes: "cache_storage,service_workers" });
ws.close(); console.log("cache cleared");
