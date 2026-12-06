// NODE_PATH=$(npm root -g) node deploy/nginx/client-key.test.mjs — needs nginx and Playwright's Chromium.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const T = fs.mkdtempSync(path.join(os.tmpdir(), "client-key-"));
fs.chmodSync(T, 0o755);
const PORT = 18767;
const site = path.join(T, "root");
const write = (rel, text) => {
  fs.mkdirSync(path.dirname(path.join(site, rel)), { recursive: true });
  fs.writeFileSync(path.join(site, rel), text);
};
// The product's shape: a page, its module, a module worker and that worker's import, each named relative to the one before.
write("client/viewer/index.html", '<!doctype html><script type="module" src="/client/viewer/viewer.js"></script>\n');
write("client/viewer/viewer.js", 'new Worker(new URL("../view/worker.js", import.meta.url), { type: "module" }).onmessage = (e) => { document.title = e.data; };\n');
write("client/view/worker.js", 'import { build } from "./build.js";\npostMessage(build);\n');
// Every file a month old, so a browser holding it without a lifetime would keep it fresh for three days (RFC 9111 §4.2.2);
// one date for both deploys, so the page's bytes and mtime are the same across them, as when an image rebuilds only the WASM.
const MONTH_AGO = new Date(Date.now() - 30 * 86400e3).toISOString();
const deploy = (build) => {
  write("client/view/build.js", `export const build = "${build}";\n`);
  execFileSync("find", [site, "-exec", "touch", "-d", MONTH_AGO, "{}", "+"]);
  execFileSync(path.join(ROOT, "deploy/nginx/client-key.sh"), [site, path.join(T, "client-key.conf")]);
};
deploy("one");

const template = fs.readFileSync(path.join(ROOT, "deploy/nginx/wt-pacs.conf.template"), "utf8")
  .replaceAll("${TLS_LISTEN}", "").replaceAll("${VISIT_REPORT}", "").replaceAll("${WT_ORIGINS}", "")
  .replaceAll("${SERIES}", "s").replaceAll("${EXACT_SERIES}", "e").replaceAll("/srv/wt-pacs", site)
  .replace("/etc/nginx/client-key*.conf", path.join(T, "client-key.conf")).replace(/listen\s+8765;/, `listen 127.0.0.1:${PORT};`);
fs.writeFileSync(path.join(T, "server.conf"), template);
fs.mkdirSync(path.join(T, "tmp"));
fs.writeFileSync(path.join(T, "nginx.conf"), `pid ${T}/nginx.pid;\nerror_log ${T}/error.log error;\nevents {}\nhttp {\n  access_log off;\n` +
  ["client_body", "proxy", "fastcgi", "uwsgi", "scgi"].map((d) => `  ${d}_temp_path ${T}/tmp;\n`).join("") +
  `  include ${T}/server.conf;\n}\n`);
const nginx = (...args) => execFileSync("nginx", ["-c", path.join(T, "nginx.conf"), ...args], { stdio: ["ignore", "ignore", "pipe"] });
nginx();
const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
try {
  const page = await (await browser.newContext()).newPage();
  const open = async () => {
    await page.goto("about:blank");
    await page.goto(`http://127.0.0.1:${PORT}/`);
    await page.waitForFunction(() => document.title !== "");
    return page.title();
  };
  /** A page opened again after a deploy that changed a worker's import runs the new import, though the old copy is a month old and still
   * cached, and the page file itself kept its bytes and mtime. */
  assert.equal(await open(), "one");
  deploy("two");
  nginx("-s", "reload");
  await new Promise((r) => setTimeout(r, 500));
  assert.equal(await open(), "two");
  console.log("client-key: ok, a reopened page runs the deploy's code");
} finally {
  await browser.close();
  nginx("-s", "stop");
  fs.rmSync(T, { recursive: true, force: true });
}
