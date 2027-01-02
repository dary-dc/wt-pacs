// The viewer's page check: a series served, the page opened with ?check=1, and anything short of a complete,
// exact, drawn page failed by name. client/README.md §The viewer
//
//   NODE_PATH=$(npm root -g) node client/viewer/check.mjs --series X.sbnd --decoder htj2k [--pair Y.sbnd --pair-decoder D]
//     [--engine chromium|firefox] [--cine] [--preset on-demand|nearby] [--client ts|wasm] [--opts JSON] [--tabs] [--telemetry] [--strip] [--phones] [--leave]
//   --leave: one place for the address; a page left, by another page, by closing its tab or sent the back-forward cache's events, gives it back within 1 s
//   --tabs: the downloader's cache across tabs, Chromium only: a second tab beside the first, a reopen, a corrupted entry,
//     and a reopen on demand whose `?strip=1` shows the frames not asked as kept
//   ... --url https://host/[?series=ID][&client=ws] --decoder htj2k [--client C]   (Chromium alone: a host already running, such as the deploy image, whose transport
//     file or `?client=` names C; no request log, so no code check)
//   --without-webtransport: under --url, the page opened with `WebTransport` deleted, as Safari before 26.4 has none
//   --telemetry-choice keep|send: the server keeps reports, the user's choice already made; none: neither (lab/visit-report/fill.sh)
//   ... --url http://host/ --restart CMD   (on demand; CMD restarts the host's server and prints its `transport=` line)
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../..", import.meta.url).pathname;
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ENGINE = arg("--engine", "chromium");
const CLIENT = arg("--client", "ts");
const TELEMETRY = process.argv.includes("--telemetry");
const STRIP = process.argv.includes("--strip");
const CLIENTS = {
  ts: ["/client/transport/ts/dist/session.js"],
  ws: [],
  wasm: ["/client/transport/wasm/session-adapter.js", "/client/transport/wasm/pkg/transport_wasm.js", "/client/transport/wasm/pkg/transport_wasm_bg.wasm"],
};
const T = mkdtempSync(path.join(tmpdir(), "viewer-check-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); rmSync(T, { recursive: true, force: true }); });
const failures = [];
const fail = (why) => failures.push(why);

const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

/** A UDP port nothing holds, for the server's QUIC endpoint. */
async function freeUdpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}

/** The bundle's own metadata, which the page reads at /series/metadata. */
function metadataOf(sbnd) {
  const b = readFileSync(sbnd);
  return JSON.parse(b.subarray(16 + 12 * b.readUInt32LE(12), 16 + 12 * b.readUInt32LE(12) + b.readUInt32LE(8)).toString());
}

/** The certificates a beacon to a server keeping reports must trust, by their keys' SPKI hashes. */
const trusted = [];
/** A series served: the server on a fresh cert, the static host told its metadata and transport, every request logged;
 *  under --telemetry-choice keep|send the server keeps reports and the transport file names them. */
async function host(sbnd, name, perAddress = 64) {
  const reports = /keep|send/.test(arg("--telemetry-choice"));
  const key = `${T}/${name}-key.pem`;
  const cert = `${T}/${name}-cert.pem`;
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) })
    .toString().split(" ")[0];
  const port = await freeUdpPort();
  // Every page dials from one address, and a closed page's session can stay counted: docs/transport/evidence/admission.md §2026-12-16.
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd,
    "--cert-pem", cert, "--key-pem", key, "--max-sessions", String(2 * perAddress), "--max-sessions-per-address", String(perAddress), ...(reports ? ["--websocket", "--reports", T] : [])],
    { stdio: ["ignore", "pipe", "inherit"] });
  children.push(server);
  await started(server, /transport=/);
  writeFileSync(`${T}/${name}.json`, JSON.stringify(metadataOf(sbnd)));
  const kept = reports ? { reports_url: `https://127.0.0.1:${port}/visit-report` } : {};
  writeFileSync(`${T}/${name}-transport.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: CLIENT, ...kept }));
  if (reports) trusted.push(execFileSync("openssl", ["dgst", "-sha256", "-binary"], { input: execFileSync("openssl", ["pkey", "-pubin", "-outform", "DER"], { input: execFileSync("openssl", ["x509", "-in", cert, "-pubkey", "-noout"]) }) }).toString("base64"));
  const http = spawn("python3", [path.join(ROOT, "server/dev-server.py"), "--port", "0", "--metadata", `${T}/${name}.json`,
    "--transport", `${T}/${name}-transport.json`, "--log-requests"], { stdio: ["ignore", "pipe", "inherit"] });
  children.push(http);
  const [, p] = await started(http, /port=(\d+)/);
  const requests = [];
  // A chunk can end inside a line: only whole lines are read.
  let partial = "";
  http.stdout.on("data", (d) => {
    const lines = (partial + d).split("\n");
    partial = lines.pop();
    requests.push(...lines.filter((l) => l.startsWith("GET ")));
  });
  return { url: `http://127.0.0.1:${p}/`, requests, key: `https://127.0.0.1:${port}/` };
}

/** `url` with the check's parameters added to its own, such as a host's `?series=<id>`. */
const pageOf = (url) => {
  const page = new URL(url);
  for (const [k, v] of Object.entries({ check: process.argv.includes("--cine") ? "cine" : "1",
    ...(arg("--preset") && { preset: arg("--preset") }), ...(arg("--opts") && { opts: arg("--opts") }), ...(TELEMETRY && { telemetry: "1" }), ...(STRIP && { strip: "1" }) })) page.searchParams.set(k, v);
  return page.href;
};
const noResult = () => new Promise((resolve) => setTimeout(() => resolve({ error: "no result in 300 s" }), 300000).unref());

