// The visit of docs/native/evidence/react-native-app.md §The visit: the product's controller and store as they are,
// three stand-ins under them (downloader, paint, events), rows written to the app's files for the runner.
import React, { useEffect } from "react";
import { NativeModules, PixelRatio, StyleSheet, View, requireNativeComponent } from "react-native";
import visit from "./visit.json";

const missing = [];
if (typeof performance.timeOrigin !== "number") {
  missing.push("performance.timeOrigin");
  performance.timeOrigin = Date.now() - performance.now();
}
if (typeof Promise.withResolvers !== "function") {
  missing.push("Promise.withResolvers");
  Promise.withResolvers = () => {
    let resolve, reject;
    const promise = new Promise((y, n) => ((resolve = y), (reject = n)));
    return { promise, resolve, reject };
  };
}
const { Controller } = require("../../client/view/controller.js");
const { now } = require("../../client/view/clock.js");

const Core = NativeModules.Core;
const FrameView = requireNativeComponent("FrameView");
// Device pixels painted, 1:1 with the frame's samples, so the paint compares with the reference to the code.
const SIDE = 960;
const ONE_TO_ONE = { fit: false, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false };
const STEPS = 10;
// Device pixels kept clear above the view, below the system's status bar, so the screenshot shows the view alone.
const CLEAR = 300;
const SECONDS = (s) => s * 1000;

const answer = (text) => {
  const a = JSON.parse(text);
  if (a?.error) throw new Error(a.error);
  return a;
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function run(kind) {
  const meta = visit.metadata;
  const n = meta.frameCount;
  const mid = Math.floor(n / 2);
  const dpr = PixelRatio.get();
  const rows = { kind, missing, n, dpr, side: SIDE, steps: [], shown: [], native: [], paints: [], errors: [] };
  const keep = new Map([[0, "first"], [mid, "jump"], [(mid + STEPS) % n, "scroll"]]);
  const save = () => Core.write(`${kind}.json`, JSON.stringify(rows));
  const step = (name, extra = {}) => rows.steps.push({ name, at: now(), ...extra });

  const paint = async (f, d) => {
    if (!f) return { drawn: now() };
    const i = f.info.index;
    const r = answer(await Core.paint(i, JSON.stringify(d), SIDE, SIDE, 1, keep.get(i) ?? ""));
    rows.paints.push({ i, ms: r.ms, thread: r.thread, renderer: r.renderer, display: keep.has(i) ? d : undefined });
    return { drawn: now(), ms: r.ms };
  };
  const emit = (type, data) => {
    if (type === "shown") rows.shown.push({ i: data.i, exact: data.exact, at: now() });
    if (type === "failed") rows.errors.push(data);
  };
  const controller = new Controller({ meta, decode: n, keepMs: 0, paint, emit, size: { width: SIDE / dpr, height: SIDE / dpr, dpr } });
  controller.setDisplay({ pose: ONE_TO_ONE });
  const downloader = { want: (misses) => Core.want(JSON.stringify(misses)).then(answer) };

  let open = true;
  const networks = [];
  let pump;
  let gone = false;
  const watchGo = kind === "change" && (async () => {
    while (open && !gone) {
      gone = await Core.exists("go");
      await sleep(250);
    }
  })();
  const until = async (what, test, ms) => {
    const t = now();
    while (!test()) {
      if (now() - t > ms) throw new Error(`${what}: not within ${ms} ms`);
      await sleep(50);
    }
  };

  try {
    step("open");
    answer(await Core.open(visit.url, visit.cert, JSON.stringify(meta)));
    pump = (async () => {
      while (open) {
        for (const e of answer(await Core.events(200))) {
          if (e.frame === undefined) {
            rows.native.push(e);
            if (e.network) networks.push(e);
            continue;
          }
          if (rows.native.filter((x) => x.decodeThread).length === 0) rows.native.push({ decodeThread: e.thread });
          const info = { index: e.frame, exact: e.exact, reason: e.reason, width: meta.width, height: meta.height, bits: meta.bitsStored,
            components: meta.channels ?? 1, signed: !!meta.signed, min: e.min, max: e.max, route: "htj2k", stamps: {} };
          controller.take({ frameIndex: e.frame, info });
        }
      }
    })();
    controller.issuedAt = now();
    controller.store.link(downloader, []);
    // The change visit asks frame 0 alone, then the rest once the runner has taken Wi-Fi away, so the fill crosses it.
    if (kind === "change") controller.store.want([0], 1);
    else controller.store.want(controller.want(), controller.decodeFirst);
    await until("first frame", () => rows.shown.some((s) => s.i === 0), SECONDS(120));
    step("first", { exact: rows.shown.find((s) => s.i === 0).exact });
    await save();
    if (kind === "change") {
      await Core.write("ready-change.json", "{}");
      await until("the runner's go", () => gone, SECONDS(120));
      step("go");
      controller.store.want(controller.want(), controller.decodeFirst);
    }
    await until("fill", () => controller.fillMs !== null, SECONDS(600));
    step("fill", { fillMs: controller.fillMs, seen: controller.seen, received: controller.received });
    if (kind === "change") await until("both changes", () => networks.length >= 2, SECONDS(120)).catch((e) => rows.errors.push({ scope: "change", reason: e.message }));
    await controller.show(mid);
    await controller.repaint();
    step("jump", { i: controller.current, lastShown: rows.shown.at(-1) });
    for (let k = 1; k <= STEPS; k++) {
      await controller.show(mid + k);
      await controller.repaint();
    }
    step("scroll", { i: controller.current, lastShown: rows.shown.at(-1) });
    rows.view = JSON.parse(await Core.viewRect());
  } catch (e) {
    rows.errors.push({ scope: "visit", reason: e.message });
  }
  open = false;
  await watchGo;
  await pump?.catch((e) => rows.errors.push({ scope: "events", reason: e.message }));
  rows.done = now();
  await save();
  await Core.write(`done-${kind}.json`, "{}");
}

export default function App() {
  useEffect(() => {
    Core.launch().then(run);
  }, []);
  return (
    <View style={styles.screen}>
      <FrameView style={{ marginTop: CLEAR / PixelRatio.get(), width: SIDE / PixelRatio.get(), height: SIDE / PixelRatio.get() }} />
    </View>
  );
}

const styles = StyleSheet.create({ screen: { flex: 1, backgroundColor: "black", alignItems: "flex-start", justifyContent: "flex-start" } });
