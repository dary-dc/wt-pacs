// What the shell's page and every worker under it report over DevTools for SECONDS after a reload: a setup run's
// diagnosis (docs/native/evidence/viewer-in-app-shell.md §Setup runs), not a pass. Node 22 (its WebSocket).
//   node devtools.mjs PORT SECONDS OUT.jsonl     PORT: adb forward tcp:PORT localabstract:webview_devtools_remote_<pid>
import { appendFileSync } from "node:fs";

const [port, seconds, out] = process.argv.slice(2);
const pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const page = pages.find((t) => t.type === "page");
const ws = new WebSocket(page.webSocketDebuggerUrl);
let id = 0;
const send = (method, params = {}, sessionId) => ws.send(JSON.stringify({ id: ++id, method, params, ...(sessionId && { sessionId }) }));
const watch = (sessionId) => {
  for (const m of ["Runtime.enable", "Log.enable"]) send(m, {}, sessionId);
  send("Target.setAutoAttach", { autoAttach: true, waitForDebuggerOnStart: true, flatten: true }, sessionId);
  send("Runtime.runIfWaitingForDebugger", {}, sessionId);
};
const KEPT = ["Runtime.exceptionThrown", "Runtime.consoleAPICalled", "Log.entryAdded", "Target.attachedToTarget",
  "Target.detachedFromTarget", "Inspector.targetCrashed", "Network.loadingFailed"];

ws.onopen = () => {
  watch();
  send("Network.enable");
  setTimeout(() => send("Page.reload", { ignoreCache: true }), 500);
  setTimeout(() => process.exit(0), Number(seconds) * 1000);
};
ws.onmessage = ({ data }) => {
  const m = JSON.parse(data);
  if (!KEPT.includes(m.method)) return;
  appendFileSync(out, JSON.stringify({ at: Date.now(), session: m.sessionId ?? null, method: m.method, params: m.params }) + "\n");
  if (m.method === "Target.attachedToTarget") {
    watch(m.params.sessionId);
    send("Network.enable", {}, m.params.sessionId);
  }
};