/** Under `--url` the host serves no lab/, as the image does not: the check's modules come from this checkout instead.
 *  CHROME_ARGS: flags for a host whose certificate no CA signed, e.g. --ignore-certificate-errors-spki-list=…. */
async function chromium() {
  const args = [...(process.env.CHROME_ARGS ?? "").split(" ").filter(Boolean), ...(trusted.length ? [`--ignore-certificate-errors-spki-list=${trusted.join(",")}`] : [])];
  const browser = await createRequire(import.meta.url)("playwright").chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args });
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 1 });
  const visit = arg("--telemetry-choice");
  if (process.argv.includes("--without-webtransport")) await context.addInitScript(() => delete globalThis.WebTransport);
  if (visit) await context.addInitScript((v) => v !== "none" && localStorage.setItem("wt-pacs.telemetry-breaks", v), visit);
  if (arg("--url")) await context.route("**/lab/**", (route) => route.fulfill({ path: path.join(ROOT, new URL(route.request().url()).pathname) }));
  return { browser, context };
}

/** A tab of `context` on the page, and the page's own result. */
async function tabOf(context, url) {
  const tab = await context.newPage();
  tab.on("pageerror", (e) => fail(`page error: ${e.message}`));
  await tab.goto(pageOf(url));
  const read = tab.waitForFunction(() => globalThis.__viewerResult, null, { timeout: 0 }).then((h) => h.jsonValue());
  return { tab, r: await Promise.race([read, noResult()]) };
}

/** The page's own result, read off it in headless Chromium through playwright, or off a stock Firefox's stdout. */
async function open(url) {
  const timeout = noResult();
  const page = pageOf(url);
  if (ENGINE === "firefox") {
    const profile = mkdtempSync(path.join(T, "ff-"));
    // No GPU in a container: WebGL forced on, through the software rasterizer Firefox finds.
    writeFileSync(path.join(profile, "user.js"), ['user_pref("browser.shell.checkDefaultBrowser", false);',
      'user_pref("webgl.force-enabled", true);', 'user_pref("webgl.disabled", false);',
      'user_pref("devtools.console.stdout.content", true);'].join("\n") + "\n");
    // Headless Firefox has no WebGL: given a display (xvfb-run on a host without one), it runs windowed.
    const mode = process.env.DISPLAY ? ["-width", "1024", "-height", "768"] : ["--headless", "--window-size=1024,768"];
    const ff = spawn(process.env.FIREFOX_PATH, [...mode, "--no-remote", "--profile", profile, page],
      { stdio: ["ignore", "pipe", "ignore"], detached: true });
    // Firefox prints each console.log as `console.log: "<the string, JSON-quoted>"`.
    const read = new Promise((resolve) => {
      let out = "";
      ff.stdout.on("data", (d) => {
        out += d;
        const m = /^console\.log: (".*viewer-result .*")\n/m.exec(out);
        // Firefox quotes a Latin-1 character as \xNN, which JSON spells \u00NN.
        if (m) resolve(JSON.parse(JSON.parse(m[1].replace(/\\x([0-9a-fA-F]{2})/g, "\\u00$1")).slice("viewer-result ".length)));
      });
    });
    try {
      return await Promise.race([read, timeout]);
    } finally {
      process.kill(-ff.pid, "SIGKILL");
    }
  }
  const { browser, context } = await chromium();
  try {
    return (await tabOf(context, url)).r;
  } finally {
    await browser.close();
  }
}

/**
 * `?strip=1` on a phone, a touch screen: the line lies at its fixed place along the bottom edge; a tap on the picture shows
 * the panel above it, a tap on the counts unfolds them, every count in full words within the screen, and the line stays
 * where it was; a second tap folds them.
 */
async function stripOnAPhone(name, url) {
  const playwright = createRequire(import.meta.url)("playwright");
  const browser = await playwright.chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  try {
    const tab = await (await browser.newContext(playwright.devices["Pixel 7"])).newPage();
    const page = new URL(pageOf(url));
    page.searchParams.delete("check");
    await tab.goto(page.href);
    await tab.waitForFunction(() => / of \d+$/.test(document.getElementById("strip").title), null, { timeout: 30000 });
    const boxes = () => tab.evaluate(() => {
      const box = (e) => e.getBoundingClientRect();
      const [line, bar] = ["strip", "bar"].map((id) => box(document.getElementById(id)));
      const counts = document.getElementById("counts");
      return { width: innerWidth, right: Math.max(...[...counts.children].map((e) => box(e).right), box(counts).right), text: counts.textContent,
        below: line.top >= bar.bottom - 0.5 && line.bottom <= innerHeight + 0.5, line: Math.round(line.top), bar: Math.round(bar.bottom) };
    });
    const fixed = (await boxes()).line;
    await tab.tap("#view");
    await tab.tap("#counts");
    // A fill still running can grow the counts: wait for them spelled out; a check that fails waits its 5 s.
    await tab.waitForFunction(() => document.getElementById("counts").textContent.includes("on the way"), null, { timeout: 5000 }).catch(() => {});
    const open = await boxes();
    say(`${name}, ?strip=1 unfolded on a phone`, open.right <= open.width && open.below && open.line === fixed,
      `the counts end at ${open.right} of ${open.width} px, the panel ends at ${open.bar}, the line starts at ${open.line} (at ${fixed} before): ${open.text}`);
    await tab.tap("#counts");
    const folded = await boxes();
    say(`${name}, ?strip=1 folded again on a phone`, folded.below && folded.line === fixed, `folded, the panel ends at ${folded.bar} and the line starts at ${folded.line}`);
  } finally {
    await browser.close();
  }
}

