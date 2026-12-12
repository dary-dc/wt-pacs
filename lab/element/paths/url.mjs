// `?play=element-url` through the web image's nginx (its template and entrypoint, the dev view set) over HTTP/3, headless
// Chromium, on rules.mjs's synthetic 4:2:0 view and its exact series: the MP4 the ingest writes holds the bundle's own AV1
// frames bit for bit; nginx serves it in byte ranges, over HTTP/3, under the page's media-src; the page plays it, says the
// clip whole, and a slice sought shows that slice's picture. docs/design/us-element-play.md §8
//
//   NODE_PATH=$(npm root -g) node lab/element/paths/url.mjs     needs ingest/tools.sh's build, series-server, pack-series, docker; REGISTRY as the image's
//   MEDIA_SRC_MUTANT=1 ...                                      the policy without 'self': the video must fail to load
import { execFileSync, spawn } from "node:child_process";
import { chmodSync, cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { parsePayload } from "../../../client/decode/av1-payload.js";
import { sample } from "../../../client/view-element/fmp4.js";
import { frames } from "../../../ingest/coded-frames/mp4.mjs";

const ROOT = new URL("../../..", import.meta.url).pathname;
const BUILD = process.env.INGEST_BUILD ?? path.join(ROOT, "ingest/.build");
/** The web stage's nginx, at the Containerfile's digest, from REGISTRY as the image builds it. */
const IMAGE = `${process.env.REGISTRY ?? "docker.io/library"}/${readFileSync(path.join(ROOT, "deploy/Containerfile"), "utf8").match(/^FROM \$\{REGISTRY\}\/(nginx:\S+) AS web$/m)[1]}`;
const NAME = "wtpacs-element-url";
const T = mkdtempSync(path.join(tmpdir(), "element-url-"));
chmodSync(T, 0o755);
const [N, W, H, FPS] = [24, 160, 120, 10];
const servers = [];
const stop = () => (servers.forEach((s) => s.kill()), execFileSync("docker", ["rm", "-f", NAME], { stdio: "ignore" }));
process.on("exit", () => (stop(), rmSync(T, { recursive: true, force: true })));
let failed = 0;
const check = (ok, what) => ok || (failed++, console.error(`FAIL ${what}`));
const run = (cmd, args, opts = {}) => execFileSync(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "inherit"], ...opts });

/** A moving ramp, each frame distinct, 8-bit grey: rules.mjs's. */
const ramp = (i) => {
  const px = Buffer.alloc(W * H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) px[y * W + x] = (x * 2 + y + i * 9) % 256;
  return px;
};
const set = path.join(T, "set");
mkdirSync(set);
for (let i = 0; i < N; i++) {
  writeFileSync(path.join(set, `${String(i).padStart(3, "0")}.raw`), ramp(i));
  writeFileSync(path.join(set, `${String(i).padStart(3, "0")}.sha256`), `${createHash("sha256").update(ramp(i)).digest("hex")}\n`);
}
writeFileSync(path.join(set, "metadata.json"), JSON.stringify({ frameCount: N, width: W, height: H, channels: 1, bitsStored: 8, signed: false, min: 0, max: 255, frameTimeMs: 1000 / FPS }));
const studies = path.join(T, "studies");
mkdirSync(studies);
for (const [id, more] of [["ramp", ["--codec", "htj2k"]], ["ramp-e8", ["--lossy", "8", "8", "--grey8", "420", "--exact-series", "ramp"]]]) {
  run(process.env.PYTHON ?? "python3", [path.join(ROOT, "lab/av1/tools/ingest_coded.py"), BUILD, set, path.join(T, id), "--jobs", "2", ...more]);
  run(path.join(ROOT, "target/release/pack-series"), ["--metadata", path.join(T, id, "metadata.json"), "--frames", path.join(T, id), "--output", path.join(studies, `${id}.sbnd`)]);
  cpSync(path.join(T, id, "metadata.json"), path.join(studies, `${id}.metadata.json`));
}

/** The ingest's MP4 for the view; none, exit 3, for the exact series. */
const mp4 = path.join(ROOT, "ingest/coded-frames/mp4.mjs");
run("node", [mp4, ...["ramp-e8.sbnd", "ramp-e8.metadata.json", "ramp-e8.mp4"].map((f) => path.join(studies, f))]);
let code = 0;
try {
  run("node", [mp4, ...["ramp.sbnd", "ramp.metadata.json", "ramp.mp4"].map((f) => path.join(studies, f))], { stdio: "ignore" });
} catch (e) {
  code = e.status;
}
check(code === 3, `the exact series: exit 3, no MP4 (exit ${code})`);

