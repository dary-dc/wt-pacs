// One reader's WebSockets: prints "opened=K refused=M" once each has opened or failed, and holds them until stdin
// ends. deploy/README.md §The WebSocket on 443
// node deploy/websocket_readers.mjs URL COUNT   (NODE_TLS_REJECT_UNAUTHORIZED=0 for a test certificate)
const [url, count] = process.argv.slice(2);
const dial = () => new Promise((settle) => {
  const ws = new WebSocket(url);
  ws.onopen = () => settle("opened");
  ws.onerror = () => settle("refused");
});
const results = await Promise.all(Array.from({ length: Number(count) }, dial));
const opened = results.filter((r) => r === "opened").length;
console.log(`opened=${opened} refused=${results.length - opened}`);
process.stdin.on("end", () => process.exit(0)).resume();
