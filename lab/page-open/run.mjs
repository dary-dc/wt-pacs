/**
 * Cold open (R2): navigation → config → session → first frame, on a real round trip, for the downloader page
 * and the product page, each on both clients. Cold and warm profile, through lab/scripts/link_impair.py.
 *
 * Each milestone is fitted against the link's round trip across 0 / 40 / 80 ms, so the slope is
 * the serial round trips the page spends and the intercept is everything that is not the network.
 * lab/page-open/README.md
 *
 *   NODE_PATH=$(npm root -g) node lab/page-open/run.mjs [rounds]
 *
 * SERVERS=a=BIN,b=BIN runs every variant against each server binary, interleaved inside each round,
 * and prints how often b beat a; ONLY=variant,… keeps those variants; PORT_BASE=N takes ports from N up;
 * NETLOG=DIR keeps Chrome's net log per visit; ROWS=FILE keeps every visit's milestones.
 * OWN_HOST=1 runs the product page reading the transport file against the same page dialling its own host.
 * RELAY_CPU=N runs every relay on core N alone, out of the reach of the browser's threads.
 * HOST=dns runs as root: it binds 443 and 53 and gives the browser its own resolv.conf.
 * NGINX_ROOTFS=DIR (with HOST=dns) serves the page from the release image's nginx, unpacked at DIR, in place of h3-host.
 * TUN=1 (with NGINX_ROOTFS, inside `unshare -n`) carries every packet through link_impair.py --tun, servers started per visit.
 * VIEWER=1 (with TUN) opens the product viewer in place of the downloader, `today` against `h3-record`, with its lab hook
 * and without it (`reader-*`), frame 0 and the fill then read from the page's status line.
 * VIEWER=port (with TUN, PORT_BASE=4432) opens the reader's page on HTTP/2 with the transport on 4433, on 4433 with the
 * viewer's dns-prefetch to it, and on UDP 443 of the page's name; nginx holds no UDP, as the release's.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync, spawn } from "node:child_process";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { leadsByPredecessor, order } from "../order.mjs";
import { throttleTree } from "../scripts/cpu_throttle.mjs";
import { metadata } from "./metadata.mjs";
import { BOOT_STAGES, buildBoot, removeBoot } from "./boot.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const ROUNDS = Number(process.argv[2] || 3);
const RTTS = (process.env.RTTS || "0,40,80").split(",").map(Number);
const FRAMES = 12;
// THROTTLE=N slows the browser's every thread N× (lab/scripts/cpu_throttle.mjs); the relay and server run free.
const THROTTLE = Number(process.env.THROTTLE || 1);
// RELAY_ARGS="--rate-kbit N …" shapes the link of every relay beyond its delay.
const RELAY_ARGS = (process.env.RELAY_ARGS || "").split(" ").filter(Boolean);

// STAGES swaps the three clients for the first-byte ladder: one rung of README.md per variant, on a
// cold profile only, since a warm visit spends none of what the ladder cuts.
const STAGES = process.env.STAGES?.split(",");
// OWN_HOST: both pages rendered by client/viewer/page.sh, the certificate trusted for both, pinned by the file's alone.
const OWN_HOST = Boolean(process.env.OWN_HOST);
const RENDERED = ["viewer-file", "viewer-own-host"];
// NGINX: static.test speaks HTTP/2 alone, alt.test adds Alt-Svc for HTTP/3, h3.test Alt-Svc and an HTTPS record;
// a transport on 443 listens on wtIp, since nginx's HTTP/3 holds UDP 443 on the page's address.
const NGINX = process.env.NGINX_ROOTFS;
// TUN: kernel TCP pays its own slow start (docs/rig-limits.md §3); the servers live in the relay's namespace.
const TUN = Boolean(process.env.TUN);
if (TUN && !(NGINX && RELAY_ARGS.includes("--rate-kbit"))) throw new Error("TUN needs NGINX_ROOTFS and a --rate-kbit in RELAY_ARGS");
const TUN_SERVER = "10.77.0.2";
// The decoder's WASM, which nginx's HTTP/3 sent ahead of later small answers (first-visit-round-trips.md).
const WASM_PRELOAD = '  <link rel="preload" as="fetch" href="/client/decode/wasm/vendor/openjph/openjphjs.wasm" />\n';
const NO_WASM_PRELOAD = "lab/page-open/no-wasm-preload.html";
const RELEASE_PLANES = {
  today: { page: "static.test", wt: "static.test" },
  "h3-alt-svc": { page: "alt.test", wt: "alt.test" },
  "h3-record": { page: "h3.test", wt: "h3.test" },
  "h3-record+wt-443": { page: "h3.test", wt: "wt.test", wtPort: 443, wtIp: "127.0.0.2" },
  "h3-record+wt-443+hint": { page: "h3.test", wt: "wt.test", wtPort: 443, wtIp: "127.0.0.2", hint: true },
  "today+wt-443": { page: "static.test", wt: "static.test", wtPort: 443, wtIp: "127.0.0.1" },
};
const FAIR_PLANES = {
  today: RELEASE_PLANES.today,
  "h3-record": RELEASE_PLANES["h3-record"],
  "today-no-wasm-preload": { ...RELEASE_PLANES.today, doc: "no-wasm-preload.html" },
  "h3-record-no-wasm-preload": { ...RELEASE_PLANES["h3-record"], doc: "no-wasm-preload.html" },
};
// The product viewer reports through its lab hook, lab/viewer/levers.js, which nginx serves from /lab/;
// a `reader-*` arm asks no lab parameter, so the page loads as a reader's does.
const VIEWER_PLANES = {
  "viewer-today": { ...RELEASE_PLANES.today, viewer: true },
  "viewer-h3-record": { ...RELEASE_PLANES["h3-record"], viewer: true },
  "reader-today": { ...RELEASE_PLANES.today, reader: true },
  "reader-h3-record": { ...RELEASE_PLANES["h3-record"], reader: true },
};
// The transport's port, the page on HTTP/2 in each: first-visit-round-trips.md §The port's lookup.
const PORT = process.env.VIEWER === "port";
const PORT_PLANES = {
  "reader-today": { ...RELEASE_PLANES.today, reader: true },
  "reader-hint": { ...RELEASE_PLANES.today, reader: true, hint: true },
  "reader-wt-443": { ...RELEASE_PLANES.today, reader: true, wtPort: 443 },
};
const HINTED = "client/viewer/index-hint.html";
// When a worker first builds a WebTransport and when its session is ready, epoch ms: the downloader dials from its worker.
const DIAL_MARKS = () => {
  const marks = (globalThis.__wtpacsDial = {});
  const at = () => performance.timeOrigin + performance.now();
  globalThis.WebTransport = new Proxy(globalThis.WebTransport, {
    construct(Real, args) {
      const wt = Reflect.construct(Real, args);
      marks.dialed ??= at();
      wt.ready.then(() => (marks.session ??= at()), () => {});
      return wt;
    },
  });
};
// When the viewer first shows frame 1 as painted ("1 / n", no " · …") and its status line the fill: ms from navigation.
const STATUS_MARKS = () => addEventListener("DOMContentLoaded", () => {
  const [number, status] = ["number", "status"].map((id) => document.getElementById(id));
  const open = (globalThis.__wtpacsOpen = {});
  new MutationObserver(() => {
    const t = Math.round(performance.now());
    if (status.textContent.startsWith("error:")) globalThis.__wtpacsError ??= status.textContent;
    if (/^1 \/ \d+$/.test(number.textContent)) open.frameMark ??= t;
    if (/ · fill \d/.test(status.textContent)) (open.fillMark ??= t), (globalThis.__wtpacsDone = true);
  }).observe(document.body, { childList: true, characterData: true, subtree: true });
});
if (process.env.VIEWER && !TUN) throw new Error("VIEWER needs TUN");
// HOST=dns names each variant's page host and transport host; only h3.test has an HTTPS record.
const PLANES = PORT ? PORT_PLANES : process.env.VIEWER ? VIEWER_PLANES : TUN ? FAIR_PLANES : NGINX ? RELEASE_PLANES : {
  h2: { page: "static.test", wt: "static.test" },
  "h2+wt-ip": { page: "static.test", wt: "127.0.0.1" },
  "h2+wt-host": { page: "static.test", wt: "wt.test" },
  "h2+wt-hint": { page: "static.test", wt: "wt.test", hint: true },
  h3: { page: "h3.test", wt: "h3.test" },
  "h2+meta": { page: "static.test", wt: "static.test", meta: "downloader.html" },
  "h2+meta-first": { page: "static.test", wt: "static.test", meta: "meta-first.html" },
  "h3+meta": { page: "h3.test", wt: "h3.test", meta: "downloader.html" },
  "h3+meta-first": { page: "h3.test", wt: "h3.test", meta: "meta-first.html" },
};
// A series's metadata of ~120 KB gzipped. The page's `?meta=` preload is script-made, so it leaves after
// every parsed link; meta-first.html, written per run, parses one ahead of the config's.
const META = "lab/page-open/metadata.json";
const META_FIRST = "lab/page-open/meta-first.html";
const HOST = process.env.HOST || "dev";
const VARIANTS = STAGES
  ? Object.fromEntries(
      // HOST=dns serves the ladder from h3.test, the one name with an HTTPS record: HTTP/3.
      STAGES.map((s) => [s, (base, server) => `${HOST === "dns" ? "https://h3.test" : base}/lab/page-open/${BOOT_STAGES.includes(s) ? `boot/${s}` : "first-byte"}.html` +
        `?stage=${s}&frames=${FRAMES}` +
        `&wt=${encodeURIComponent(`https://127.0.0.1:${server.inn}/`)}&hash=${hash}`]),
    )
  : OWN_HOST
  ? Object.fromEntries(RENDERED.map((v) => [v, (base) => viewerAt(base, {}, `lab/page-open/${v}.html`)]))
  : HOST === "dns"
  ? Object.fromEntries(Object.entries(PLANES).map(([variant, p]) => [variant, (_, s) => {
      if (p.viewer) return viewerAt(`https://${p.page}`, {});
      if (p.reader) return `https://${p.page}/`;
      const q = new URLSearchParams();
      if (p.hint) q.set("dns", `https://${p.wt}:${wtPort(p, s)}`);
      if (p.meta) q.set("meta", `/${META}`);
      return `https://${p.page}/lab/page-open/${p.meta ?? p.doc ?? "downloader.html"}?${q}`;
    }]))
  : {
      downloader: (base) => `${base}/lab/page-open/downloader.html`,
      "downloader-wasm": (base) => `${base}/lab/page-open/downloader.html?transport=wasm`,
      viewer: (base) => viewerAt(base, {}),
      "viewer-wasm": (base) => viewerAt(base, { transport: "/client/transport/wasm/session-adapter.js" }),
    };
for (const variant of Object.keys(VARIANTS)) if (process.env.ONLY && !process.env.ONLY.split(",").includes(variant)) delete VARIANTS[variant];
/** The port the page dials: under TUN no relay stands between, so the server's own. */
function wtPort(plane, s) {
  return plane.wtPort ?? (TUN ? s.srv : s.inn);
}
const PROFILES = STAGES || HOST === "dns" ? ["cold"] : ["cold", "warm"];

