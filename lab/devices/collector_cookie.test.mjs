/**
 * The collector's token cookie in a real Chromium, the three ways a phone sitting lost it: a page opened from outside the
 * host (as `am start` opens one: a cross-site navigation), the browser stopped and started again (as a force-stop does),
 * and a second cell's collector on another port of the same host. Each must still be served, and a post from another site
 * still refused.
 *
 *   node lab/devices/collector_cookie.test.mjs
 */
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { mkdtempSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT ?? "playwright");
const work = mkdtempSync(join(tmpdir(), "collector-cookie-"));
const hosts = [];
process.on("exit", () => { hosts.forEach((h) => h.kill()); rmSync(work, { recursive: true, force: true }); });

async function collector(token) {
  const host = spawn("python3", [join(ROOT, "lab/devices/collector.py"), "--studies", work, "--wt", work, "--out", join(work, "rows"),
    "--host", "127.0.0.1", "--port", "0"], { env: { ...process.env, DEVICES_TOKEN: token }, stdio: ["ignore", "pipe", "inherit"] });
  hosts.push(host);
  const port = await new Promise((resolve) => host.stdout.on("data", (c) => { const m = /port=(\d+)/.exec(c); if (m) resolve(m[1]); }));
  return `http://127.0.0.1:${port}`;
}

const failures = [];
const claim = (ok, what) => { console.log(`${ok ? "PASS" : "FAIL"} ${what}`); if (!ok) failures.push(what); };
const status = async (page, url) => (await page.goto(url)).status();

const a = await collector("cookie-test-token-a-0123456789");
const b = await collector("cookie-test-token-b-0123456789");
// Another site: localhost is not the same site as 127.0.0.1.
const other = createServer((_, res) => res.end(`<a id="go" href="${a}/kit.json">kit</a><form id="post" method="post" action="${a}/collect"><input name="x" value="1"></form>`)).listen(0, "127.0.0.1");
await new Promise((r) => other.on("listening", r));
const outside = `http://localhost:${other.address().port}/`;

const profile = join(work, "profile");
let context = await chromium.launchPersistentContext(profile);
let page = context.pages()[0] ?? await context.newPage();
claim(await status(page, `${a}/?t=cookie-test-token-a-0123456789`) === 200, "the runner page, with the token");
await page.goto(outside);
const [nav] = await Promise.all([page.waitForNavigation(), page.click("#go")]);
claim(nav.status() === 200, `a page opened from another site is served (${nav.status()})`);
await page.goto(outside);
const [post] = await Promise.all([page.waitForNavigation(), page.evaluate(() => document.getElementById("post").submit())]);
claim(post.status() === 403, `a post from another site is still refused: the token's guarantee for rows (${post.status()})`);
claim(await status(page, `${b}/?t=cookie-test-token-b-0123456789`) === 200, "a second collector's runner page, another token");
claim(await status(page, `${a}/kit.json`) === 200, "the first collector still served after the second set its cookie");
await context.close();
context = await chromium.launchPersistentContext(profile);
page = context.pages()[0] ?? await context.newPage();
claim(await status(page, `${a}/kit.json`) === 200, "still served after the browser stopped and started again");
await context.close();
other.close();
console.log(failures.length ? `${failures.length} failed` : "all claims hold");
process.exit(failures.length ? 1 : 0);