/** Each sample at stsz's size from stco's offset is the bundle's frame without its delimiters, bit for bit. */
const file = readFileSync(path.join(studies, "ramp-e8.mp4"));
const body = (type) => {
  const at = file.indexOf(type);
  return file.subarray(at + 4, at - 4 + file.readUInt32BE(at - 4));
};
const sizes = Array.from({ length: body("stsz").readUInt32BE(8) }, (_, k) => body("stsz").readUInt32BE(12 + 4 * k));
const units = frames(new Uint8Array(readFileSync(path.join(studies, "ramp-e8.sbnd")))).map((f) => parsePayload(f).frames[0]);
let at = body("stco").readUInt32BE(8);
const equal = units.map((u, k) => Buffer.compare(file.subarray(at, (at += sizes[k])), sample(u)) === 0);
check(sizes.length === N && equal.every(Boolean) && at === file.length, `the MP4's ${sizes.length} samples are the bundle's ${N} frames (unequal: ${equal.flatMap((e, k) => (e ? [] : [k]))})`);

/** The pair on 4433 and 4434; the page from nginx on 443 (TCP and UDP), its dev view set. */
run("bash", ["server/scripts/gen_dev_cert.sh", "--if-needed"]);
const cert = JSON.parse(readFileSync(path.join(ROOT, "client/dev-transport.json"))).cert_sha256;
const tls = ["--cert-pem", "server/dev-cert/cert.pem", "--key-pem", "server/dev-cert/key.pem"];
for (const [port, id] of [[4433, "ramp-e8"], [4434, "ramp"]]) {
  servers.push(spawn(path.join(ROOT, "target/release/series-server"), ["--port", String(port), "--series", path.join(studies, `${id}.sbnd`), ...tls], { cwd: ROOT, stdio: "ignore" }));
}
const web = path.join(T, "web");
run("bash", ["deploy/web-files.sh", web], { env: { ...process.env, WEB_SET: "dev", VIEWS: "view view-element" } });
cpSync(path.join(ROOT, "client/transport/ts/dist"), path.join(web, "client/transport/ts/dist"), { recursive: true });
for (const [dir, port] of [["wt", 4433], ["exact-wt", 4434]]) {
  mkdirSync(path.join(web, dir));
  writeFileSync(path.join(web, dir, "dev-transport.json"), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: cert }));
}
const tlsDir = path.join(T, "tls");
mkdirSync(tlsDir);
for (const f of ["cert.pem", "key.pem"]) cpSync(path.join(ROOT, "server/dev-cert", f), path.join(tlsDir, f));
const entry = path.join(T, "entrypoint.sh");
const said = readFileSync(path.join(ROOT, "deploy/nginx/entrypoint.sh"), "utf8");
writeFileSync(entry, process.env.MEDIA_SRC_MUTANT ? said.replace(`media-src 'self' blob:; `, "media-src blob:; ") : said, { mode: 0o755 });
run("chmod", ["-R", "a+rX", T]);
const templates = ["wt-pacs.conf.template", "visit-report.conf", "websocket.conf", "element.conf"].flatMap((f) => ["-v", `${path.join(ROOT, "deploy/nginx", f)}:/etc/nginx/templates/${f}:ro`]);
run("docker", ["run", "-d", "--rm", "--name", NAME, "--network", "host", "-e", "SERIES=ramp-e8", "-e", "EXACT_SERIES=ramp", "-e", "WS_UPSTREAM=",
  "-v", `${studies}:/studies:ro`, "-v", `${web}:/srv/wt-pacs:ro`, "-v", `${tlsDir}:/tls:ro`, "-v", `${entry}:/usr/local/bin/entrypoint.sh:ro`, ...templates,
  "--entrypoint", "/usr/local/bin/entrypoint.sh", IMAGE]);
const curl = (...a) => execFileSync("curl", ["-sk", ...a], { encoding: "buffer" });
for (let k = 0; k < 40; k++) {
  try {
    curl("-o", "/dev/null", "-f", "https://127.0.0.1/");
    break;
  } catch {
    await new Promise((r) => setTimeout(r, 250));
  }
}
const config = run("docker", ["exec", NAME, "nginx", "-T"], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] });
check(/listen 443 quic reuseport;/.test(config) && /http3_stream_buffer_size 1m;/.test(config), "nginx: HTTP/3 on 443, the stream buffer bounded");

/** Byte ranges over TCP: a range answers 206 with those bytes; the page's policy lets the video load from the page's origin. */
const part = curl("-r", "1000-1999", "-D", path.join(T, "h"), "https://127.0.0.1/series/clip.mp4");
const head = readFileSync(path.join(T, "h"), "utf8");
check(/^HTTP\/\S+ 206/.test(head) && Buffer.compare(part, file.subarray(1000, 2000)) === 0, `a range: 206 and its bytes (${head.split("\r\n")[0]})`);
const page = curl("-o", "/dev/null", "-D", "-", "https://127.0.0.1/").toString();
check(page.includes("media-src 'self' blob:;") !== Boolean(process.env.MEDIA_SRC_MUTANT), "the page's policy: media-src 'self' blob:");
check(/alt-svc: h3=":443"/i.test(page), "the page names HTTP/3 on 443 (Alt-Svc)");

