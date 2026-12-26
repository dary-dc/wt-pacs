import assert from "node:assert/strict";
import test from "node:test";
import { breaksOf, byAddress, choice, choose, deviceOf, errorCode, fromOf, linkTypeOf, MOST_BREAKS, MOST_BYTES, MOST_STEPS, reportOf, HELD, UNHELD_IN_FILL, UNHELD_AFTER_FILL, send, shownAt, stepsOf, tabBytes } from "./telemetry.js";

const storage = () => {
  const m = new Map();
  return { getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, v), removeItem: (k) => m.delete(k) };
};

/** The address turns telemetry on by `telemetry=1` alone: any other value, or none, leaves it to the user's choice. */
test("the address turns it on by telemetry=1 alone", () => {
  assert.equal(byAddress(new URLSearchParams("telemetry=1")), true);
  for (const q of ["", "telemetry=0", "telemetry=true", "metrics=1", "telemetry"]) assert.equal(byAddress(new URLSearchParams(q)), false, q);
});

/** Unchosen until the user chooses; the choice is kept; a browser whose storage throws is asked again, never told it chose. */
test("the choice is off until made, kept, and unchosen where storage throws", () => {
  const s = storage();
  assert.equal(choice(s), null);
  choose(true, s);
  assert.equal(choice(s), true);
  choose(false, s);
  assert.equal(choice(s), false);
  const broken = { getItem() { throw new Error("denied"); }, setItem() { throw new Error("denied"); } };
  assert.doesNotThrow(() => choose(true, broken));
  assert.equal(choice(broken), null);
});

/** A choice made under the words that did not name the steps: its no stands, its yes is asked again. */
test("a yes kept from the words without the steps is asked again, a no stands", () => {
  const yes = storage();
  yes.setItem("wt-pacs.telemetry", "send");
  assert.equal(choice(yes), null);
  choose(true, yes);
  assert.equal(choice(yes), true);
  const no = storage();
  no.setItem("wt-pacs.telemetry", "keep");
  assert.equal(choice(no), false);
});

/** A choice made under the words that did not name the breaks: its no stands and sends nothing, its yes and no answer are asked again. */
test("a yes kept from the words without the breaks is asked again, a no stands", () => {
  const yes = storage();
  yes.setItem("wt-pacs.telemetry-steps", "send");
  assert.equal(choice(yes), null);
  choose(true, yes);
  assert.equal(choice(yes), true);
  const no = storage();
  no.setItem("wt-pacs.telemetry-steps", "keep");
  assert.equal(choice(no), false);
  const changed = storage();
  changed.setItem("wt-pacs.telemetry-steps", "keep");
  choose(true, changed);
  assert.equal(choice(changed), true, "a new answer outranks an earlier no");
  assert.equal(choice(storage()), null);
});

/** Automated where WebDriver drives the browser, whatever the device says; the team on a device marked once by `?team=1` until `?team=0`; else a user. */
test("a visit is from a user, the team or an automated run", () => {
  const q = (s) => new URLSearchParams(s);
  const s = storage();
  assert.equal(fromOf(q(""), { webdriver: false }, s), "user");
  assert.equal(fromOf(q("team=1"), { webdriver: false }, s), "team");
  assert.equal(fromOf(q("series=x"), {}, s), "team");
  assert.equal(fromOf(q(""), { webdriver: true }, s), "automated");
  assert.equal(fromOf(q("team=0"), { webdriver: false }, s), "user");
  assert.equal(fromOf(q(""), { webdriver: false }, s), "user");
  const broken = { getItem() { throw new Error("denied"); }, setItem() { throw new Error("denied"); }, removeItem() {} };
  assert.deepEqual([fromOf(q("team=1"), {}, broken), fromOf(q(""), {}, broken)], ["team", "user"]);
});

/**
 * A scripted scroll with known steps, a turn and a stop: each step its ms from the opening, its frame and its wait until a picture of it
 * was painted; a step the reader left before its picture keeps null, a paint from before the step or of another frame ends no wait.
 */
test("the steps record when, which frame and the wait for its picture", () => {
  const steps = stepsOf(1000);
  steps.step(1100.4, 5);
  steps.painted(1090, 5);
  steps.painted(1112.6, 4);
  steps.painted(1112.4, 5);
  steps.painted(1150, 5);
  steps.step(1130, 6);
  steps.step(1160, 7);
  steps.painted(1175, 7);
  steps.step(1200, 6);
  steps.painted(1300, 6);
  steps.step(4000, 6);
  assert.deepEqual(steps.list, [[100, 5, 12, null], [130, 6, null, null], [160, 7, 15, null], [200, 6, 100, null], [3000, 6, null, null]]);
  assert.equal(steps.past, 0);
});