/**
 * A touch screen at 320 to 430 CSS px and both landscapes, strip off and on: the bar is a panel a tap shows, every control
 * it can hold within the screen, 40 px or more to touch and clear of the slider; `frame N of M` reads whole; the slice's
 * number lies over the picture; the picture takes the whole screen but, with the strip, its 8 px line and the counts' lines,
 * and its box is the same before, during and after the panel, the strip's line never under it; the counts, spelled out and at
 * 999 too, lie between the line and the panel, and a long line of `?telemetry=1` stays clear of the slider; a scroll and a pinch
 * neither show nor hide it; full screen entered from it. docs/design/phone-screen.md
 * `--shots DIR` saves each screen, panel shown and hidden.
 */
async function barOnPhones(name, url) {
  const playwright = createRequire(import.meta.url)("playwright");
  const browser = await playwright.chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  const shots = arg("--shots");
  const sizes = [[320, 760], [360, 740], [390, 760], [412, 915], [430, 760], [740, 360], [915, 412]];
  try {
    for (const [width, height] of sizes) for (const strip of [false, true]) {
      const tab = await (await browser.newContext({ viewport: { width, height }, hasTouch: true, isMobile: true })).newPage();
      const page = new URL(url);
      if (strip) for (const k of ["strip", "telemetry"]) page.searchParams.set(k, "1");
      await tab.goto(page.href);
      // The slider shows in the task that wires the touch screen; the status line can read a frame before it.
      await tab.waitForFunction(() => !document.getElementById("slice").hidden && /^frame \d+ of \d+/.test(document.getElementById("status").textContent), null, { timeout: 30000 });
      // The counts' first text sets the room they take, once: the picture's box is taken after it.
      if (strip) await tab.waitForFunction(() => document.getElementById("counts").textContent, null, { timeout: 30000 });
      const at = `${name}, a touch screen at ${width} × ${height}${strip ? " with ?strip=1" : ""}`;
      say(at, await tab.evaluate(() => document.body.classList.contains("tap")), "the page did not take the touch screen's layout");
      const picture = () => tab.evaluate(async () => {
        for (let i = 0; i < 3; i++) await new Promise(requestAnimationFrame);
        return JSON.stringify(document.getElementById("view").getBoundingClientRect());
      });
      const shown = () => tab.evaluate(() => getComputedStyle(document.getElementById("bar")).display !== "none");
      /** A touch on the panel restarts its 5 s if it is shown, so a read of `shown()` just after holds until the next tap. */
      const touchPanel = () => tab.evaluate(() => document.getElementById("bar").dispatchEvent(new PointerEvent("pointerdown", { pointerType: "touch" })));
      const shoot = (what) => shots && tab.screenshot({ path: path.join(shots, `${width}x${height}${strip ? "-strip" : ""}-${what}.png`) });
      const before = await picture();
      say(at, !(await shown()), "the panel is shown before any tap");
      await shoot("hidden");
      await tab.tap("#view", { position: { x: width / 2, y: height / 2 } });
      say(at, await shown(), "a tap on the picture did not show the panel");
      await shoot("tapped");
      // The page hides these by state, the lossless button on each picture: shown by style, they stay.
      await tab.addStyleTag({ content: "#list, #lossless, #finger, #sending, #full { display: inline-flex !important; }" });
      const during = await picture();
      const measure = () => tab.evaluate(() => {
        const box = (id) => document.getElementById(id).getBoundingClientRect();
        const status = document.getElementById("status");
        const frame = status.textContent.split(" · ")[0];
        const ruler = Object.assign(document.createElement("span"), { textContent: frame });
        status.after(ruler);
        const need = ruler.getBoundingClientRect().width;
        ruler.remove();
        const [bar, slice, number, counts, telemetry] = ["bar", "slice", "number", "counts", "telemetry"].map(box);
        const shownKids = [...document.getElementById("bar").children].filter((e) => getComputedStyle(e).display !== "none");
        const off = shownKids.map((e) => [e.id, e.getBoundingClientRect()])
          .filter(([, b]) => b.left < 0 || b.right > innerWidth + 0.5 || b.top < bar.top - 0.5 || b.bottom > innerHeight + 0.5)
          .map(([id, b]) => `${id} ${Math.round(b.left)}-${Math.round(b.right)}`);
        const hidden = shownKids.filter((e) => {
          const b = e.getBoundingClientRect();
          return !e.contains(document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2));
        }).map((e) => e.id);
        const small = shownKids.filter((e) => e.matches("button, a")).map((e) => [e.id, e.getBoundingClientRect()])
          .filter(([, b]) => b.width < 40 || b.height < 40).map(([id, b]) => `${id} ${Math.round(b.width)} × ${Math.round(b.height)}`);
        const line = document.body.classList.contains("strip") && box("strip");
        const view = box("view");
        const whole = view.left === 0 && view.top === 0 && view.width === innerWidth && Math.abs(view.height - (innerHeight - (line ? 8 + counts.height : 0))) < 0.5;
        return { frame, need: Math.ceil(need), has: Math.floor(box("status").width), off, small, hidden, whole, clear: bar.right <= slice.left + 0.5,
          number: number.left >= 0 && number.top >= 0 && number.width > 0 && document.getElementById("number").textContent,
          strip: !line || (line.top >= bar.bottom - 0.5 && line.bottom <= innerHeight + 0.5),
          counts: !line || (counts.height > 0 && counts.top >= Math.max(bar.bottom, view.bottom) - 0.5 && counts.bottom <= line.top + 0.5),
          telemetry: !line || (telemetry.left >= 0 && telemetry.right <= slice.left + 0.5) };
      });
      // A late glyph and the strip's counts still grow the panel: a check that fails retries for 3 s.
      let r = await measure();
      for (const end = Date.now() + 3000; (r.off.length || r.has < r.need) && Date.now() < end; r = await measure()) await tab.waitForTimeout(100);
      say(at, !r.off.length, `off screen: ${r.off.join(", ")}`);
      say(at, !r.hidden.length, `covered where a finger would press: ${r.hidden.join(", ")}`);
      say(at, r.whole, "the picture does not take the whole screen");
      say(at, !r.small.length, `under 40 px to touch: ${r.small.join(", ")}`);
      say(at, r.clear, "the panel lies over the slider");
      say(at, r.has >= r.need, `"${r.frame}" needs ${r.need} px and the status line has ${r.has}`);
      say(at, /^\d+ \/ \d+/.test(r.number || ""), `the slice's number over the picture reads "${r.number}"`);
      say(at, r.strip, "the strip's line lies under the panel or off the screen");
      say(at, r.counts, "the strip's counts lie over the panel or the picture, or under the line");
      say(at, r.telemetry, "the live numbers leave the screen or lie over the slider");
      if (strip) {
        // Spelled out, and with a series' three-digit counts, the counts wrap: the panel and the picture make room.
        await tab.tap("#counts");
        const long = await tab.evaluate(async () => {
          const frames = async () => { for (let i = 0; i < 3; i++) await new Promise(requestAnimationFrame); };
          await frames();
          for (const s of document.querySelectorAll("#counts span")) s.textContent = s.textContent.replace(/^\d+/, "999");
          // A line of the live numbers longer than the screen, read before the next poll rewrites it.
          const telemetry = document.getElementById("telemetry");
          telemetry.textContent += `\n${"mean download 123.4 ms · decode: exact 56.7 ms · paint 8.9 ms ".repeat(2)}`;
          const [m, slice] = [telemetry, document.getElementById("slice")].map((e) => e.getBoundingClientRect());
          await frames();
          return m.left >= 0 && m.right <= slice.left + 0.5;
        });
        say(`${at}, a long line of the live numbers`, long, "it leaves the screen or lies over the slider");
        const spelled = await measure();
        say(`${at}, the counts spelled out at 999`, spelled.counts && spelled.whole && !spelled.hidden.length,
          `counts clear ${spelled.counts}, picture whole ${spelled.whole}, covered ${spelled.hidden}`);
        await tab.tap("#counts");
      }
      await shoot("shown");
      // A scroll and a pinch on the picture, real touches, leave the panel as it is: shown here, its 5 s restarted by a touch on it first.
      await touchPanel();
      const cdp = await tab.context().newCDPSession(tab);
      const touch = (type, points) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points.map(([x, y], id) => ({ x, y, id })) });
      const [cx, cy] = [width / 3, height / 2];
      await touch("touchStart", [[cx, cy]]);
      for (let d = 4; d <= 40; d += 4) await touch("touchMove", [[cx, cy + d]]);
      await touch("touchEnd", []);
      say(at, await shown(), "a scroll hid the panel");
      await touch("touchStart", [[cx, cy], [cx + 40, cy]]);
      for (let d = 4; d <= 40; d += 4) await touch("touchMove", [[cx - d, cy], [cx + 40 + d, cy]]);
      await touch("touchEnd", []);
      say(at, await shown(), "a pinch hid the panel");
      const cine = await tab.evaluate(() => { const b = document.getElementById("cine").getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; });
      const cineText = () => tab.textContent("#cine");
      await tab.tap("#view", { position: { x: width / 2, y: height / 2 } });
      say(at, !(await shown()), "a second tap did not hide the panel");
      const after = await picture();
      say(at, before === during && during === after, `the picture's box moved: ${before}, panel shown ${during}, hidden ${after}`);
      // A tap on the picture where cine will appear brings the panel and presses nothing.
      const played = await cineText();
      await tab.touchscreen.tap(...cine);
      await tab.waitForTimeout(300);
      say(at, (await shown()) && (await cineText()) === played, `a tap where cine appears: panel ${await shown()}, cine "${played}" then "${await cineText()}"`);
      if (await tab.evaluate(() => document.getElementById("cine").textContent.startsWith("❚❚"))) await tab.click("#cine");
      // Full screen from the panel, and back; then the screen turned with the panel shown.
      // The panel goes 5 s after its last touch, sooner than a loaded host gets here: touch it, read it, never count taps.
      await touchPanel();
      if (!(await shown())) await tab.tap("#view", { position: { x: width / 2, y: height / 2 } });
      await tab.tap("#full");
      const pressed = () => tab.evaluate(() => document.getElementById("full").getAttribute("aria-pressed"));
      await tab.waitForFunction(() => document.getElementById("full").getAttribute("aria-pressed") === "true", null, { timeout: 3000 }).catch(() => {});
      say(at, (await pressed()) === "true", "full screen pressed from the panel did not enter it");
      await tab.evaluate(() => document.fullscreenElement && document.exitFullscreen());
      await tab.waitForFunction(() => document.getElementById("full").getAttribute("aria-pressed") === "false", null, { timeout: 3000 }).catch(() => {});
      say(at, (await pressed()) === "false", "full screen not left");
      await touchPanel();
      if (!(await shown())) await tab.tap("#view", { position: { x: width / 2, y: height / 2 } });
      await tab.setViewportSize({ width: height, height: width });
      await picture();
      const turned = await measure();
      say(`${at}, turned`, turned.whole && !turned.off.length && !turned.hidden.length && (await shown()),
        `turned with the panel shown: whole ${turned.whole}, off ${turned.off}, covered ${turned.hidden}`);
      await tab.context().close();
    }
    // A paired series behind the series link: the lossless button comes and goes with each picture's quality.
    for (const width of [320, 390]) {
      const tab = await (await browser.newContext({ viewport: { width, height: 760 }, hasTouch: true, isMobile: true })).newPage();
      await tab.goto(url);
      // The slider shows once the pair is settled: from then on the page no longer sets `paired` itself.
      await tab.waitForFunction(() => !document.getElementById("slice").hidden, null, { timeout: 30000 });
      // The gate's series has no exact one: the page keeps the button hidden, and style shows it.
      const heightWith = (shown) => tab.evaluate(async (shown) => {
        document.body.classList.add("paired");
        document.getElementById("list").hidden = false;
        document.getElementById("shown")?.remove();
        if (shown) document.head.append(Object.assign(document.createElement("style"), { id: "shown", textContent: "#lossless { display: block !important; visibility: visible !important; }" }));
        for (let i = 0; i < 10; i++) await new Promise(requestAnimationFrame);
        return [document.getElementById("view").clientHeight, document.getElementById("lossless").checkVisibility({ visibilityProperty: true })];
      }, shown);
      const [[hidden, seen], [shown], [again]] = [await heightWith(false), await heightWith(true), await heightWith(false)];
      const at = `${name}, the picture at ${width} px with the series link`;
      say(at, hidden === shown && shown === again, `${hidden} px high with the lossless button hidden, ${shown} shown, ${again} hidden again`);
      say(at, !seen, "the hidden lossless button is seen");
      await tab.context().close();
    }
  } finally {
    await browser.close();
  }
}