// The product page reports through its lab hook, lab/viewer/levers.js, which only the dev host serves.
let viewerPosted = () => {};
const collector = createServer((req, res) => {
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", () => {
    if (req.url === "/result") viewerPosted(JSON.parse(body));
    res.writeHead(200, { "Access-Control-Allow-Origin": "*" }).end();
  });
});
await new Promise((r) => collector.listen(0, "127.0.0.1", r));
function viewerAt(base, opts, page = "") {
  const post = `http://127.0.0.1:${collector.address().port}/`;
  return `${base}/${page}?${new URLSearchParams({ opts: JSON.stringify(opts), post, origin: "navigation" })}`;
}

// HOST=dev (default) is server/dev-server.py, plaintext HTTP/1.1; h1 and h2 are nginx on the deploy
// template over TLS, without and with HTTP/2 — the handshakes a real host charges the page half.
// dns is h3-host on 443, HTTP/2 and HTTP/3, behind stub_dns.py one round trip away.
let nextPort = Number(process.env.PORT_BASE || 0);
const port = () => (nextPort ? nextPort++ : 30000 + ((Math.random() * 20000) | 0));
const TCP_SRV = port();
const TCP_IN = HOST === "dns" ? 443 : port();
const T = fs.mkdtempSync(path.join(os.tmpdir(), "r2-"));
const CFG = path.join(ROOT, "client/dev-transport.json");
const CFG_BAK = fs.existsSync(CFG) ? fs.readFileSync(CFG) : null;
const kids = [];