/**
 * Each step takes where the view found its frame, told in the steps' order: held, not held while the opening fill ran, not held after it;
 * a tell that is not the oldest untold step's frame (the opening's show) is no step's, a step not yet told keeps null, and a step past
 * MOST_STEPS takes no tell.
 */
test("each step records whether its frame was held, and if not whether the opening fill was running", () => {
  const steps = stepsOf(0);
  steps.step(100, 5);
  steps.told({ i: 0, held: false, filling: true });
  steps.step(110, 6);
  steps.step(120, 5);
  steps.step(130, 9);
  steps.told({ i: 5, held: true, filling: true });
  steps.told({ i: 6, held: false, filling: true });
  steps.told({ i: 5, held: false, filling: false });
  assert.deepEqual(steps.list.map((s) => s[3]), [HELD, UNHELD_IN_FILL, UNHELD_AFTER_FILL, null]);
  const full = stepsOf(0);
  for (let k = 0; k < MOST_STEPS + 1; k++) full.step(k, k);
  for (let k = 0; k < MOST_STEPS + 1; k++) full.told({ i: k, held: true, filling: false });
  assert.equal(full.list.length, MOST_STEPS);
  assert.ok(full.list.every((s) => s[3] === HELD));
});

/** A step left for cine before its picture keeps null: cine's own paint of that frame, at once or after a wrap, is not the step's. */
test("cine's paint of a step's frame does not close the step", () => {
  const steps = stepsOf(0);
  steps.step(100, 4);
  steps.leave();
  steps.painted(110, 4);
  steps.painted(900, 4);
  steps.step(1000, 5);
  steps.painted(1020, 5);
  assert.deepEqual(steps.list, [[100, 4, null, null], [1000, 5, 20, null]]);
});

/** Memory holds MOST_STEPS steps however long the visit: later steps are only counted, and the last kept step, once left, takes no paint. */
test("steps past MOST_STEPS are counted, not kept", () => {
  const steps = stepsOf(0);
  for (let k = 0; k < MOST_STEPS + 500; k++) {
    steps.step(k, k);
    if (k !== MOST_STEPS - 1) steps.painted(k + 1, k);
  }
  steps.painted(9e6, MOST_STEPS - 1);
  assert.equal(steps.list.length, MOST_STEPS);
  assert.equal(steps.past, 500);
  assert.deepEqual(steps.list.at(-2), [MOST_STEPS - 2, MOST_STEPS - 2, 1, null]);
  assert.deepEqual(steps.list.at(-1), [MOST_STEPS - 1, MOST_STEPS - 1, null, null]);
});

/**
 * Each break its ms from the opening, cause and detail, whether the reader's frame was owed, and the wait until the next picture after it,
 * kept for an owed one only; a paint from before the break ends no wait, and one paint ends every wait open before it.
 */
test("a break records when, why, whether a frame was owed and the wait for the next picture", () => {
  const breaks = breaksOf(1000);
  breaks.add(1500.4, "silent", null, true);
  breaks.painted(1400);
  assert.equal(breaks.list[0][4], null, "a paint from before the break");
  breaks.add(1600, "type", "cellular", true);
  breaks.add(1700, "back", 42_000, false);
  breaks.painted(2100.6);
  breaks.painted(2500);
  breaks.add(3000, "closed", 7, true);
  assert.deepEqual(breaks.list, [[500, "silent", null, true, 600], [600, "type", "cellular", true, 501], [700, "back", 42_000, false, null], [2000, "closed", 7, true, null]]);
  for (let k = 0; k < MOST_BREAKS; k++) breaks.add(4000 + k, "online", null, false);
  assert.deepEqual([breaks.list.length, breaks.past], [MOST_BREAKS, 4]);
});

/** A connection's type leaves as one of the API's own words; any other word is `other`, none is null: a network's name never. */
test("a connection's type is one of the API's words", () => {
  assert.deepEqual(["wifi", "cellular", "none", undefined, "Home-Net 5G", ""].map(linkTypeOf), ["wifi", "cellular", "none", null, "other", "other"]);
});

/** An error leaves as the words before its first colon: no URL, path, number or reason text. */
test("errors leave as codes, never their text", () => {
  assert.equal(errorCode("connect: refused: https://host.example:4433/ answered 404"), "connect");
  assert.equal(errorCode("frame 12: lossless: digest 0xdeadbeef"), "frame");
  assert.equal(errorCode("refused: /series/abc/metadata answered 404"), "refused");
  assert.equal(errorCode("https://host.example/x"), "https");
  assert.equal(errorCode("42"), "other");
});