/**
 * Full screen on a phone's width: `f` puts the whole page in it and the control follows, the slice and what was received
 * unchanged, Escape there the browser's and not the reset; leaving by the browser's own way is read as well; a browser
 * without the API shows no control.
 */
async function fullScreen(name, url) {
  const playwright = createRequire(import.meta.url)("playwright");
  const browser = await playwright.chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  try {
    const context = await browser.newContext({ viewport: { width: 412, height: 760 }, hasTouch: true, isMobile: true });
    const tab = await context.newPage();
    tab.on("pageerror", (e) => fail(`${name}, full screen: page error: ${e.message}`));
    await tab.goto(url);
    await tab.waitForFunction(() => !document.getElementById("slice").hidden && /received (\d+).*fill \d+ ms/.test(document.getElementById("status").textContent), null, { timeout: 30000 });
    await tab.keyboard.press("End");
    const state = () => tab.evaluate(() => ({
      full: document.fullscreenElement === document.documentElement, pressed: document.getElementById("full").getAttribute("aria-pressed"),
      slice: document.getElementById("slice").value, received: /received (\d+)/.exec(document.getElementById("status").textContent)[1],
    }));
    const before = await state();
    await tab.keyboard.press("f");
    await tab.waitForFunction(() => document.getElementById("full").getAttribute("aria-pressed") === "true", null, { timeout: 5000 }).catch(() => {});
    const inside = await state();
    const at = `${name}, full screen at 412 px`;
    say(at, inside.full && inside.pressed === "true", `f left the page out of full screen (${JSON.stringify(inside)})`);
    say(at, inside.slice === before.slice && inside.received === before.received, `slice ${before.slice} and ${before.received} received became ${inside.slice} and ${inside.received}`);
    const picture = async () => {
      await tab.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
      return (await tab.locator("#view").screenshot({ mask: [tab.locator("#slice")] })).toString("base64");
    };
    await tab.keyboard.press("+");
    const zoomed = await picture();
    await tab.evaluate(() => document.activeElement?.blur());
    await tab.keyboard.press("Escape");
    say(at, (await picture()) === zoomed, "Escape in full screen reset the zoomed picture");
    await tab.evaluate(() => document.fullscreenElement && document.exitFullscreen());
    await tab.waitForFunction(() => document.getElementById("full").getAttribute("aria-pressed") === "false", null, { timeout: 5000 }).catch(() => {});
    say(at, (await state()).pressed === "false", "left by the browser, the control still reads full screen");
    await context.close();

    const without = await browser.newContext({ viewport: { width: 412, height: 760 }, hasTouch: true, isMobile: true });
    await without.addInitScript(() => Object.defineProperty(Document.prototype, "fullscreenEnabled", { get: () => false }));
    const bare = await without.newPage();
    await bare.goto(url);
    // The control starts hidden in the page and is wired once the session has dialled: wait for the slider, shown then.
    await bare.waitForFunction(() => !document.getElementById("slice").hidden, null, { timeout: 30000 });
    say(`${name}, a browser without full screen`, await bare.evaluate(() => document.getElementById("full").hidden), "the control is shown");
    await without.close();
  } finally {
    await browser.close();
  }
}

