/** Telemetry: what the page already computed of this visit, sent to the host by the user's choice or the address's, and theirs to download. docs/adr/telemetry-in-production.md §8 */

export const SCHEMA = 7;
/** The most bytes a report's body holds, its steps cut to fit: the receiver's limit, server/src/transport/reports.rs. */
export const MOST_BYTES = 16 * 1024;
/** Steps kept in memory; more could never fit in MOST_BYTES, each being at least 8 bytes. */
export const MOST_STEPS = 2048;
const CHOICE = "wt-pacs.telemetry-breaks";
/** Choices under earlier words, without the breaks or without the steps: a no stands, a yes is asked again. */
const EARLIER_CHOICES = ["wt-pacs.telemetry-steps", "wt-pacs.telemetry"];
const TEAM = "wt-pacs.team";

/** `?telemetry=1`, for automation: on for this visit with no question, the kept choice untouched. */
export const byAddress = (q) => q.get("telemetry") === "1";

/** The user's choice on this device: true to send, false not to, null while unchosen or where the browser keeps no storage. */
export function choice(storage = globalThis.localStorage) {
  try {
    return { send: true, keep: false }[storage.getItem(CHOICE)] ?? (EARLIER_CHOICES.some((k) => storage.getItem(k) === "keep") ? false : null);
  } catch {
    return null;
  }
}

export function choose(send, storage = globalThis.localStorage) {
  try {
    storage.setItem(CHOICE, send ? "send" : "keep");
  } catch {}
}

/** Who the visit is from: `automated`, `team` on a device `?team=1` marked, or `user`; docs/adr/telemetry-in-production.md §8, `from`. */
export function fromOf(q, nav = globalThis.navigator, storage = globalThis.localStorage) {
  if (nav?.webdriver === true) return "automated";
  try {
    if (q.get("team") === "1") storage.setItem(TEAM, "1");
    if (q.get("team") === "0") storage.removeItem(TEAM);
    return storage.getItem(TEAM) === "1" ? "team" : "user";
  } catch {
    return q.get("team") === "1" ? "team" : "user";
  }
}

/** Where a step's frame was: painted from what the page held, or not yet held while the opening fill ran, or after it. */
export const HELD = 0;
export const UNHELD_IN_FILL = 1;
export const UNHELD_AFTER_FILL = 2;

/** The reader's steps, `[atMs, frame, waitMs, where]`, waitMs null until a picture of the frame is painted, where null until the view tells it: §8, `steps`. */
export function stepsOf(openedAt) {
  const list = [];
  let last = null;
  let past = 0;
  let untold = 0;
  return {
    list,
    get past() {
      return past;
    },
    step(at, frame) {
      if (list.length === MOST_STEPS) return void (past += 1, (last = null));
      last = { at, record: [Math.round(at - openedAt), frame, null, null] };
      list.push(last.record);
    },
    /** Where the view found a step's frame, told for every show in order: one not the oldest untold step's, the opening's, is not a step. */
    told({ i, held, filling }) {
      if (list[untold]?.[1] !== i) return;
      list[untold][3] = held ? HELD : filling ? UNHELD_IN_FILL : UNHELD_AFTER_FILL;
      untold += 1;
    },
    /** The reader leaves the step for cine: no later paint is its picture. */
    leave() {
      last = null;
    },
    painted(at, frame) {
      if (last?.record[1] !== frame || at < last.at) return;
      last.record[2] = Math.round(at - last.at);
      last = null;
    },
  };
}

/** Breaks kept in memory: each about 50 bytes, all of them fit in MOST_BYTES beside the rest. */
export const MOST_BREAKS = 64;

/** The visit's breaks, `[atMs, cause, detail, owed, waitMs]`, waitMs null until the next picture and kept for an owed frame only: §8, `breaks`. */
export function breaksOf(openedAt) {
  const list = [];
  let waiting = [];
  let past = 0;
  return {
    list,
    get past() {
      return past;
    },
    add(at, cause, detail, owed) {
      if (list.length === MOST_BREAKS) return void (past += 1);
      const record = [Math.round(at - openedAt), cause, detail, owed, null];
      list.push(record);
      if (owed) waiting.push({ at, record });
    },
    painted(at) {
      for (const w of waiting) if (w.at <= at) w.record[4] = Math.round(at - w.at);
      waiting = waiting.filter((w) => w.at > at);
    },
  };
}

const LINK_TYPES = ["bluetooth", "cellular", "ethernet", "mixed", "none", "other", "unknown", "wifi", "wimax"];
/** A connection's type as the report holds it: the Network Information API's word, `other` for any other, null where the browser has none. */
export const linkTypeOf = (type) => (type === undefined ? null : LINK_TYPES.includes(type) ? type : "other");

export const softwareRenderer = (name) => /swiftshader|llvmpipe|software|basic render/i.test(name);

/** An error as a code, its words before the first colon: the rest can carry a URL. */
export const errorCode = (e) => String(e).split(":")[0].replace(/[^a-z ]/gi, "").trim().replace(/ +/g, " ").slice(0, 32) || "other";

const ENGINES = [["firefox", /Firefox\/(\d+)/], ["chromium", /Chrom(?:e|ium)\/(\d+)/], ["webkit", /Version\/(\d+)[.\d]* (?:Mobile\/\S+ )?Safari/]];
const SYSTEMS = [["android", /Android/], ["ios", /iPhone|iPad|iPod/], ["windows", /Windows/], ["macos", /Mac OS X/], ["linux", /Linux|X11/]];

