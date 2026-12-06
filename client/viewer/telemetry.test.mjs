import assert from "node:assert/strict";
import test from "node:test";
import { byAddress, choice, choose, deviceOf, dialUrl, ENDPOINT, errorCode, offered, reportOf, send, shownAt } from "./telemetry.js";

const storage = () => {
  const m = new Map();
  return { getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, v) };
};

/** The address turns telemetry on by `telemetry=1` alone: any other value, or none, leaves it to the user's choice. */
test("the address turns it on by telemetry=1 alone", () => {
  assert.equal(byAddress(new URLSearchParams("telemetry=1")), true);
  for (const q of ["", "telemetry=0", "telemetry=true", "metrics=1", "telemetry"]) assert.equal(byAddress(new URLSearchParams(q)), false, q);
});

/** Only the address names the visit on the session URL, after any query it had; a person's choice or none dials the URL as given. */
test("the session URL names the visit when the address turned telemetry on, and only then", () => {
  const id = "0f8c2a4e-9b1d-4c3e-8a7f-1d2e3f4a5b6c";
  assert.equal(dialUrl("https://h:4433/", id, "address"), `https://h:4433/?visit=${id}`);
  assert.equal(dialUrl("https://h:4433/s/a?digest=x", id, "address"), `https://h:4433/s/a?digest=x&visit=${id}`);
  for (const by of ["user", null]) assert.equal(dialUrl("https://h:4433/", id, by), "https://h:4433/", String(by));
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

/** Only a 204 offers the choice: a host without the receiver answers 404, a failed fetch offers nothing. */
test("the host offers reports by a 204 alone", async () => {
  const asked = [];
  const answer = (status) => (url, init) => (asked.push([url, init.cache]), Promise.resolve({ status }));
  assert.equal(await offered(answer(204)), true);
  assert.equal(await offered(answer(404)), false);
  assert.equal(await offered(answer(200)), false);
  assert.equal(await offered(() => Promise.reject(new TypeError("offline"))), false);
  assert.deepEqual(asked[0], [ENDPOINT, "no-store"]);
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
});

const page = {
  frames: 515, codec: "av1", delivery: "view", client: "ts", fill: true, window: "release", fillFrames: 515, by: "address", firstPictureMs: 812.6, firstExactMs: 8040.2, losslessPresses: 2,
  progress: { have: 300, total: 515, fillMs: null, seen: { exact: 280, inexact: 1, unchecked: 19, routes: { "av1-webcodecs": 300 } } },
  errors: ["frame 3: lossless: refused", "frame 9: lossless: refused", "connect: https://host.example:4433/ lost"],
};
const telemetry = {
  at: 1500, have: 300, total: 515, decodedAhead: 12, cached: { ahead: 40, decoded: 260, waitingPeak: 3 }, fromCache: 0,
  wireMs: 21.5, decodeMs: { view: 3.2, level: null, exact: 41.7 }, paintMs: 1.1, allViewableMs: 2900.4, allExactMs: null, arrivals: { bytes: 12_345_678, frames: 300 }, link: { rttMs: 31, packetsLost: 2, packetsSent: 9000 },
};

/**
 * The report is exactly the fields of docs/adr/telemetry-in-production.md §8, so a field added without its row fails here; times are whole ms from
 * the page's clock, null where not reached; errors counted by code.
 */
test("the report holds the ADR's fields and no other", () => {
  const r = reportOf({ visit: "v", openedAt: 1000, at: 4000.4, sent: 1, page, telemetry, device: { engine: "chromium" } });
  assert.deepEqual(r, {
    schema: 3, visit: "v", sent: 1, by: "address", openMs: 3000,
    series: { frames: 515, codec: "av1", delivery: "view", client: "ts", fill: true, window: "release", fillFrames: 515 },
    firstPictureMs: 813, firstExactMs: 8040, fillMs: null, allViewableMs: 2900, allExactMs: null,
    frames: { received: 300, exact: 280, inexact: 1, unchecked: 19, routes: { "av1-webcodecs": 300 } },
    losslessPresses: 2,
    errors: { frame: 2, connect: 1 },
    view: { at: 500, held: 300, window: 515, decodedAhead: 12, cached: 300, cachedAhead: 40, fromCache: 0, downloadMs: 21.5,
      decodeMs: { view: 3.2, level: null, exact: 41.7 }, paintMs: 1.1, bytes: 12_345_678, rttMs: 31, packetsLost: 2, packetsSent: 9000 },
    device: { engine: "chromium" },
  });
  const early = reportOf({ visit: "v", openedAt: 0, at: 1, sent: 0, page, telemetry: null, device: null });
  assert.deepEqual([early.view, early.allViewableMs, early.allExactMs], [null, null, null]);
  assert.doesNotMatch(JSON.stringify(r), /host\.example|https?:/);
});

/** The first picture is the first painted, whatever it is; the first exact picture is the first exact frame's, a resolution preview's or a view's never. */
test("the first picture and the first exact picture are stamped apart", () => {
  const visit = { firstPictureMs: null, firstExactMs: null };
  shownAt(visit, { drawnMs: 400, exact: false });
  shownAt(visit, { drawnMs: 450, exact: "unchecked", level: 1 });
  assert.deepEqual(visit, { firstPictureMs: 400, firstExactMs: null });
  shownAt(visit, { drawnMs: 9000, exact: true });
  shownAt(visit, { drawnMs: 9500, exact: true });
  assert.deepEqual(visit, { firstPictureMs: 400, firstExactMs: 9000 });
});

/** A browser that keeps no link counters reports them null, not zero. */
test("link counters a browser does not keep are null", () => {
  const r = reportOf({ visit: "v", openedAt: 0, at: 1, sent: 0, page, telemetry: { ...telemetry, link: null, arrivals: undefined }, device: null });
  assert.deepEqual([r.view.rttMs, r.view.packetsLost, r.view.packetsSent, r.view.bytes], [null, null, null, null]);
});

/** One beacon to the endpoint, a JSON string body, which the browser sends as text/plain: no preflight. */
test("a report is sent as one text body to the endpoint", () => {
  const sent = [];
  assert.equal(send({ visit: "v" }, (url, body) => (sent.push([url, body]), true)), true);
  assert.deepEqual(sent, [[ENDPOINT, '{"visit":"v"}']]);
  assert.equal(send({ visit: "v" }, () => false), false);
});
