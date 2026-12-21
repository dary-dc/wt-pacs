/** The visit report: what the page already computed of this visit, sent to the host only by the user's choice, and theirs to download. docs/adr/telemetry-in-production.md */

export const SCHEMA = 2;
/** Where the host keeps reports: a GET answered 204 offers it, a POST is one report. */
export const ENDPOINT = "/visit-report";
const CHOICE = "wt-pacs.visit-report";

/** The user's choice on this device: true to send, false not to, null while unchosen or where the browser keeps no storage. */
export function choice(storage = globalThis.localStorage) {
  try {
    return { send: true, keep: false }[storage.getItem(CHOICE)] ?? null;
  } catch {
    return null;
  }
}

export function choose(send, storage = globalThis.localStorage) {
  try {
    storage.setItem(CHOICE, send ? "send" : "keep");
  } catch {}
}

/** Whether this host keeps reports; asked once, after the first picture. */
export const offered = (get = fetch) => get(ENDPOINT, { cache: "no-store" }).then((r) => r.status === 204, () => false);

export const softwareRenderer = (name) => /swiftshader|llvmpipe|software|basic render/i.test(name);

/** An error as a code, its words before the first colon: the rest can carry a URL. */
export const errorCode = (e) => String(e).split(":")[0].replace(/[^a-z ]/gi, "").trim().replace(/ +/g, " ").slice(0, 32) || "other";

const ENGINES = [["firefox", /Firefox\/(\d+)/], ["chromium", /Chrom(?:e|ium)\/(\d+)/], ["webkit", /Version\/(\d+)[.\d]* (?:Mobile\/\S+ )?Safari/]];
const SYSTEMS = [["android", /Android/], ["ios", /iPhone|iPad|iPod/], ["windows", /Windows/], ["macos", /Mac OS X/], ["linux", /Linux|X11/]];

/** What makes two reports comparable, and nothing finer: the engine and its major version, the system's family, cores, memory, screen, renderer kind. */
export function deviceOf({ userAgent, hardwareConcurrency, deviceMemory, connection }, { width, height, dpr }, renderer) {
  const system = SYSTEMS.find(([, re]) => re.test(userAgent))?.[0] ?? "other";
  // On iOS every browser is WebKit, its version the system's.
  const [engine, major] = system === "ios" ? ["webkit", userAgent.match(/OS (\d+)_/)?.[1]]
    : ENGINES.map(([e, re]) => [e, userAgent.match(re)?.[1]]).find(([, v]) => v) ?? ["other"];
  return {
    engine, major: major ? Number(major) : null, system, mobile: /Mobi|Android|iPhone|iPad/.test(userAgent),
    cores: hardwareConcurrency ?? null, memoryGB: deviceMemory ?? null, link: connection?.effectiveType ?? null,
    screen: { width: Math.round(width), height: Math.round(height), dpr },
    renderer: renderer === null ? null : softwareRenderer(renderer) ? "software" : "hardware",
  };
}

/** Stamps `visit` from a `shown` event: the first picture painted, whatever it is, and the first exact frame painted. */
export function shownAt(visit, { drawnMs, exact }) {
  visit.firstPictureMs ??= drawnMs;
  if (exact === true) visit.firstExactMs ??= drawnMs;
}

const ms = (x) => (x === null || x === undefined ? null : Math.round(x));

/** This visit's report so far, from the page's own state `page` and the view's last `metrics()` (null before one): its fields, docs/adr/telemetry-in-production.md §8. */
export function reportOf({ visit, openedAt, at, sent, page, metrics, device }) {
  const errors = {};
  for (const e of page.errors) errors[errorCode(e)] = (errors[errorCode(e)] ?? 0) + 1;
  const { seen } = page.progress;
  return {
    schema: SCHEMA, visit, sent, openMs: ms(at - openedAt),
    series: { frames: page.frames, codec: page.codec, delivery: page.delivery, client: page.client, fill: page.fill, window: page.window },
    firstPictureMs: ms(page.firstPictureMs), firstExactMs: ms(page.firstExactMs), fillMs: ms(page.progress.fillMs),
    frames: { received: page.progress.have, exact: seen.exact, inexact: seen.inexact, unchecked: seen.unchecked, routes: { ...seen.routes } },
    losslessPresses: page.losslessPresses,
    errors,
    view: metrics && {
      at: ms(metrics.at - openedAt), held: metrics.have, window: metrics.total, decodedAhead: metrics.decodedAhead,
      cached: metrics.cached.ahead + metrics.cached.decoded, cachedAhead: metrics.cached.ahead, fromCache: metrics.fromCache,
      downloadMs: metrics.wireMs, decodeMs: metrics.decodeMs, paintMs: metrics.paintMs,
      bytes: metrics.arrivals?.bytes ?? null, rttMs: metrics.link?.rttMs ?? null,
      packetsLost: metrics.link?.packetsLost ?? null, packetsSent: metrics.link?.packetsSent ?? null,
    },
    device,
  };
}

/** One safelisted text body, so no preflight; false where the browser refused it (its keepalive budget, 64 KiB). */
export const send = (report, beacon = (url, body) => navigator.sendBeacon(url, body)) => beacon(ENDPOINT, JSON.stringify(report));

/** The report as a file the browser saves: indented JSON, nothing opened. */
export function download(report, doc = document) {
  const a = doc.createElement("a");
  a.href = URL.createObjectURL(new Blob([`${JSON.stringify(report, null, 2)}\n`], { type: "application/json" }));
  a.download = `visit-report-${report.visit}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