/** The browser's engine, its major version and the system's family; an iPad asking for a computer's pages says it is a Mac, but has a touch screen. */
export function browserOf(userAgent, maxTouchPoints = 0) {
  const named = SYSTEMS.find(([, re]) => re.test(userAgent))?.[0] ?? "other";
  // An iPad's Safari sends the Mac's agent, and no Mac has a touch screen: docs/app/evidence/readers-devices.md §Our own readers.
  const system = named === "macos" && maxTouchPoints > 1 ? "ios" : named;
  // On iOS every browser is WebKit, its version the system's; Safari's `OS` is frozen at 18 from iOS 26, its `Version` is not.
  const [engine, major] = system === "ios" ? ["webkit", (userAgent.match(/Version\/(\d+)/) ?? userAgent.match(/OS (\d+)_/))?.[1]]
    : ENGINES.map(([e, re]) => [e, userAgent.match(re)?.[1]]).find(([, v]) => v) ?? ["other"];
  return { engine, major: major ? Number(major) : null, system };
}

/** What makes two reports comparable, and nothing finer: the engine and its major version, the system's family, cores, memory, screen, renderer kind. */
export function deviceOf({ userAgent, maxTouchPoints, hardwareConcurrency, deviceMemory, connection }, { width, height, dpr }, renderer) {
  const { engine, major, system } = browserOf(userAgent, maxTouchPoints);
  return {
    engine, major, system, mobile: system === "ios" || /Mobi|Android/.test(userAgent),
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

/** The tab's memory in bytes, where Chrome counts it (a cross-origin isolated page), else null; it resolves at a garbage collection, up to about 20 s after the ask. */
export const tabBytes = (perf = globalThis.performance) => Promise.resolve().then(() => perf.measureUserAgentSpecificMemory()).then((m) => m.bytes, () => null);

const ms = (x) => (x === null || x === undefined ? null : Math.round(x));

const finite = (x) => (Number.isFinite(x) ? x : null);
/** The view's memory window and decoded frame, and what the browser says of the tab: §8, `memory`. */
function memoryOf({ windowFrames, frameBytes, tabBytes, discarded } = {}) {
  const frames = finite(windowFrames);
  const bytes = finite(frameBytes);
  return { windowFrames: frames, windowMiB: frames === null || bytes === null ? null : Math.round((frames * bytes) / 2 ** 20), frameBytes: bytes,
    tabBytes: tabBytes ?? null, discarded: discarded ?? null };
}

/** This visit's report so far, from the page's own state `page` and the view's last `telemetry()` (null before one): its fields, docs/adr/telemetry-in-production.md §8. */
export function reportOf({ visit, openedAt, at, sent, page, telemetry: t, device, steps = { list: [], past: 0 }, breaks = { list: [], past: 0 } }) {
  const errors = {};
  for (const e of page.errors) errors[errorCode(e)] = (errors[errorCode(e)] ?? 0) + 1;
  const { seen } = page.progress;
  const report = {
    schema: SCHEMA, from: page.from, visit, sent, by: page.by, openMs: ms(at - openedAt),
    series: { frames: page.frames, codec: page.codec, delivery: page.delivery, client: page.client, preset: page.preset, fillFrames: page.fillFrames },
    firstPictureMs: ms(page.firstPictureMs), firstExactMs: ms(page.firstExactMs), fillMs: ms(page.progress.fillMs),
    allViewableMs: ms(t?.allViewableMs), allExactMs: ms(t?.allExactMs),
    frames: { received: page.progress.have, exact: seen.exact, inexact: seen.inexact, unchecked: seen.unchecked, routes: { ...seen.routes } },
    losslessPresses: page.losslessPresses,
    errors,
    view: t && {
      at: ms(t.at - openedAt), held: t.have, window: t.total, decodedAhead: t.decodedAhead, decodedBehind: t.decodedBehind,
      cached: t.cached.ahead + t.cached.decoded, cachedAhead: t.cached.ahead, fromCache: t.fromCache, cacheQueuePeak: t.cached.waitingPeak,
      downloadMs: t.wireMs, decodeMs: t.decodeMs, paintMs: t.paintMs,
      bytes: t.arrivals?.bytes ?? null, linkFrames: t.arrivals?.frames ?? null, linkOwed: t.arrivals?.owed ?? null, rttMs: t.link?.rttMs ?? null,
      packetsLost: t.link?.packetsLost ?? null, packetsSent: t.link?.packetsSent ?? null,
    },
    device,
    breaks: breaks.list.map((b) => [...b]),
    breaksLeftOut: breaks.past,
    memory: memoryOf(page.memory),
    steps: [],
    stepsLeftOut: steps.list.length + steps.past,
  };
  // The report is ASCII, so its string's length is its bytes; the left-out count only shrinks as steps go in.
  let room = MOST_BYTES - JSON.stringify(report).length;
  for (const s of steps.list) {
    room -= JSON.stringify(s).length + (report.steps.length ? 1 : 0);
    if (room < 0) break;
    report.steps.push(s);
    report.stepsLeftOut -= 1;
  }
  return report;
}

/** One safelisted text body to the transport file's `reports_url`, so no preflight; false where the browser refused it (its keepalive budget, 64 KiB). */
export const send = (report, url, beacon = (to, body) => navigator.sendBeacon(to, body)) => beacon(url, JSON.stringify(report));

/** The report as a file the browser saves: indented JSON, nothing opened. */
export function download(report, doc = document) {
  const a = doc.createElement("a");
  a.href = URL.createObjectURL(new Blob([`${JSON.stringify(report, null, 2)}\n`], { type: "application/json" }));
  a.download = `telemetry-${report.visit}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
