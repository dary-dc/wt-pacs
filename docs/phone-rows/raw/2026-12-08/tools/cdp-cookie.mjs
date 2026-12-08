// Sets the kit's token cookie in a running Chrome over DevTools (Storage.setCookies on the browser target), so a page opened
// right after a force-stop needs no runner page first. Usage: node cdp-cookie.mjs PORT TOKEN [DEVTOOLS=http://127.0.0.1:9222]
const [port, token, devtools = "http://127.0.0.1:9222"] = process.argv.slice(2);
const { webSocketDebuggerUrl } = await (await fetch(`${devtools}/json/version`)).json();
const ws = new WebSocket(webSocketDebuggerUrl.replace(/^ws:\/\/[^/]+/, devtools.replace(/^http/, "ws")));
const call = (id, method, params) => new Promise((ok, no) => {
  ws.addEventListener("message", function on(e) { const m = JSON.parse(e.data); if (m.id !== id) return; ws.removeEventListener("message", on); m.error ? no(new Error(JSON.stringify(m.error))) : ok(m.result); });
  ws.send(JSON.stringify({ id, method, params }));
});
await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = () => no(new Error("no DevTools socket")); });
await call(1, "Storage.setCookies", { cookies: [{ name: "t", value: token, url: `http://localhost:${port}/`, path: "/", secure: true, httpOnly: true, sameSite: "Strict" }] });
const { cookies } = await call(2, "Storage.getCookies", {});
const set = cookies.some((c) => c.name === "t" && c.value === token && c.domain === "localhost");
console.log(set ? "cookie set" : "cookie NOT set"); ws.close(); process.exit(set ? 0 : 1);