/** The page in Chromium on HTTP/3, the dev certificate's key trusted. */
const spki = execFileSync("bash", ["-c", "openssl x509 -in server/dev-cert/cert.pem -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64"], { cwd: ROOT, encoding: "utf8" }).trim();
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required", `--ignore-certificate-errors-spki-list=${spki}`, "--origin-to-force-quic-on=127.0.0.1:443"] });
const tab = await browser.newPage({ viewport: { width: 800, height: 600 } });
tab.on("pageerror", (e) => check(false, `page error: ${e.message}`));
await tab.goto("https://127.0.0.1/?play=element-url");
const loaded = await tab.waitForFunction(() => document.getElementById("element")?.readyState >= 4 || document.getElementById("element")?.error, null, { timeout: 30000 }).then(() => true, () => false);
const v = await tab.evaluate(() => {
  const e = document.getElementById("element");
  return { src: e?.currentSrc, error: e?.error?.code ?? null, duration: e?.duration, buffered: e?.buffered.length ? e.buffered.end(0) : 0, status: document.getElementById("status").textContent };
});
const access = run("docker", ["logs", NAME], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
const clipLines = access.split("\n").filter((l) => l.includes("/series/clip.mp4") && !l.includes("curl"));
if (process.env.MEDIA_SRC_MUTANT) {
  check(v.error !== null || !loaded, `mutant: the video failed to load under media-src blob: alone (${JSON.stringify(v)})`);
  await browser.close();
  console.log(failed ? `element-url: ${failed} claims fail` : "element-url: the mutant is caught");
  process.exit(failed ? 1 : 0);
}
check(loaded && v.error === null && v.src.endsWith("/series/clip.mp4"), `the video plays the series' MP4 from its URL (${JSON.stringify({ ...v, status: undefined })})`);
check(Math.abs(v.duration - (N * Math.round(16384 / FPS)) / 16384) < 1e-3 && Math.abs(v.buffered - v.duration) < 1e-3, `the clip whole: ${N} frames long and buffered (${v.duration}, ${v.buffered})`);
check(clipLines.length > 0 && clipLines.every((l) => l.includes("HTTP/3.0")), `the clip over HTTP/3 (${clipLines.map((l) => l.replace(/^.*"GET/, "GET").slice(0, 60))})`);
check(/play element from its MP4/.test(v.status), "the status line names the element's MP4");
const told = await tab.waitForFunction((n) => new RegExp(`received ${n},[^]*fill \\d+ ms`).test(document.getElementById("status").textContent), N, { timeout: 10000 }).then(() => true, () => false);
check(told, `the status line: every frame received, the fill's time (${await tab.evaluate(() => document.getElementById("status").textContent)})`);
await tab.waitForFunction((n) => document.getElementById("number")?.textContent.endsWith(`/ ${n}`), N, { timeout: 10000 }).catch(() => {});

/** A slice sought shows that slice's picture: of every frame of the ramp, the paused video's luma is nearest its own. */
const nearest = async (k) => {
  await tab.evaluate(async ({ k, fps }) => {
    const e = document.getElementById("element");
    e.pause();
    const t = (k + 0.5) / fps;
    // The page seeks too (a pause settles at a frame's middle): only the seek to `t` counts, then two rendering steps.
    const landed = new Promise((r) => e.addEventListener("seeked", function at() {
      if (Math.abs(e.currentTime - t) < 1e-3) (e.removeEventListener("seeked", at), r());
    }));
    e.currentTime = t;
    const late = new Promise((_, no) => setTimeout(() => no(new Error(`slice ${k}: not sought in 5 s`)), 5000));
    await Promise.race([late, landed]);
    for (let n = 0; n < 2; n++) await new Promise((r) => requestAnimationFrame(r));
  }, { k, fps: FPS });
  const luma = Buffer.from(await tab.evaluate(async () => {
    const { lumaOf } = await import("/client/view-element/element.js");
    const l = await lumaOf(new VideoFrame(document.getElementById("element")));
    return [...new Uint8Array(l.pixels)];
  }));
  const error = (i) => ramp(i).reduce((sum, p, j) => sum + Math.abs(p - luma[j]), 0);
  return [...Array(N).keys()].reduce((best, i) => (error(i) < error(best) ? i : best), 0);
};
const shown = [];
for (const k of [0, 5, 17, 23, 8]) shown.push(await nearest(k).catch((e) => e.message));
check(shown.join() === "0,5,17,23,8", `each slice sought shows its own picture (sought 0,5,17,23,8; nearest ${shown})`);
await browser.close();
console.log(`chromium ${browser.version()}; ${file.length} B MP4; duration ${v.duration} s; clip requests ${clipLines.map((l) => l.replace(/^.*"GET /, "").replace(/" \d+ (\d+) .*/, " $1"))}; sought 0,5,17,23,8 shows ${shown}`);
console.log(failed ? `element-url: ${failed} claims fail` : "element-url: every claim holds");
process.exit(failed ? 1 : 0);