/** Flips a byte of frame `i`'s kept coded bytes, from a tab of the origin. client/transport/cache.js */
async function corrupt(context, url, key, i) {
  const tab = await context.newPage();
  await tab.goto(`${url}series/metadata`);
  await tab.evaluate(async ({ name, i }) => {
    const root = await navigator.storage.getDirectory();
    const file = await (await (await root.getDirectoryHandle("coded")).getDirectoryHandle(name)).getFileHandle(String(i));
    const [b] = new Uint8Array(await (await file.getFile()).slice(0, 1).arrayBuffer());
    const w = await file.createWritable({ keepExistingData: true });
    await w.write({ type: "write", position: 0, data: new Uint8Array([b ^ 1]) });
    await w.close();
  }, { name: encodeURIComponent(key), i });
  await tab.close();
}

/**
 * The downloader's cache across tabs of one profile: the first fills from the wire and keeps every frame; a second
 * beside it completes exact; a reopen reads every frame from the cache and takes none off the wire; a reopen after
 * frame k's kept bytes are flipped takes k alone off the wire, exact; a reopen on demand shows, under `?strip=1`, its
 * one frame ready and every other kept.
 */
async function acrossTabs(name, url, key, requests, codec, decoder) {
  const { browser, context } = await chromium();
  const runs = [];
  const from = (r) => `${r.cache?.held} held, read [${r.cache?.read}], off the wire [${r.cache?.wire}]`;
  try {
    const first = await tabOf(context, url);
    judge(`${name}, first tab`, first.r, requests, codec, decoder);
    say(`${name}, first tab`, first.r.cache?.read.length === 0, `an empty store read frames: ${from(first.r)}`);
    const second = await tabOf(context, url);
    judge(`${name}, second tab`, second.r, null, codec, decoder);
    await Promise.all([first.tab.close(), second.tab.close()]);
    const n = first.r.n;
    const reopen = await tabOf(context, url);
    judge(`${name}, reopened`, reopen.r, null, codec, decoder);
    say(`${name}, reopened`, reopen.r.cache?.wire.length === 0 && reopen.r.cache?.read.length === reopen.r.cache?.held, `not every frame from the cache: ${from(reopen.r)}`);
    await reopen.tab.close();
    const k = n >> 1;
    await corrupt(context, url, key, k).catch((e) => fail(`${name}: frame ${k} has no kept bytes to flip: ${e.message}`));
    const fixed = await tabOf(context, url);
    judge(`${name}, reopened with frame ${k} corrupted`, fixed.r, null, codec, decoder);
    say(`${name}, reopened with frame ${k} corrupted`, String(fixed.r.cache?.wire) === String(k), `not frame ${k} alone off the wire: ${from(fixed.r)}`);
    await fixed.tab.close();
    // On demand only frame 0 is asked: `?strip=1` shows it ready and the rest kept from the visits before.
    const strip = await context.newPage();
    const onDemand = new URL(url);
    for (const [q, v] of [["preset", "on-demand"], ["strip", "1"]]) onDemand.searchParams.set(q, v);
    await strip.goto(onDemand.href);
    const expected = `1 ready to show · ${n - 1} on this device · 0 on the way · 0 not asked for · of ${n}`;
    const text = await strip.waitForFunction((t) => document.getElementById("strip").title === t, expected, { timeout: 30000 })
      .then(() => expected, () => strip.getAttribute("#strip", "title"));
    say(`${name}, reopened on demand with ?strip=1`, text === expected, `the strip reads ${JSON.stringify(text)}, not ${JSON.stringify(expected)}`);
    await strip.close();
    runs.push([`${name}, first tab`, first.r], [`${name}, second tab`, second.r], [`${name}, reopened`, reopen.r], [`${name}, reopened with ${k} corrupted`, fixed.r]);
  } finally {
    await browser.close();
  }
  return runs;
}

