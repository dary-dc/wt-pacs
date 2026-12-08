// Reads a page's state over DevTools: node cdp-eval.mjs URL-SUBSTRING EXPRESSION [DEVTOOLS=http://127.0.0.1:9222]
const [match, expr, devtools = "http://127.0.0.1:9222"] = process.argv.slice(2);
const page = (await (await fetch(`${devtools}/json/list`)).json()).find((t) => t.type === "page" && t.url.includes(match));
if (!page) { console.log("no page matching", match); process.exit(1); }
const ws = new WebSocket(page.webSocketDebuggerUrl.replace(/^ws:\/\/[^/]+/, devtools.replace(/^http/, "ws")));
await new Promise((ok) => (ws.onopen = ok));
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id === 1) { console.log(JSON.stringify(m.result?.result?.value ?? m.result ?? m.error)); ws.close(); process.exit(0); } };
ws.send(JSON.stringify({ id: 1, method: "Runtime.evaluate", params: { expression: expr, returnByValue: true } }));