const CHROME_LINUX = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";
const FIREFOX_ANDROID = "Mozilla/5.0 (Android 14; Mobile; rv:133.0) Gecko/133.0 Firefox/133.0";
const SAFARI_MAC = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15";
const CHROME_IOS = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131.0.6778.73 Mobile/15E148 Safari/604.1";

/** The device is its engine and major version, system family, cores, memory, screen and renderer kind: never the user agent or the renderer's name. */
test("the device is told by kind, never by its strings", () => {
  const screen = { width: 412.4, height: 915, dpr: 2.625 };
  const d = deviceOf({ userAgent: FIREFOX_ANDROID, hardwareConcurrency: 8, deviceMemory: undefined }, screen, "Adreno (TM) 740");
  assert.deepEqual(d, { engine: "firefox", major: 133, system: "android", mobile: true, cores: 8, memoryGB: null, link: null,
    screen: { width: 412, height: 915, dpr: 2.625 }, renderer: "hardware" });
  assert.deepEqual(Object.values(d).filter((v) => typeof v === "string" && /Adreno|Mozilla/.test(v)), []);
  const c = deviceOf({ userAgent: CHROME_LINUX, hardwareConcurrency: 4, deviceMemory: 8, connection: { effectiveType: "4g" } }, screen, "SwiftShader");
  assert.deepEqual([c.engine, c.major, c.system, c.mobile, c.memoryGB, c.link, c.renderer], ["chromium", 131, "linux", false, 8, "4g", "software"]);
  assert.deepEqual([deviceOf({ userAgent: SAFARI_MAC }, screen, null)].map((x) => [x.engine, x.major, x.system, x.renderer]), [["webkit", 18, "macos", null]]);
  assert.deepEqual([deviceOf({ userAgent: CHROME_IOS }, screen, "Apple GPU")].map((x) => [x.engine, x.major, x.system]), [["webkit", 17, "ios"]]);
  assert.deepEqual([deviceOf({ userAgent: SAFARI_MAC, maxTouchPoints: 5 }, screen, null)].map((x) => [x.engine, x.major, x.system, x.mobile]), [["webkit", 18, "ios", true]]);
});

// Each agent below is quoted with its source in docs/app/evidence/readers-devices.md §Our own readers (EDGE_WINDOWS excepted: built, not quoted).
const SAFARI_IOS_26 = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1";
const CHROME_IOS_26 = "Mozilla/5.0 (iPhone; CPU iPhone OS 26_0_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/140.0.7339.122 Mobile/15E148 Safari/604.1";
const SAFARI_IPAD_26 = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Safari/605.1.15";
const EDGE_WINDOWS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0";
const kind = (navigator) => { const d = deviceOf(navigator, { width: 1, height: 1, dpr: 1 }, null); return [d.engine, d.major, d.system, d.mobile]; };

/** iOS 26 is counted as 26 whichever browser: Safari's `OS` token is frozen at 18_6, its `Version` token is not; Chrome's `OS` token is not frozen. */
test("iOS 26 is counted as 26, not as the frozen 18", () => {
  assert.deepEqual(kind({ userAgent: SAFARI_IOS_26, maxTouchPoints: 5 }), ["webkit", 26, "ios", true]);
  assert.deepEqual(kind({ userAgent: CHROME_IOS_26, maxTouchPoints: 5 }), ["webkit", 26, "ios", true]);
});

/** A Mac agent with a touch screen is an iPad, mobile; without one it stays a Mac computer; a touch screen on any other system changes nothing. */
test("an iPad is told from a Mac by touch, and only a Mac agent is", () => {
  assert.deepEqual(kind({ userAgent: SAFARI_IPAD_26, maxTouchPoints: 5 }), ["webkit", 26, "ios", true]);
  assert.deepEqual(kind({ userAgent: SAFARI_IPAD_26, maxTouchPoints: 0 }), ["webkit", 26, "macos", false]);
  assert.deepEqual(kind({ userAgent: EDGE_WINDOWS, maxTouchPoints: 10 }), ["chromium", 131, "windows", false]);
  assert.deepEqual(kind({ userAgent: CHROME_LINUX, maxTouchPoints: 10 }), ["chromium", 131, "linux", false]);
});