/**
 * With one place for the address, a page left by either way gives it back within 1 s: the next page fills. The pages
 * are a reader's, without `?check=1`, whose end closes the view; each in a profile of its own, its frames off the wire;
 * each way on a server of its own. A page sent the events of a stay in the back-forward cache, a `pagehide` and a
 * `pageshow` both `persisted`, gives its place back within 1 s of the first, and after the second is a new page that fills.
 * A page left for a next page that answers 1.5 s later, tapped and keyed while it waits, reaches that next page.
 */
async function onLeaving(name, sbnd) {
  const { browser } = await chromium();
  const filled = async (at, url) => {
    const tab = await (await browser.newContext({ viewport: { width: 1024, height: 768 } })).newPage();
    tab.on("pageerror", (e) => fail(`${at}: page error: ${e.message}`));
    await tab.goto(url);
    const fill = /received (\d+).*fill \d+ ms/;
    const status = () => tab.textContent("#status");
    await tab.waitForFunction((re) => new RegExp(re).test(document.getElementById("status").textContent), fill.source, { timeout: 15000 })
      .catch(async () => fail(`${at}: no fill in 15 s, the status line reads ${JSON.stringify(await status())}`));
    return tab;
  };
  try {
    for (const [i, [way, leave]] of [["left for another page", (tab) => tab.goto("about:blank")], ["its tab closed", (tab) => tab.close()]].entries()) {
      const { url } = await host(sbnd, `leave-${i}`, 1);
      await leave(await filled(`${name}, before a page ${way}`, url));
      await new Promise((r) => setTimeout(r, 1000));
      await filled(`${name}, 1 s after a page ${way}`, url);
    }
    const slow = `${name}, a page left for a slow next page and tapped while it waits`;
    const waiting = await filled(`${slow}, before it is left`, (await host(sbnd, "leave-slow", 1)).url);
    await waiting.route("**/next-page", (r) => setTimeout(() => r.fulfill({ contentType: "text/html", body: "<p>next</p>" }), 1500));
    await waiting.evaluate(() => { location.href = "/next-page"; });
    await new Promise((r) => setTimeout(r, 300));
    await waiting.mouse.click(300, 300).catch(() => {});
    await waiting.keyboard.press("ArrowDown").catch(() => {});
    await new Promise((r) => setTimeout(r, 2500));
    say(slow, waiting.url().endsWith("/next-page"), `it is at ${waiting.url()}, not the next page`);
    await waiting.close();
    // The events alone: the real cache restores this page on CI's Chromium only now and then. docs/transport/evidence/admission.md §2026-12-27
    const at = `${name}, a page sent the back-forward cache's events`;
    const { url } = await host(sbnd, "leave-cached", 1);
    const left = await filled(`${at}, before its pagehide`, url);
    const send = (type) => left.evaluate((t) => { window.left = true; dispatchEvent(new PageTransitionEvent(t, { persisted: true })); }, type);
    await send("pagehide");
    await new Promise((r) => setTimeout(r, 1000));
    await (await filled(`${at}, 1 s after its pagehide`, url)).close();
    await new Promise((r) => setTimeout(r, 1000));
    await send("pageshow").catch(() => {});
    const refilled = /received (\d+).*fill \d+ ms/.source;
    await left.waitForFunction((re) => !window.left && new RegExp(re).test(document.getElementById("status").textContent), refilled, { timeout: 15000 })
      .catch(async () => fail(`${at}: no new page filled 15 s after its pageshow (the old one still shown: ${await left.evaluate(() => window.left === true).catch(() => "unknown")})`));
  } finally {
    await browser.close();
  }
}