function start(cmd, args, out) {
  const p = spawn(cmd, args, { cwd: ROOT, stdio: ["ignore", out, out] });
  kids.push(p);
  return p;
}

function stop() {
  for (const p of kids) p.kill();
  collector.close();
  if (CFG_BAK) fs.writeFileSync(CFG, CFG_BAK);
  if (HOST === "dns") for (const f of [META, META_FIRST, NO_WASM_PRELOAD, HINTED]) fs.rmSync(path.join(ROOT, f), { force: true });
  for (const v of RENDERED) fs.rmSync(path.join(ROOT, `lab/page-open/${v}.html`), { force: true });
  removeBoot();
  fs.rmSync(T, { recursive: true, force: true });
}
process.on("exit", stop);

// A real series: the downloader variant decodes what it gets, so random bytes would not do.
execFileSync("cargo", ["build", "-q", "-p", "series-server", "-p", "pack-series"], { cwd: ROOT });
const BIN = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "debug");
const SERVERS = (process.env.SERVERS || `=${path.join(BIN, "series-server")}`).split(",").map((s) => {
  const [name, bin] = s.split("=");
  return { name, bin, srv: port(), inn: port() };
});
if (PORT && SERVERS[0].srv !== 4433) throw new Error("VIEWER=port dials 4433: PORT_BASE=4432");
const label = (variant, server) => (server.name ? `${variant}@${server.name}` : variant);
const CELLS = Object.keys(VARIANTS).flatMap((variant) => SERVERS.map((server) => ({ variant, server })));
execFileSync("bash", ["-c", `openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 \
  -keyout ${T}/key.pem -out ${T}/cert.pem -days 2 -nodes -subj '/CN=localhost' \
  -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' \
  -addext 'extendedKeyUsage=serverAuth' \
  -addext 'subjectAltName=DNS:localhost,DNS:static.test,DNS:alt.test,DNS:h3.test,DNS:wt.test,IP:127.0.0.1' 2>/dev/null`]);
// A HOST page is served on this certificate, trusted through an NSS store of the browser's own:
// Chrome caches nothing whose certificate had an error, so ignoring the error would re-fetch every
// worker script on the page's path.
if (HOST !== "dev") {
  execFileSync("bash", ["-c", `mkdir -p ${T}/home/.pki/nssdb && certutil -N -d sql:${T}/home/.pki/nssdb --empty-password \
    && certutil -A -d sql:${T}/home/.pki/nssdb -n page -t P,, -i ${T}/cert.pem`]);
}
const spki = execFileSync("bash", ["-c", `openssl x509 -in ${T}/cert.pem -pubkey -noout | openssl pkey -pubin -outform DER \
  | openssl dgst -sha256 -binary | base64`]).toString().trim();
const hash = execFileSync("bash", [
  "-c",
  `openssl x509 -in ${T}/cert.pem -outform DER | openssl dgst -sha256 | awk '{print $2}'`,
]).toString().trim();

fs.mkdirSync(path.join(T, "frames"));
const src = path.join(ROOT, "lab/fixtures/decode_c512");
const codestreams = fs.readdirSync(src).filter((f) => f.endsWith(".j2c")).sort();
if (!codestreams.length) throw new Error(`no codestreams in ${src} — lab/scripts/gen_htj2k_fixtures.sh`);
for (let i = 0; i < FRAMES; i++) {
  fs.copyFileSync(
    path.join(src, codestreams[i % codestreams.length]),
    path.join(T, "frames", `${String(i).padStart(3, "0")}.htj2k`),
  );
}
fs.writeFileSync(path.join(T, "metadata.json"), JSON.stringify({ frameCount: FRAMES }));
const anHourAgo = new Date(Date.now() - 3600e3);
fs.utimesSync(path.join(T, "metadata.json"), anHourAgo, anHourAgo);
execFileSync(path.join(BIN, "pack-series"), [
  "--metadata", path.join(T, "metadata.json"),
  "--frames", path.join(T, "frames"),
  "--output", path.join(T, "series.sbnd"),
]);

if (STAGES?.some((s) => BOOT_STAGES.includes(s))) console.error("boot bytes", buildBoot());
if (OWN_HOST) {
  if (SERVERS.length > 1) throw new Error("OWN_HOST renders one page for one server's port");
  const index = fs.readFileSync(path.join(ROOT, "client/viewer/index.html"));
  for (const [v, where] of [[RENDERED[0], ["--transport-file", "/wt/dev-transport.json"]], [RENDERED[1], ["--wt-port", String(SERVERS[0].inn)]]]) {
    const out = path.join(ROOT, `lab/page-open/${v}.html`);
    fs.writeFileSync(out, execFileSync(path.join(ROOT, "client/viewer/page.sh"), where, { input: index }));
    fs.utimesSync(out, new Date(Date.now() - 3600e3), new Date(Date.now() - 3600e3));
  }
}
// QUIC takes no root but a known one or a forced origin's; the file's page pins the hash besides.
const TRUST_ARGS = OWN_HOST ? [`--ignore-certificate-errors-spki-list=${spki}`, `--origin-to-force-quic-on=127.0.0.1:${SERVERS[0].inn}`] : [];