const page = {
  memory: { windowFrames: 4096, frameBytes: 65_536, tabBytes: 512_000_000, discarded: false },
  frames: 515, codec: "av1", delivery: "view", client: "ts", preset: "nearby", fillFrames: 515, by: "address", firstPictureMs: 812.6, firstExactMs: 8040.2, losslessPresses: 2,
  progress: { have: 300, total: 515, fillMs: null, seen: { exact: 280, inexact: 1, unchecked: 19, routes: { "av1-webcodecs": 300 } } },
  errors: ["frame 3: lossless: refused", "frame 9: lossless: refused", "connect: https://host.example:4433/ lost"],
};
const telemetry = {
  at: 1500, have: 300, total: 515, decodedAhead: 12, decodedBehind: 3, cached: { ahead: 40, decoded: 260, waitingPeak: 3 }, fromCache: 0,
  wireMs: 21.5, decodeMs: { view: 3.2, level: null, exact: 41.7 }, paintMs: 1.1, allViewableMs: 2900.4, allExactMs: null, arrivals: { bytes: 12_345_678, frames: 300, owed: 7 }, link: { rttMs: 31, packetsLost: 2, packetsSent: 9000 },
};

/**
 * The report is exactly the fields of docs/adr/telemetry-in-production.md §8, so a field added without its row fails here; times are whole ms from
 * the page's clock, null where not reached; errors counted by code.
 */
test("the report holds the ADR's fields and no other", () => {
  const steps = stepsOf(1000);
  steps.step(1200, 1);
  steps.painted(1230, 1);
  steps.told({ i: 1, held: false, filling: true });
  const breaks = breaksOf(1000);
  breaks.add(1300.2, "closed", 0, true);
  breaks.painted(1480.6);
  const r = reportOf({ visit: "v", openedAt: 1000, at: 4000.4, sent: 1, page: { ...page, from: "team" }, telemetry, device: { engine: "chromium" }, steps, breaks });
  assert.deepEqual(r, {
    schema: 7, from: "team", visit: "v", sent: 1, by: "address", openMs: 3000,
    series: { frames: 515, codec: "av1", delivery: "view", client: "ts", preset: "nearby", fillFrames: 515 },
    firstPictureMs: 813, firstExactMs: 8040, fillMs: null, allViewableMs: 2900, allExactMs: null,
    frames: { received: 300, exact: 280, inexact: 1, unchecked: 19, routes: { "av1-webcodecs": 300 } },
    losslessPresses: 2,
    errors: { frame: 2, connect: 1 },
    view: { at: 500, held: 300, window: 515, decodedAhead: 12, decodedBehind: 3, cached: 300, cachedAhead: 40, fromCache: 0, cacheQueuePeak: 3,
      downloadMs: 21.5, decodeMs: { view: 3.2, level: null, exact: 41.7 }, paintMs: 1.1, bytes: 12_345_678, linkFrames: 300, linkOwed: 7, rttMs: 31,
      packetsLost: 2, packetsSent: 9000 },
    device: { engine: "chromium" },
    breaks: [[300, "closed", 0, true, 180]],
    breaksLeftOut: 0,
    memory: { windowFrames: 4096, windowMiB: 256, frameBytes: 65_536, tabBytes: 512_000_000, discarded: false },
    steps: [[200, 1, 30, 1]],
    stepsLeftOut: 0,
  });
  assert.equal(Object.keys(r)[1], "from", "the receiver reads `from` right after the schema");
  const early = reportOf({ visit: "v", openedAt: 0, at: 1, sent: 0, page, telemetry: null, device: null });
  assert.deepEqual([early.view, early.allViewableMs, early.allExactMs, early.steps, early.stepsLeftOut, early.breaks, early.breaksLeftOut], [null, null, null, [], 0, [], 0]);
  assert.doesNotMatch(JSON.stringify(r), /host\.example|https?:/);
});

/** Memory a browser does not say, and a window no frame size bounds, are null, not zero or Infinity; a discarded tab says so. */
test("memory the page cannot know is null", () => {
  const unknown = { memory: { windowFrames: Infinity, frameBytes: NaN, tabBytes: null, discarded: undefined } };
  const r = reportOf({ visit: "v", openedAt: 0, at: 1, sent: 0, page: { ...page, ...unknown }, telemetry: null, device: null });
  assert.deepEqual(r.memory, { windowFrames: null, windowMiB: null, frameBytes: null, tabBytes: null, discarded: null });
  const back = reportOf({ visit: "v", openedAt: 0, at: 1, sent: 0, page: { ...page, memory: { ...page.memory, discarded: true } }, telemetry: null, device: null });
  assert.equal(back.memory.discarded, true);
  assert.deepEqual(reportOf({ visit: "v", openedAt: 0, at: 1, sent: 0, page: { ...page, memory: undefined }, telemetry: null, device: null }).memory.tabBytes, null);
});