const say = (name, ok, why) => ok || fail(`${name}: ${why}`);

/** The quick steps' race, on fresh pages until one loses the last step: its fault was 1 page in 5. docs/client/evidence/frame-store-owner.md §3 */
async function lastStepsAgain(name, url, pages = 19) {
  for (let k = 1; k <= pages; k++) {
    const r = await open(url);
    if (r.lastStep !== "landed") return fail(`${name}, page ${k + 1} of ${pages + 1}: the steps did not end with the last landed: ${r.lastStep ?? r.error}`);
  }
}

/** Every way the page can fall short, each by name. */
function judge(name, r, requests, codec, decoder) {
  if (r.error) return fail(`${name}: ${r.error}`);
  const say = (ok, why) => ok || fail(`${name}: ${why}`);
  const onDemand = arg("--preset") === "on-demand";
  // On demand the page holds what it asked, not the series.
  const want = onDemand ? r.asked : r.n;
  say(r.received === want && !r.errors.length, `the ${onDemand ? "asks" : "fill"} did not complete: ${r.received} of ${want} frames, errors ${JSON.stringify(r.errors)}`);
  say(r.exact === want, `not every frame exact: ${r.exact} exact, ${r.inexact} not, ${r.unchecked} unchecked of ${want}`);
  // A step is a want; a step passed is not waited for, and the last lands. docs/client/evidence/frame-store-owner.md §3, *Built*
  const [a, b] = [r.n >> 1, r.n - 1];
  if (onDemand) say(r.lastStep === "landed", `steps to ${a}, ${a}, ${b} did not end with the last landed: ${r.lastStep}`);
  if (onDemand) say(r.twice === `want ${a}, want ${b}`, `steps to ${a}, ${a}, ${b} sent ${r.twice}, not one want each`);
  say(r.askDelivered === true, `an ask of a delivered frame: ${JSON.stringify(r.askDelivered)}`);
  say(r.askLast === true, `an ask of the last frame: ${JSON.stringify(r.askLast)}`);
  const routes = Object.keys(r.routes);
  if (decoder) say(routes.length === 1 && routes[0] === decoder, `decoded by ${routes.join(", ") || "none"}, not ${decoder} alone`);
  if (codec === "av1") say(routes.length > 0 && routes.every((p) => p.startsWith("av1-")), `an AV1 page whose frames were decoded by ${routes.join(", ")}`);
  say(r.status.includes(`client ${CLIENT}`), `the status line does not name client ${CLIENT}: ${r.status}`);
  say(r.heldStep === "painted 1, sent nothing", `a step to a held frame: ${r.heldStep}, not one paint and nothing sent`);
  say(r.windowStep === "painted 1, uploaded false, sent nothing", `a window change: ${r.windowStep}, not one paint from the texture held and nothing sent`);
  const again = (r.readbacks ?? []).find((b) => b.window);
  say(again && again.uploaded === false, `the last frame under another window: ${JSON.stringify(again)}, not painted without an upload`);
  // In the worker variant the page holds no frame: what reaches it carries no pixel, and the downloader posts it nothing.
  say(r.page?.messages > 0 && r.page.pixels === 0 && r.page.fromDownloader === 0, `what reached the page: ${JSON.stringify(r.page)}`);
  for (const f of CLIENTS[CLIENT]) say(r.preloaded.includes(f), `the ${CLIENT} client's ${f} was not preloaded`);
  if (requests) {
    const av1 = requests.filter((l) => /\/av1[^/]*\.js|dav1d/.test(l));
    if (codec !== "av1") say(av1.length === 0, `an HTJ2K page fetched AV1 code: ${av1.join(", ")}`);
    for (const f of CLIENTS[CLIENT]) say(requests.includes(`GET ${f}`), `the ${CLIENT} client's ${f} is not in the request log`);
    // Every page fetches TS's module: the HTML preloads it.
    const wasm = CLIENTS.wasm.filter((f) => requests.includes(`GET ${f}`));
    if (CLIENT === "ts") say(wasm.length === 0, `a ts page fetched the WASM client's code: ${wasm.join(", ")}`);
  }
  for (const b of r.readbacks ?? []) say(!b.error && b.worst === 0, `frame ${b.i} at zoom 1 differs from the CPU reference: ${b.error ?? `worst |Δ| ${b.worst}`}`);
  if (process.argv.includes("--cine")) say(r.cine >= 3, `the cine showed ${r.cine} frames in 1.5 s`);
  if (STRIP) say(r.strip?.text === `${want} ready to show · 0 on this device · 0 on the way · ${r.n - want} not asked for · of ${r.n}`
    && r.strip.counts === `${want} memory 0 cache 0 coming ${r.n - want} not asked` && !r.strip.hidden && r.strip.drawn && r.strip.height <= 8 && r.strip.clear,
  `the strip: ${JSON.stringify(r.strip)}`);
  const held = r.telemetry?.match(/^window: (\d+) ahead, (\d+) behind$/m);
  if (TELEMETRY) say(held && Number(held[1]) + Number(held[2]) + 1 === r.n && /^network: (idle|\d+\.\d Mbit\/s) · \d+\.\d MB received/m.test(r.telemetry) && /mean download \d+ ms · decode: exact \d+ ms · paint \d+ ms/.test(r.telemetry), `the telemetry panel: ${JSON.stringify(r.telemetry)}`);
}

