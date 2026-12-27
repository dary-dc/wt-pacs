// The web image's build key on the product's viewer, served by nginx from the deploy template: deploy/README.md §The client under its key.
// Each build marks three points of its chain with a request nginx logs: the page, a module it imports and a module worker's.
// NGINX_ROOT=DIR runs DIR/usr/sbin/nginx with DIR/etc/nginx/mime.types, an unpacked package; else nginx from PATH.
// usage: NODE_PATH=$(npm root -g) node deploy/nginx/client-key.test.mjs [--unkeyed]
import assert from "node:assert/strict";
import { execFileSync, spawn } from "node:child_process";
import fs from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const UNKEYED = process.argv.includes("--unkeyed");
const NGINX_ROOT = process.env.NGINX_ROOT;
const PORT = 18770;
const T = fs.mkdtempSync(path.join(os.tmpdir(), "client-key-"));
fs.chmodSync(T, 0o755); // nginx started as root reads as nobody
const SITE = path.join(T, "srv");
const MONTH_AGO = new Date(Date.now() - 30 * 86400e3);

const MARKED = { page: "client/viewer/index.html", module: "client/viewer/screen.js", worker: "client/transport/downloader.js" };
const mark = (file, build) => {
  const f = path.join(SITE, MARKED[file]);
  const ran = `/ran?build=${build}&at=${file}`;
  if (file === "page") fs.writeFileSync(f, fs.readFileSync(f, "utf8").replace("</body>", `<img src="${ran}" hidden>\n</body>`));
  else fs.appendFileSync(f, `\nfetch(${JSON.stringify(ran)}).catch(() => {});\n`);
};

/** A deploy: build `n`'s files in place of the last, each stamped with its build's time as the image's are, the key written, nginx reloaded. */
function deploy(n, built) {
  fs.rmSync(SITE, { recursive: true, force: true });
  execFileSync(path.join(ROOT, "deploy/web-files.sh"), [SITE]);
  fs.cpSync(path.join(ROOT, "client/transport/ts/dist"), path.join(SITE, "client/transport/ts/dist"), { recursive: true });
  for (const file of Object.keys(MARKED)) mark(file, n);
  if (!UNKEYED) execFileSync(path.join(ROOT, "deploy/nginx/client-key.sh"), [SITE, path.join(T, "client-key.conf")]);
  else fs.writeFileSync(path.join(T, "client-key.conf"), "");
  for (const f of fs.readdirSync(SITE, { recursive: true })) fs.utimesSync(path.join(SITE, f), built, built);
  if (nginx) execFileSync(NGINX, ["-c", path.join(T, "nginx.conf"), "-s", "reload"]);
}

/** Until nginx answers as build `n`: its page, and its code where the page names it. */
async function served(n) {
  for (let i = 0; i < 100; i++) {
    const html = await fetch(`http://127.0.0.1:${PORT}/`).then((r) => r.text(), () => "");
    const viewer = html.match(/"(\/client\/[^"]*viewer\.js)"/)?.[1];
    if (html.includes(`build=${n}&`) && viewer && (await fetch(`http://127.0.0.1:${PORT}${viewer}`)).ok) return;
    await new Promise((r) => setTimeout(r, 100));
  }
  throw new Error(`nginx never served build ${n}`);
}

const NGINX = NGINX_ROOT ? path.join(NGINX_ROOT, "usr/sbin/nginx") : "nginx";
fs.mkdirSync(path.join(T, "tmp"));
fs.mkdirSync(path.join(T, "wt"));
fs.writeFileSync(path.join(T, "wt/dev-transport.json"), JSON.stringify({ wt_url: "https://127.0.0.1:9/", cert_sha256: "00".repeat(32) }));
fs.writeFileSync(path.join(T, "server.conf"), fs.readFileSync(path.join(ROOT, "deploy/nginx/wt-pacs.conf.template"), "utf8")
  .replace(/\$\{SERIES\}/g, "us_cine_smoke").replace(/\$\{TLS_LISTEN\}|\$\{WEBSOCKET\}/g, "")
  .replace(/\$\{WT_ORIGINS\}/g, "https://127.0.0.1:9").replace(/\$\{HTTP_LISTEN\}/g, `127.0.0.1:${PORT}`)
  .replaceAll("/srv/wt-pacs/wt/", `${T}/wt/`).replaceAll("/srv/wt-pacs", SITE).replace("/studies/", `${ROOT}/fixtures/us_cine_smoke/`)
  .replace("/etc/nginx/client-key*.conf", path.join(T, "client-key.conf"))
  .replace("/etc/nginx/mime.types", NGINX_ROOT ? path.join(NGINX_ROOT, "etc/nginx/mime.types") : "/etc/nginx/mime.types"));
fs.writeFileSync(path.join(T, "nginx.conf"), `pid ${T}/nginx.pid;\nerror_log ${T}/error.log error;\nevents {}\nhttp {\n` +
  `  access_log ${T}/access.log;\n  default_type application/octet-stream;\n` +
  ["client_body", "proxy", "fastcgi", "uwsgi", "scgi"].map((d) => `  ${d}_temp_path ${T}/tmp;\n`).join("") + `  include ${T}/server.conf;\n}\n`);

let nginx;
// Build 1 a month old, so today's headers leave its modules fresh for days; build 2 just made, so only a lifetime of its own keeps it.
deploy(1, MONTH_AGO);
nginx = spawn(NGINX, ["-e", path.join(T, "error.log"), "-c", path.join(T, "nginx.conf"), "-g", "daemon off;"], { stdio: "inherit" });
const ctx = await chromium.launchPersistentContext(path.join(T, "profile"), { headless: true });
const page = ctx.pages()[0] ?? (await ctx.newPage());

const logged = () => fs.readFileSync(path.join(T, "access.log"), "utf8").split("\n").filter(Boolean).map((l) => l.split('"')[1].split(" ")[1]);
/** A visit as a returning reader makes it: away from the page, then to it, a navigation and not a reload; what it ran and asked for. */
async function visit() {
  await page.goto("about:blank");
  fs.writeFileSync(path.join(T, "access.log"), "");
  execFileSync(NGINX, ["-c", path.join(T, "nginx.conf"), "-s", "reopen"]);
  await page.goto(`http://127.0.0.1:${PORT}/`);
  const ran = {};
  for (let i = 0; i < 100 && Object.keys(ran).length < 3; i++) {
    await page.waitForTimeout(100);
    for (const u of logged()) if (u.startsWith("/ran?")) { const q = new URLSearchParams(u.slice(5)); ran[q.get("at")] = Number(q.get("build")); }
  }
  return { ran, code: logged().filter((u) => u.startsWith("/client/")) };
}

try {
  await served(1);
  const first = await visit();
  assert.deepEqual(first.ran, { page: 1, module: 1, worker: 1 }, "the first visit runs build 1");
  deploy(2, new Date());
  await served(2);
  const second = await visit();
  const third = await visit();
  console.log(JSON.stringify({ unkeyed: UNKEYED, first: { ...first, code: first.code.length }, second, third }));
  /** After a deploy the returning reader runs the new build alone: page, module and worker's module. */
  assert.deepEqual(second.ran, { page: 2, module: 2, worker: 2 }, "the second visit runs build 2 alone");
  /** A client unchanged since the last visit is asked for nothing: no request for code. */
  assert.deepEqual(third.code, [], "a third visit, nothing deployed, asks for no code");
  console.log("client-key: a deploy's code runs whole on a returning browser, and an unchanged client is not asked again");
} finally {
  await ctx.close();
  nginx.kill();
  fs.rmSync(T, { recursive: true, force: true });
}