/** `cmd args` run in the network namespace `ns`, or in this one. */
function startIn(ns, cmd, args, out) {
  return ns ? start("nsenter", [`--net=${ns}`, cmd, ...args], out) : start(cmd, args, out);
}
if (!TUN) for (const s of SERVERS) serve(s);
function serve(s, ns, at = s.srv) {
  return startIn(ns, s.bin, [
    "--port", String(at), "--series", path.join(T, "series.sbnd"),
    "--cert-pem", path.join(T, "cert.pem"), "--key-pem", path.join(T, "key.pem"),
    // Inert for a variant that sends no `?ask=`, so every variant runs on one server. R1's variant needs it.
    "--opening-ask",
    // A transport on a name of its own admits the page origins, as its deploy would have to; a list replaces the default.
    ...(NGINX ? ["static", "alt", "h3"].flatMap((n) => ["--allow-origin", `https://${n}.test`]) : []),
  ], fs.openSync(path.join(T, `server${s.name}.log`), "a"));
}
if (HOST === "dev") {
  start("python3", ["server/dev-server.py", "--port", String(TCP_SRV), "--metadata", path.join(T, "metadata.json")],
    fs.openSync(path.join(T, "static.log"), "a"));
} else if (HOST === "dns") {
  fs.writeFileSync(path.join(ROOT, META), metadata(2200));
  const page = fs.readFileSync(path.join(ROOT, "lab/page-open/downloader.html"), "utf8");
  const config = '  <link rel="preload" as="fetch" href="/wt/dev-transport.json" crossorigin />';
  if (!page.includes(config)) throw new Error("downloader.html has no config preload to put the metadata ahead of");
  fs.writeFileSync(path.join(ROOT, META_FIRST),
    page.replace(config, `  <link rel="preload" as="fetch" href="/${META}" crossorigin="anonymous" />\n${config}`));
  if (!page.includes(WASM_PRELOAD)) throw new Error("downloader.html has no decoder WASM preload to drop");
  fs.writeFileSync(path.join(ROOT, NO_WASM_PRELOAD), page.replace(WASM_PRELOAD, ""));
  if (NGINX) {
    releaseNginx();
    if (!TUN) nginxIn();
  }
  else {
    execFileSync("go", ["build", "-o", path.join(T, "h3-host"), "."], { cwd: path.join(ROOT, "lab/page-open/h3-host") });
    start(path.join(T, "h3-host"), [ROOT, `127.0.0.1:${TCP_SRV}`, `${T}/cert.pem`, `${T}/key.pem`],
      fs.openSync(path.join(T, "static.log"), "a"));
  }
  fs.writeFileSync(path.join(T, "resolv.conf"), "nameserver 127.0.0.1\n");
  fs.writeFileSync(path.join(T, "chrome"), `#!/bin/sh\nexec unshare -m sh -c 'mount --bind ${T}/resolv.conf ` +
    `/etc/resolv.conf && exec "$0" "$@"' ${process.env.CHROME_PATH || chromium.executablePath()} "$@"\n`, { mode: 0o755 });
} else {
  const site = fs.readFileSync(path.join(ROOT, "deploy/nginx/wt-pacs.conf.template"), "utf8")
    .replace(/\$\{SERIES\}/g, "us_cine_smoke")
    .replace(/\/srv\/wt-pacs/g, ROOT)
    .replace(/listen\s+8765;/, `listen 127.0.0.1:${TCP_SRV} ssl${HOST === "h2" ? " http2" : ""};\n` +
      `    ssl_certificate ${T}/cert.pem;\n    ssl_certificate_key ${T}/key.pem;`);
  fs.writeFileSync(path.join(T, "site.conf"), site);
  fs.mkdirSync(path.join(T, "ngx"));
  fs.writeFileSync(path.join(T, "nginx.conf"),
    `pid ${T}/nginx.pid;\nerror_log ${T}/nginx-error.log error;\nevents {}\nhttp {\n  access_log off;\n` +
    ["client_body", "proxy", "fastcgi", "uwsgi", "scgi"].map((d) => `  ${d}_temp_path ${T}/ngx;\n`).join("") +
    `  include ${T}/site.conf;\n}\n`);
  start("nginx", ["-c", path.join(T, "nginx.conf"), "-g", "daemon off;"], fs.openSync(path.join(T, "static.log"), "a"));
}
/** The deploy template as entrypoint.sh renders it with TLS, once per page name, HTTP/2 and HTTP/3 on one port. */
function releaseNginx() {
  const [head, body] = fs.readFileSync(path.join(ROOT, "deploy/nginx/wt-pacs.conf.template"), "utf8")
    .replace("alias /srv/wt-pacs/wt/dev-transport.json", `alias ${CFG}`)
    .replace("alias /studies/${SERIES}.metadata.json", `alias ${T}/metadata.json`)
    .replace(/\/srv\/wt-pacs/g, ROOT)
    .replace("/etc/nginx/mime.types", `${NGINX}/etc/nginx/mime.types`)
    .replace(/\$\{SERIES\}/g, "us_cine_smoke").replace(/\$\{EXACT_SERIES\}/g, "")
    .replace("${WT_ORIGINS}", ["static", "alt", "h3", "wt"].map((n) => `https://${n}.test:*`).join(" "))
    .replace("${VISIT_REPORT}", "").replace("${WEBSOCKET}", "")
    // The downloader's inline script is not 'self': the policy goes, as h3-host sent none.
    .replace(/^\s*add_header Content-Security-Policy .*\n/m, "")
    .split(/^(?=server \{)/m);
  const at = TUN ? TCP_IN : `127.0.0.1:${TCP_SRV}`;
  const site = (name, altSvc, first) => body
    .replace(/listen\s+\$\{HTTP_LISTEN\};\s*\$\{TLS_LISTEN\}/, `listen ${at} ssl;${PORT ? "" : ` listen ${at} quic${first ? " reuseport" : ""};`}\n` +
      `    http2 on; ssl_certificate ${T}/cert.pem; ssl_certificate_key ${T}/key.pem;` +
      (altSvc ? `\n    add_header Alt-Svc 'h3=":443"; ma=86400' always;` : ""))
    .replace("server_name  _;", `server_name  ${name};`);
  const sites = head + site("static.test", false, true) + site("alt.test", true) + site("h3.test", true);
  fs.mkdirSync(path.join(T, "ngx"));
  const conf = (name, text) => {
    fs.writeFileSync(path.join(T, `site${name}.conf`), text);
    fs.writeFileSync(path.join(T, `nginx${name}.conf`),
      `user root;\npid ${T}/nginx.pid;\nerror_log ${T}/nginx-error.log error;\nevents {}\nhttp {\n  access_log off;\n` +
      ["client_body", "proxy", "fastcgi", "uwsgi", "scgi"].map((d) => `  ${d}_temp_path ${T}/ngx;\n`).join("") +
      `  include ${T}/site${name}.conf;\n}\n`);
  };
  conf("", sites);
  if (!PORT) return;
  // The build row's hint, as nginx's entrypoint would render it from WT_URL: before every fetch the page asks.
  const index = fs.readFileSync(path.join(ROOT, "client/viewer/index.html"), "utf8");
  const title = "<title>wt-pacs viewer</title>\n";
  if (!index.includes(title)) throw new Error("index.html has no title to put the hint after");
  fs.writeFileSync(path.join(ROOT, HINTED), index.replace(title, `${title}<link rel="dns-prefetch" href="https://static.test:4433">\n`));
  fs.utimesSync(path.join(ROOT, HINTED), new Date(Date.now() - 3600e3), new Date(Date.now() - 3600e3));
  conf("-hint", sites.replaceAll("rewrite ^ /client/viewer/index.html last;", `rewrite ^ /${HINTED} last;`));
}
// Under TUN nginx's TCP takes CUBIC, Linux's default, not the container's BBR, which a namespace cannot change (rig-limits.md §3).
if (TUN) execFileSync("musl-gcc", ["-shared", "-fPIC", "-o", `${T}/tcp_cc.so`, "lab/stream-shape/tcp_cc.c"], { cwd: ROOT });
function nginxIn(ns, name = "") {
  const loader = path.join(NGINX, "lib/ld-musl-x86_64.so.1");
  const cc = TUN ? ["WTPACS_TCP_CC=cubic", loader, "--preload", `${T}/tcp_cc.so`] : [loader];
  return startIn(ns, "env", [...cc, "--library-path", `${NGINX}/lib:${NGINX}/usr/lib`,
    path.join(NGINX, "usr/sbin/nginx"), "-e", path.join(T, "nginx-error.log"), "-c", path.join(T, `nginx${name}.conf`), "-g", "daemon off;"],
    fs.openSync(path.join(T, "static.log"), "a"));
}
// Chrome takes QUIC only from a known root, except for hosts named here; port 9 is never visited,
// so it lifts that check for h3.test without forcing QUIC on it.
const DNS_ARGS = HOST === "dns" ? [`--origin-to-force-quic-on=h3.test:9${NGINX ? ",alt.test:9" : ""}`] : [];
const DNS_ENV = HOST === "dns" ? { no_proxy: `${process.env.no_proxy ?? ""},.test`, NO_PROXY: `${process.env.NO_PROXY ?? ""},.test` } : {};
// An hour old, as a deployed config would be: one written seconds ago is revalidated (rig-limits.md §6).
function pointAt(s, host = "127.0.0.1", port = TUN ? s.srv : s.inn) {
  fs.writeFileSync(CFG, JSON.stringify({ wt_url: `https://${host}:${port}/`, cert_sha256: hash }) + "\n");
  const then = new Date(Date.now() - 3600e3);
  fs.utimesSync(CFG, then, then);
}
await new Promise((r) => setTimeout(r, 2000));

const base = `${HOST === "dev" ? "http" : "https"}://127.0.0.1:${TCP_IN}`;
const rows = [];

function browserPid(profileDir) {
  for (const p of fs.readdirSync("/proc").filter((p) => /^\d+$/.test(p))) {
    try {
      const cmd = fs.readFileSync(`/proc/${p}/cmdline`, "utf8");
      if (cmd.includes(`--user-data-dir=${profileDir}`) && !cmd.includes("--type=")) return Number(p);
    } catch { /* exited while listed */ }
  }
  throw new Error(`no browser on ${profileDir}`);
}

// What each boot rung carries rather than fetches: a visit that fetched one is not that rung.
const BOOT_SKIPS = {
  bundle: ["/client/transport/downloader.js", "/client/transport/ts/dist/session.js"],
  blob: ["/client/transport/downloader.js"],
  both: ["/client/transport/downloader.js", "/client/transport/ts/dist/session.js"],
  page: ["/client/transport/downloader.js", "/client/transport/ts/dist/session.js", "/client/transport/consumer.js"],
};

// Every visit that decodes a fill must hand back the pixels the first such visit did, frame by frame.
let pixelsRef = null;
const pixelsHeld = { same: 0, differ: [] };
function holdPixels(variant, pixels) {
  if (!pixels) return;
  if (pixels.length !== FRAMES || pixels.some((p) => !p)) throw new Error(`${variant}: ${pixels.filter(Boolean).length} of ${FRAMES} frames`);
  pixelsRef ??= { variant, pixels };
  if (pixels.every((p, i) => p === pixelsRef.pixels[i])) pixelsHeld.same++;
  else pixelsHeld.differ.push(variant);
}

async function visit(ctx, variant, server) {
  const page = await ctx.newPage();
  if (HOST === "dns" && (PLANES[variant]?.viewer || PLANES[variant]?.reader)) await page.addInitScript(STATUS_MARKS);
  const workers = [];
  if (PORT) page.on("worker", (w) => workers.push(w.evaluate(DIAL_MARKS).then(() => w, () => null)));
  const asked = [];
  ctx.on("request", (r) => asked.push(new URL(r.url()).pathname));
  let err = null;
  page.on("pageerror", (e) => (err = e.message));
  const timeout = 120000 * THROTTLE;
  const posted = variant.startsWith("viewer") && new Promise((resolve) => (viewerPosted = resolve));
  await page.goto(VARIANTS[variant](base, server), { waitUntil: "commit" });
  const late = () => new Promise((_, no) => setTimeout(() => no(new Error(`no result in ${timeout} ms`)), timeout));
  const viewer = posted && (await Promise.race([posted, late()]));
  if (!posted) await page.waitForFunction(() => globalThis.__wtpacsDone || globalThis.__wtpacsError, null, { timeout });
  // The document's own fetch: `page` when its last byte landed, `tls` what its TLS handshake took.
  const out = await page.evaluate(() => {
    const n = performance.getEntriesByType("navigation")[0];
    const tls = n.secureConnectionStart > 0 ? n.connectEnd - n.secureConnectionStart : 0;
    return {
      open: {
        page: Math.round(n.responseEnd), tls: Math.round(tls), dns: Math.round(n.domainLookupEnd - n.domainLookupStart),
        proto: n.nextHopProtocol, ...globalThis.__wtpacsOpen,
      },
      origin: performance.timeOrigin,
      // Each response: when it was asked for and when its last byte landed.
      landed: performance.getEntriesByType("resource").filter((r) => r.responseEnd > 0)
        .map((r) => [new URL(r.name).pathname, Math.round(r.requestStart), Math.round(r.responseEnd)]),
      error: globalThis.__wtpacsError ?? null,
      pixels: globalThis.__wtpacsPixels ?? null,
    };
  });
  if (PORT) Object.assign(out.open, await dialMarks(workers, out.origin));
  await page.close();
  if (out.error || err) throw new Error(out.error || err);
  const usedWasm = asked.includes("/client/transport/wasm/pkg/transport_wasm_bg.wasm");
  if (usedWasm !== variant.endsWith("-wasm")) throw new Error(`${variant} ${usedWasm ? "fetched" : "never fetched"} the WASM client`);
  const readFile = asked.includes("/wt/dev-transport.json");
  if (OWN_HOST && readFile !== (variant === "viewer-file")) throw new Error(`${variant} ${readFile ? "read" : "never read"} the transport file`);
  if (viewer) return { ...out.open, ...viewerOpen(variant, viewer, out.landed), landed: out.landed };
  if (PLANES[variant]?.reader) return { ...out.open, ...readerOpen(variant, asked, out), ...(PORT && { looked: lookups(out.origin) }), landed: out.landed };
  holdPixels(variant, out.pixels);
  const wrong = (BOOT_SKIPS[variant] ?? []).filter((f) => asked.includes(f));
  if (wrong.length) throw new Error(`${variant} fetched ${wrong.join(", ")}, which it carries`);
  return { ...out.open, landed: out.landed };
}

/** The product page's milestones, ms from navigation: the config landed, frame 0 and the last frame in the page. */
function viewerOpen(variant, r, landed) {
  if (r.error || r.failures.length) throw new Error(r.error ?? r.failures[0].reason);
  holdPixels(variant, Array.from({ length: FRAMES }, (_, i) => r.sha[i]));
  const at = new Map(r.frames.map((f) => [f.i, f.page - r.issuedAt]));
  return { config: landed.find(([p]) => p === "/wt/dev-transport.json")?.[2], frame: at.get(0), fill: Math.max(...at.values()) };
}

/** A reader's open: the config's last byte from Resource Timing, frame 0 and the fill from the status line. */
function readerOpen(variant, asked, { landed, open }) {
  const lab = asked.filter((p) => p.startsWith("/lab/"));
  if (lab.length) throw new Error(`${variant} fetched ${lab[0]}: not a reader's page`);
  return { config: landed.find(([p]) => p === "/wt/dev-transport.json")?.[2], frame: open.frameMark, fill: open.fillMark };
}

/** The dial's marks from whichever worker dialled, ms from the page's navigation; none if the marks missed it. */
async function dialMarks(workers, origin) {
  for (const w of await Promise.all(workers)) {
    const m = w && (await w.evaluate(() => globalThis.__wtpacsDial).catch(() => null));
    if (m?.dialed) return { dialed: Math.round(m.dialed - origin), session: m.session && Math.round(m.session - origin) };
  }
  return {};
}

/** The stand-in resolver's questions since `origin` (epoch ms): name, type, ms from navigation. */
function lookups(origin) {
  return fs.readFileSync(path.join(T, "dns.log"), "utf8").trim().split("\n").map((l) => l.split(" "))
    .filter(([t]) => Number(t) * 1000 >= origin - 1000).map(([t, name, type]) => [name, Number(type), Math.round(Number(t) * 1000 - origin)]);
}

// A relay per visit: its self-timing tally is the visit's, and a visit it was late for is VOID.
async function relaysUp(rtt, tag, plane = {}) {
  const logs = [];
  // Real-time, so a fill's decoders on every core do not preempt the instrument.
  const relay = (args, name) => {
    logs.push(path.join(T, `${name}-${tag}.log`));
    const rt = ["chrt", "-f", "50", "python3", ...args];
    const [cmd, ...rest] = process.env.RELAY_CPU ? ["taskset", "-c", process.env.RELAY_CPU, ...rt] : rt;
    return start(cmd, rest, fs.openSync(logs.at(-1), "a"));
  };
  const procs = TUN ? await tunUp(rtt, relay, logs, plane) : SERVERS.map((s, i) => relay([
    "lab/scripts/link_impair.py", "--self-timing",
    "--udp", `${plane.wtPort ?? s.inn}:${s.srv}`, ...(plane.wtIp ? ["--listen-ip", plane.wtIp] : []),
    ...(i || HOST === "dns" ? [] : ["--tcp", `${TCP_IN}:${TCP_SRV}`]),
    "--delay-ms", String(rtt / 2), ...RELAY_ARGS,
  ], `relay${i}`));
  if (HOST === "dns" && !TUN) {
    procs.push(relay([
      "lab/scripts/link_impair.py", "--self-timing", "--tcp", `${TCP_IN}:${TCP_SRV}`,
      // The transport on the page's own address and port takes UDP 443 from the page's HTTP/3.
      ...(plane.wtIp === "127.0.0.1" && plane.wtPort === TCP_IN ? [] : ["--udp", `${TCP_IN}:${TCP_SRV}`]),
      "--delay-ms", String(rtt / 2),
    ], "relay-page"));
    procs.push(start("python3", ["lab/page-open/stub_dns.py", "--delay-ms", String(rtt), "--h3", "h3.test",
      ...(NGINX ? ["--a", "wt.test=127.0.0.2"] : [])],
      fs.openSync(path.join(T, `dns-${tag}.log`), "a")));
  }
  await new Promise((r) => setTimeout(r, 1000));
  return async () => {
    await Promise.all(procs.map((p) => new Promise((r) => (p.exitCode != null ? r() : (p.once("exit", r), p.kill())))));
    // A drop is the link's queue (overflowed) or the rig's (unread): each visit's tally goes with the run.
    if (TUN) process.stderr.write(`${tag}: ${fs.readFileSync(logs[0], "utf8").match(/^tun .*$/m)?.[0]}\n`);
    return logs.some((l) => fs.readFileSync(l, "utf8").includes("VOID"));
  };
}

/** One relay on the packet path, the servers in its namespace, the resolver beside the browser. */
async function tunUp(rtt, relay, logs, plane) {
  const procs = [relay(["lab/scripts/link_impair.py", "--self-timing", "--tun", "--delay-ms", String(rtt / 2), ...RELAY_ARGS], "relay-tun")];
  let ns;
  for (let i = 0; i < 100 && !ns; i++) {
    await new Promise((r) => setTimeout(r, 50));
    ns = fs.readFileSync(logs[0], "utf8").match(/server_netns=(\S+)/)?.[1];
  }
  if (!ns) throw new Error(`no READY from the TUN relay: ${logs[0]}`);
  procs.push(...SERVERS.map((s) => serve(s, ns, plane.wtPort)), nginxIn(ns, plane.hint ? "-hint" : ""));
  procs.push(start("python3", ["lab/page-open/stub_dns.py", "--delay-ms", String(rtt), "--h3", "h3.test",
    "--a", ...["static", "alt", "h3", "wt"].map((n) => `${n}.test=${TUN_SERVER}`)], fs.openSync(path.join(T, "dns.log"), "a")));
  return procs;
}

let voided = 0;
let failed = 0;
for (const rtt of RTTS) {
  for (let round = 0; round < ROUNDS; round++) {
    let prev = null;
    for (const { variant, server } of order(CELLS, round)) {
      const plane = HOST === "dns" ? PLANES[variant] : undefined;
      pointAt(server, plane?.wt, plane && wtPort(plane, server));
      const name = label(variant, server);
      const relaysDown = await relaysUp(rtt, `${name}-${rtt}-${round}`, plane);
      // A fresh profile is what makes the cold variant cold: no HTTP cache, no compiled-code cache.
      const dir = fs.mkdtempSync(path.join(os.tmpdir(), "r2p-"));
      const netlog = process.env.NETLOG
        ? [`--log-net-log=${path.resolve(process.env.NETLOG, `${name}-${rtt}-${round}.json`)}`,
          "--net-log-capture-mode=Everything"]
        : [];
      const ctx = await chromium.launchPersistentContext(dir, {
        headless: true,
        executablePath: HOST === "dns" ? path.join(T, "chrome") : process.env.CHROME_PATH || chromium.executablePath(),
        args: ["--disable-background-networking", ...netlog, ...DNS_ARGS, ...TRUST_ARGS],
        ...(HOST === "dev" ? {} : { env: { ...process.env, HOME: `${T}/home`, ...DNS_ENV } }),
      });
      const unthrottle = THROTTLE > 1 ? throttleTree(browserPid(dir), THROTTLE) : () => {};
      const visits = [];
      try {
        for (const profile of PROFILES) visits.push({ rtt, round, variant: name, prev, profile, ...(await visit(ctx, variant, server)) });
      } catch (e) {
        failed++;
        process.stderr.write(`rtt=${rtt} ${name}: ${e.message.split("\n")[0]}\n`);
      }
      unthrottle();
      await ctx.close();
      fs.rmSync(dir, { recursive: true, force: true });
      if (await relaysDown()) {
        voided++;
        process.stderr.write(`rtt=${rtt} ${name} round ${round}: VOID, the relay was late\n`);
      } else rows.push(...visits);
      prev = name;
    }
  }
  process.stderr.write(`rtt ${rtt} done\n`);
}

const median = (a) => a.slice().sort((x, y) => x - y)[a.length >> 1];
const MILESTONES = ["tls", ...(HOST === "dns" ? ["dns"] : []), "page", "script", "config", "dialed", "session", "frame", "fill"];
function fit(variant, profile, key) {
  const xs = [];
  const ys = [];
  for (const rtt of RTTS) {
    const v = rows.filter((r) => r.variant === variant && r.profile === profile && r.rtt === rtt && r[key] != null);
    if (!v.length) return null;
    xs.push(rtt);
    ys.push(median(v.map((r) => r[key])));
  }
  const mx = xs.reduce((a, b) => a + b) / xs.length;
  const my = ys.reduce((a, b) => a + b) / ys.length;
  const slope =
    xs.reduce((a, x, i) => a + (x - mx) * (ys[i] - my), 0) / xs.reduce((a, x) => a + (x - mx) ** 2, 0);
  return { slope, fixed: my - slope * mx, at: Object.fromEntries(xs.map((x, i) => [x, ys[i]])) };
}

const LABELS = Object.keys(VARIANTS).flatMap((variant) => SERVERS.map((s) => label(variant, s)));
function byPredecessor(key, pairs) {
  console.log(`\n${key}, ms, each lead by the predecessor it ran after, rounds in brackets`);
  for (const rtt of RTTS) {
    for (const profile of PROFILES) {
      const at = rows.filter((r) => r.rtt === rtt && r.profile === profile);
      console.log(`${rtt} ms, ${profile}`);
      for (const line of leadsByPredecessor(at.map((r) => ({ round: r.round, unit: r.variant, prev: r.prev, v: r[key] })), LABELS, pairs)) console.log(line);
    }
  }
}
const W = Math.max(11, ...LABELS.map((l) => l.length));
console.log(
  `\nhost ${HOST}, cpu ${THROTTLE}x\n${"variant".padEnd(W)} ${"profile".padEnd(8)} ${"milestone".padEnd(10)} ` +
    `${"round trips".padStart(11)} ${"fixed ms".padStart(9)}  ` +
    RTTS.map((r) => `${r} ms`.padStart(8)).join(" "),
);
for (const variant of LABELS) {
  for (const profile of PROFILES) {
    for (const key of MILESTONES) {
      const f = fit(variant, profile, key);
      if (!f) continue;
      console.log(
        `${variant.padEnd(W)} ${profile.padEnd(8)} ${key.padEnd(10)} ` +
          `${f.slope.toFixed(2).padStart(11)} ${f.fixed.toFixed(0).padStart(9)}  ` +
          RTTS.map((r) => f.at[r].toFixed(0).padStart(8)).join(" "),
      );
    }
  }
}

if (SERVERS.length > 1) {
  console.log(`\nms at each round trip: median [min-max], and rounds each server beat ${SERVERS[0].name} in`);
  for (const variant of Object.keys(VARIANTS)) {
    for (const profile of PROFILES) {
      for (const key of MILESTONES) {
        for (const s of SERVERS) {
          const cells = RTTS.map((rtt) => {
            const of = (name) => rows.filter((r) => r.variant === name && r.profile === profile && r.rtt === rtt && r[key] != null);
            const mine = of(label(variant, s));
            if (!mine.length) return "-";
            const v = mine.map((r) => r[key]).sort((x, y) => x - y);
            const ref = new Map(of(label(variant, SERVERS[0])).map((r) => [r.round, r[key]]));
            const won = mine.filter((r) => ref.has(r.round) && r[key] < ref.get(r.round)).length;
            return `${median(v).toFixed(0)} [${v[0].toFixed(0)}-${v.at(-1).toFixed(0)}] ${won}/${mine.length}`;
          });
          console.log(`${label(variant, s).padEnd(W)} ${profile.padEnd(6)} ${key.padEnd(8)} ${cells.join("   ")}`);
        }
      }
    }
  }
}
if (SERVERS.length > 1) {
  byPredecessor("frame", Object.keys(VARIANTS).flatMap((variant) => SERVERS.slice(1).map((s) => [label(variant, s), label(variant, SERVERS[0])])));
}
const CLIENT_PAIRS = OWN_HOST ? [RENDERED.slice().reverse()]
  : LABELS.filter((l) => l.endsWith("-wasm") && LABELS.includes(l.slice(0, -5))).map((l) => [l, l.slice(0, -5)]);
if (CLIENT_PAIRS.length) {
  console.log(`\nthe first − the second in the same round (wasm − ts, or own host − file), ms: median [min-max], and the rounds the first was earlier in; ${voided} visits VOID, ${failed} failed`);
  for (const [wasm, ts] of CLIENT_PAIRS) for (const profile of PROFILES) for (const key of ["config", "session", "frame", "fill"]) {
    const cells = RTTS.map((rtt) => {
      const of = (name) => rows.filter((r) => r.variant === name && r.profile === profile && r.rtt === rtt && r[key] != null);
      const ref = new Map(of(ts).map((r) => [r.round, r[key]]));
      const d = of(wasm).filter((r) => ref.has(r.round)).map((r) => r[key] - ref.get(r.round)).sort((x, y) => x - y);
      return d.length ? `${median(d) >= 0 ? "+" : ""}${median(d).toFixed(0)} [${d[0].toFixed(0)}-${d.at(-1).toFixed(0)}] ${d.filter((x) => x < 0).length}/${d.length}` : "-";
    });
    if (cells.some((c) => c !== "-")) console.log(`${wasm.padEnd(W)} ${profile.padEnd(6)} ${key.padEnd(8)} ${cells.join("   ")}`);
  }
  byPredecessor("frame", CLIENT_PAIRS);
}
if (STAGES) {
  const first = LABELS[0];
  console.log(`\nms at each round trip: median [min-max], and rounds each variant beat ${first} in; ${voided} visits VOID and dropped, ${failed} failed`);
  for (const key of ["config", "session", "frame"]) {
    for (const variant of LABELS) {
      const cells = RTTS.map((rtt) => {
        const mine = rows.filter((r) => r.variant === variant && r.rtt === rtt && r[key] != null);
        if (!mine.length) return "-";
        const v = mine.map((r) => r[key]).sort((x, y) => x - y);
        const ref = new Map(rows.filter((r) => r.variant === first && r.rtt === rtt).map((r) => [r.round, r[key]]));
        const won = mine.filter((r) => ref.get(r.round) != null && r[key] < ref.get(r.round)).length;
        return `${median(v).toFixed(0)} [${v[0].toFixed(0)}-${v.at(-1).toFixed(0)}] ${won}/${mine.length}`;
      });
      if (cells.some((c) => c !== "-")) console.log(`${variant.padEnd(W)} ${key.padEnd(8)} ${cells.join("   ")}`);
    }
  }
  byPredecessor("session", LABELS.slice(1).map((variant) => [variant, first]));
}
if (HOST === "dns") {
  const stage = { tls: (r) => r.tls, dial: (r) => r.session - r.config, session: (r) => r.session, config: (r) => r.config, frame: (r) => r.frame, fill: (r) => r.fill };
  const first = LABELS[0];
  console.log(`\nms at each round trip: median [min-max], and rounds each variant beat ${first} in`);
  for (const [key, of] of Object.entries(stage)) {
    for (const variant of LABELS) {
      const cells = RTTS.map((rtt) => {
        const mine = rows.filter((r) => r.variant === variant && r.rtt === rtt && Number.isFinite(of(r)));
        if (!mine.length) return "-";
        const v = mine.map(of).sort((x, y) => x - y);
        const ref = new Map(rows.filter((r) => r.variant === first && r.rtt === rtt).map((r) => [r.round, of(r)]));
        const won = mine.filter((r) => ref.has(r.round) && of(r) < ref.get(r.round)).length;
        return `${median(v).toFixed(0)} [${v[0].toFixed(0)}-${v.at(-1).toFixed(0)}] ${won}/${mine.length}`;
      });
      if (cells.some((c) => c !== "-")) console.log(`${variant.padEnd(W)} ${key.padEnd(8)} ${cells.join("   ")}`);
    }
  }
  console.log(`\nthe config's and the metadata's last byte, ms: median; visits the config was asked first in, and landed first in`);
  for (const variant of LABELS.filter((a) => PLANES[a]?.meta)) {
    const cells = RTTS.map((rtt) => {
      const at = (r, file) => r.landed.find(([p]) => p === file) ?? [];
      const mine = rows.filter((r) => r.variant === variant && r.rtt === rtt).map((r) => [at(r, "/wt/dev-transport.json"), at(r, `/${META}`)]);
      if (!mine.length) return "-";
      const first = (k) => mine.filter(([c, m]) => c[k] < m[k]).length;
      return `config ${median(mine.map(([c]) => c[2]))} meta ${median(mine.map(([, m]) => m[2]))} ` +
        `asked ${first(1)}/${mine.length} landed ${first(2)}/${mine.length}`;
    });
    console.log(`${variant.padEnd(W)} ${cells.join("   ")}`);
  }
  console.log("\nthe document's protocol, visits per variant");
  for (const variant of LABELS) {
    const n = {};
    for (const r of rows.filter((r) => r.variant === variant)) n[r.proto] = (n[r.proto] ?? 0) + 1;
    console.log(`${variant.padEnd(W)} ${JSON.stringify(n)}`);
  }
  byPredecessor("session", LABELS.slice(1).map((variant) => [variant, LABELS[0]]));
}
if (pixelsRef) {
  console.log(`\npixels: ${pixelsHeld.same} visits bit-exact to ${pixelsRef.variant}'s first, ${pixelsHeld.differ.length} not` +
    (pixelsHeld.differ.length ? ` (${[...new Set(pixelsHeld.differ)].join(", ")}) — DIFFER` : ""));
}
if (process.env.ROWS) fs.writeFileSync(process.env.ROWS, JSON.stringify(rows));

// The server, the static host and the browser all hold handles open; the report is the work.
process.exit(pixelsHeld.differ.length ? 1 : 0);