const summary = (name, r) => `${name}, client ${CLIENT}: ${r.received}/${r.n} received, ${r.exact} exact, routes ${JSON.stringify(r.routes)}, renderer ${r.renderer}, ` +
  `${r.fillMs === null ? "on demand" : `fill ${Math.round(r.fillMs)} ms`}, first exact on screen ${Math.round(r.firstShownMs)} ms, readbacks ${(r.readbacks ?? []).map((b) => `${b.i}:${b.worst}`).join(" ")}` +
  `${r.cine !== undefined ? `, cine ${r.cine} frames` : ""}${r.page ? `, page heard ${r.page.messages} messages, ${r.page.pixels} with pixels` : ""}` +
  `${r.cache ? `, cache: ${r.cache.read.length} of ${r.cache.held} read` : ""}`;

/** A page open on demand across a server restart: its step after the restart must arrive exact. docs/ARCHITECTURE.md §An open page follows a server restart */
async function acrossARestart(url, cmd) {
  const { chromium } = createRequire(import.meta.url)("playwright");
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  const tab = await browser.newPage();
  tab.on("pageerror", (e) => fail(`page error: ${e.message}`));
  const line = () => tab.textContent("#status");
  const reads = (text, ms) => tab.waitForFunction((t) => document.getElementById("status").textContent.includes(t), text, { timeout: ms })
    .then(() => true, () => false);
  try {
    await tab.goto(`${url}?preset=on-demand`);
    if (!(await reads("received 1, exact 1", 60_000))) return fail(`before the restart: ${await line()}`);
    const restart = spawn("sh", ["-c", cmd], { stdio: ["ignore", "pipe", "inherit"], detached: true });
    const up = await started(restart, /transport=/).then(() => true, (e) => fail(`the restart: ${e.message}`));
    try {
      process.kill(-restart.pid, "SIGKILL");
    } catch {
      /* it ended on its own */
    }
    if (!up) return;
    await tab.keyboard.press("ArrowRight");
    const stepped = await reads("received 2, exact 2", 20_000);
    const after = await line();
    console.log(`after the restart: ${after}`);
    if (!stepped || after.includes("error:")) fail(`the step after the restart: ${after}`);
  } finally {
    await browser.close();
  }
}

const runs = [];
if (process.argv.includes("--tabs")) {
  const sbnd = path.resolve(arg("--series"));
  const codec = metadataOf(sbnd).codec ?? "htj2k";
  const { url, requests, key } = await host(sbnd, "series");
  runs.push(...(await acrossTabs(`series (${codec})`, url, key, requests, codec, arg("--decoder"))));
} else if (process.argv.includes("--leave")) {
  const sbnd = path.resolve(arg("--series"));
  const codec = metadataOf(sbnd).codec ?? "htj2k";
  await onLeaving(`series (${codec})`, sbnd);
} else if (arg("--restart")) {
  await acrossARestart(arg("--url"), arg("--restart"));
} else if (arg("--url")) {
  const r = await open(arg("--url"));
  judge("hosted", r, null, null, arg("--decoder"));
  runs.push(["hosted", r]);
} else {
  for (const [name, sbnd, decoder] of [["series", arg("--series"), arg("--decoder")], ["pair", arg("--pair"), arg("--pair-decoder")]].filter(([, s]) => s)) {
    const codec = metadataOf(sbnd).codec ?? "htj2k";
    const { url, requests } = await host(path.resolve(sbnd), name);
    const r = await open(url);
    judge(`${name} (${codec})`, r, requests, codec, decoder);
    runs.push([`${name} (${codec})`, r]);
    if (arg("--preset") === "on-demand" && !STRIP) await lastStepsAgain(`${name} (${codec})`, url);
    if (STRIP) await stripOnAPhone(`${name} (${codec})`, url);
    if (process.argv.includes("--phones")) {
      await barOnPhones(`${name} (${codec})`, url);
      await fullScreen(`${name} (${codec})`, url);
    }
  }
  if (runs.length === 2) {
    const [a, b] = runs.map(([, r]) => (r.readbacks ?? []).map((x) => x.sha256).join());
    if (a !== b || !a) fail(`the two codecs painted different readbacks: ${a} against ${b}`);
  }
}
for (const [name, r] of runs) if (!r.error) console.log(summary(name, r));
for (const f of failures) console.log(`FAIL: ${f}`);
const said = `${ENGINE}, ${CLIENT}`;
console.log(failures.length ? `viewer check: ${failures.length} failing (${said})` : `viewer check: every frame complete, exact and drawn (${said})`);
process.exit(failures.length ? 1 : 0);
