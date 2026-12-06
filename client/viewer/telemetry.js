/** Telemetry: what the page already computed of this visit, sent to the host by the user's choice or the address's, and theirs to download. docs/adr/telemetry-in-production.md §8 */

export const SCHEMA = 3;
/** Where the host keeps reports: a GET answered 204 offers it, a POST is one report. The receiver's name: deploy/nginx/visit-report.conf */
export const ENDPOINT = "/visit-report";
const CHOICE = "wt-pacs.telemetry";

/** `?telemetry=1`, for automation: on for this visit with no question, the kept choice untouched. */
export const byAddress = (q) => q.get("telemetry") === "1";

/** The session URL a visit dials: on by the address, it names the visit, which the server stamps on its path lines (docs/adr/telemetry-in-production.md §9). */
export const dialUrl = (url, visit, by) => (by === "address" ? `${url}${url.includes("?") ? "&" : "?"}visit=${visit}` : url);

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

/** This visit's report so far, from the page's own state `page` and the view's last `telemetry()` (null before one): its fields, docs/adr/telemetry-in-production.md §8. */
export function reportOf({ visit, openedAt, at, sent, page, telemetry: t, device }) {
  const errors = {};
  for (const e of page.errors) errors[errorCode(e)] = (errors[errorCode(e)] ?? 0) + 1;
  const { seen } = page.progress;
  return {
    schema: SCHEMA, visit, sent, by: page.by, openMs: ms(at - openedAt),
    series: { frames: page.frames, codec: page.codec, delivery: page.delivery, client: page.client, fill: page.fill, window: page.window, fillFrames: page.fillFrames },
    firstPictureMs: ms(page.firstPictureMs), firstExactMs: ms(page.firstExactMs), fillMs: ms(page.progress.fillMs),
    allViewableMs: ms(t?.allViewableMs), allExactMs: ms(t?.allExactMs),
    frames: { received: page.progress.have, exact: seen.exact, inexact: seen.inexact, unchecked: seen.unchecked, routes: { ...seen.routes } },
    losslessPresses: page.losslessPresses,
    errors,
    view: t && {
      at: ms(t.at - openedAt), held: t.have, window: t.total, decodedAhead: t.decodedAhead,
      cached: t.cached.ahead + t.cached.decoded, cachedAhead: t.cached.ahead, fromCache: t.fromCache,
      downloadMs: t.wireMs, decodeMs: t.decodeMs, paintMs: t.paintMs,
      bytes: t.arrivals?.bytes ?? null, rttMs: t.link?.rttMs ?? null,
      packetsLost: t.link?.packetsLost ?? null, packetsSent: t.link?.packetsSent ?? null,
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
  a.download = `telemetry-${report.visit}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