/** The tab's memory is Chrome's count where it gives one, and null where the call is missing, throws or rejects (a page not cross-origin isolated). */
test("the tab's memory is the browser's count or null", async () => {
  assert.equal(await tabBytes({ measureUserAgentSpecificMemory: async () => ({ bytes: 123_456_789, breakdown: [] }) }), 123_456_789);
  assert.equal(await tabBytes({}), null);
  assert.equal(await tabBytes({ measureUserAgentSpecificMemory: () => { throw new DOMException("not isolated", "SecurityError"); } }), null);
  assert.equal(await tabBytes({ measureUserAgentSpecificMemory: () => Promise.reject(new Error("no")) }), null);
});

/** The first picture is the first painted, whatever it is; the first exact picture is the first exact frame's, a resolution preview's or a view's never. */
test("the first picture and the first exact picture are stamped apart", () => {
  const visit = { firstPictureMs: null, firstExactMs: null };
  shownAt(visit, { drawnMs: 400, exact: "unchecked" });
  shownAt(visit, { drawnMs: 450, exact: "unchecked", level: 1 });
  assert.deepEqual(visit, { firstPictureMs: 400, firstExactMs: null });
  shownAt(visit, { drawnMs: 9000, exact: true });
  shownAt(visit, { drawnMs: 9500, exact: true });
  assert.deepEqual(visit, { firstPictureMs: 400, firstExactMs: 9000 });
});

/** A browser that keeps no link counters reports them null, not zero. */
test("link counters a browser does not keep are null", () => {
  const r = reportOf({ visit: "v", openedAt: 0, at: 1, sent: 0, page, telemetry: { ...telemetry, link: null, arrivals: undefined }, device: null });
  assert.deepEqual([r.view.rttMs, r.view.packetsLost, r.view.packetsSent, r.view.bytes, r.view.linkFrames, r.view.linkOwed], [null, null, null, null, null, null]);
});

/** The longest visit stays within MOST_BYTES: steps are kept from the first until the next would not fit, and the rest counted as left out. */
test("a report holds at most MOST_BYTES, saying how many steps it left out", () => {
  const steps = stepsOf(0);
  for (let k = 0; k < 10_000; k++) {
    steps.step(36_000_000 + k * 1000, 9000 + (k % 999));
    steps.painted(36_000_000 + k * 1000 + 99_999, 9000 + (k % 999));
    steps.told({ i: 9000 + (k % 999), held: false, filling: false });
  }
  assert.equal(steps.list.length + steps.past, 10_000);
  const breaks = breaksOf(0);
  for (let k = 0; k < MOST_BREAKS + 3; k++) breaks.add(36_000_000 + k, k % 2 ? "offline" : "back", k % 2 ? null : 86_400_000, false);
  const r = reportOf({ visit: crypto.randomUUID(), openedAt: 0, at: 99_000_000, sent: 99, page: { ...page, from: "user" }, telemetry, device: { engine: "chromium" }, steps, breaks });
  const bytes = new TextEncoder().encode(JSON.stringify(r)).length;
  assert.ok(bytes <= MOST_BYTES && bytes > MOST_BYTES - 32, `${bytes} bytes`);
  assert.equal(r.steps.length + r.stepsLeftOut, 10_000);
  assert.deepEqual(r.steps[0], [36_000_000, 9000, 99_999, 2]);
  assert.deepEqual([r.breaks.length, r.breaksLeftOut], [MOST_BREAKS, 3]);
  assert.ok(r.breaks.every((b) => JSON.stringify(b).length < 40), "each break under 40 bytes");
  const few = reportOf({ visit: "v", openedAt: 0, at: 1, sent: 0, page, telemetry, device: null, steps: { list: [[1, 2, 3]], past: 0 } });
  assert.deepEqual([few.steps, few.stepsLeftOut], [[[1, 2, 3]], 0]);
});

/** One beacon to the transport file's `reports_url`, a JSON string body, which the browser sends as text/plain: no preflight. */
test("a report is sent as one text body to the transport file's reports_url", () => {
  const sent = [];
  const url = "https://pacs.example:4433/visit-report";
  assert.equal(send({ visit: "v" }, url, (to, body) => (sent.push([to, body]), true)), true);
  assert.deepEqual(sent, [[url, '{"visit":"v"}']]);
  assert.equal(send({ visit: "v" }, url, () => false), false);
});
