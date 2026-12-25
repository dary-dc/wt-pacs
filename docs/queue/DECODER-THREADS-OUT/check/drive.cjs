const { chromium } = require("playwright");
const { spawn } = require("child_process");
(async () => {
  const srv = spawn("python3", ["server/dev-server.py", "--port", "8711"], { cwd: "/home/user/wt-pacs", stdio: "ignore" });
  await new Promise((r) => setTimeout(r, 1200));
  const b = await chromium.launch();
  const p = await b.newPage();
  p.on("console", (m) => console.log("console:", m.text()));
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.goto("http://127.0.0.1:8711/lab/decode-threads/zzcheck/page.html");
  await p.waitForFunction(() => window.result, null, { timeout: 60000 });
  console.log(JSON.stringify(await p.evaluate(() => window.result), null, 1));
  await b.close(); srv.kill();
})();
