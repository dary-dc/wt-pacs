// The page's View role on React Native's runtime: the canvas, the WebGPU device, the view worker started on a worker
// runtime, then the visit: fill, step, play, each run's rows written for the runner. docs/app/evidence/react-native-runs-the-page.md §10
import React, { useEffect, useRef, useState } from "react";
import { PixelRatio, StyleSheet, View } from "react-native";
import { getCurrentThreadId } from "react-native-worklets";
import { createCore } from "rn-page-core";
import { now } from "../../../client/view/clock.js";
import { startViewWorker } from "./worker-scope";
import visit from "./visit.json";

/** Device pixels of the canvas. */
const SIDE = 960;
const ONE_TO_ONE = { fit: false, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false };
/** The counted run first; each mutant must fail the check it names. */
const RUNS = [
  { name: "counted" },
  { name: "want", mutant: "want", breaks: "C3" },
  { name: "flip", mutant: "flip", breaks: "C4" },
  { name: "copy", mutant: "copy", breaks: "C5" },
  { name: "shader", mutant: "shader", breaks: "C6" },
];
const FILL_MS = 300_000;
const MUTANT_FILL_MS = 60_000;
/** ms the counted run holds its session open after the fill, for the runner's socket check (C2). */
const HOLD_MS = 30_000;
const SHOWN_MS = 10_000;
const PLAY = { fps: 10, ms: 3_000 };

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (what, test, ms) => {
  const t = now();
  while (!test()) {
    if (now() - t > ms) throw new Error(`${what}: not within ${ms} ms`);
    await sleep(20);
  }
};

async function runOne(core, canvas, run) {
  const meta = visit.metadata;
  const n = meta.frameCount;
  const dpr = PixelRatio.get();
  const rows = { run: run.name, mutant: run.mutant ?? null, breaks: run.breaks ?? null, n, pageThread: getCurrentThreadId(), steps: [], shown: [], played: [], errors: [], progress: null };
  const step = (name, extra = {}) => {
    rows.steps.push({ name, at: now(), ...extra });
    console.log(`rn-page ${run.name}: ${name}`);
    core.write(`run-${run.name}.json`, JSON.stringify(rows));
  };
  const replies = new Map();
  let next = 0;
  let playing = false;
  const onMessage = (m) => {
    if (m.kind === "scope") return void replies.get("scope")?.(m);
    if (m.kind === "reply") {
      replies.get(m.id)?.(m);
      return void replies.delete(m.id);
    }
    if (m.type === "progress") rows.progress = { have: m.have, total: m.total, fillMs: m.fillMs };
    if (m.type === "shown") (playing ? rows.played : rows.shown).push({ i: m.i, exact: m.exact, at: now() });
    if (m.type === "failed" || m.type === "ended") rows.errors.push({ type: m.type, scope: m.scope, reason: m.reason, i: m.i });
    if (m.type === "renderer") rows.renderer = m.renderer ?? m.error;
  };
  mark(core, `${run.name}: starting its runtime`);
  const post = startViewWorker(`view-${run.name}`, core, { ...run, url: visit.url, cert: visit.cert }, meta, onMessage);
  const call = (kind, args = {}) =>
    new Promise((resolve, reject) => {
      const id = next++;
      replies.set(id, (m) => (m.error ? reject(new Error(m.error)) : resolve(m.value)));
      post({ kind, id, ...args });
    });
  const scope = () => new Promise((resolve) => (replies.set("scope", resolve), post({ kind: "scope" })));
  try {
    step("start");
    post({ kind: "start", canvas, meta, decode: n, keepMs: 0, size: { width: SIDE / dpr, height: SIDE / dpr, dpr } });
    post({ kind: "display", display: { pose: ONE_TO_ONE } });
    await call("connect", { issuedAt: now(), sent: [] });
    step("connected");
    await until("fill", () => rows.progress?.have === n, run.mutant ? MUTANT_FILL_MS : FILL_MS);
    step("filled", rows.progress);
    if (run.name === "counted") {
      core.write("hold.json", JSON.stringify({ at: now() }));
      await sleep(HOLD_MS);
      step("held");
    }
    for (let i = 0; i < n; i++) {
      post({ kind: "show", i });
      await until(`frame ${i} shown`, () => rows.shown.some((s) => s.i === i), SHOWN_MS);
    }
    step("stepped");
    playing = true;
    post({ kind: "play", fps: PLAY.fps, t0: now(), source: "timeout" });
    await sleep(PLAY.ms);
    post({ kind: "pause" });
    await sleep(200);
    playing = false;
    step("played", { frames: rows.played.length });
  } catch (e) {
    rows.errors.push({ type: "visit", reason: e.message });
  }
  Object.assign(rows, await Promise.race([scope(), sleep(5_000).then(() => ({ scopeError: "no answer" }))]));
  delete rows.kind;
  await call("close").catch((e) => rows.errors.push({ type: "close", reason: e.message }));
  step("closed");
}

async function runAll(core, canvas) {
  for (const run of RUNS) await runOne(core, canvas, run);
  core.write("done.json", JSON.stringify({ at: now() }));
}

/** The last stage reached before the visit, for a launch that dies before its first rows. */
const stages = [];
function mark(core, stage) {
  stages.push({ stage, at: now() });
  console.log(`rn-page: ${stage}`);
  core.write("stages.json", JSON.stringify(stages));
}

export default function App() {
  const ref = useRef(null);
  const [core] = useState(createCore);
  const [webgpu, setWebgpu] = useState(null);
  useEffect(() => {
    mark(core, "native object made");
    mark(core, "loading react-native-webgpu");
    setWebgpu(require("react-native-webgpu"));
    mark(core, "react-native-webgpu installed");
  }, [core]);
  useEffect(() => {
    if (!webgpu) return;
    (async () => {
      const adapter = await navigator.gpu.requestAdapter();
      mark(core, "adapter");
      const device = await adapter.requestDevice();
      mark(core, "device");
      const context = ref.current.getContext("webgpu");
      mark(core, "context");
      const info = adapter.info ?? {};
      const pick = (o, keys) => Object.fromEntries(keys.map((k) => [k, o[k]]));
      const usage = {
        GPUBufferUsage: pick(GPUBufferUsage, ["MAP_READ", "COPY_DST", "UNIFORM"]),
        GPUTextureUsage: pick(GPUTextureUsage, ["COPY_SRC", "COPY_DST", "TEXTURE_BINDING", "RENDER_ATTACHMENT"]),
        GPUMapMode: pick(GPUMapMode, ["READ"]),
      };
      const renderer = [info.vendor, info.architecture, info.device, info.description].filter(Boolean).join(" ");
      await runAll(core, { device, context, format: navigator.gpu.getPreferredCanvasFormat(), renderer, usage });
    })().catch((e) => {
      console.log(`rn-page: ${e?.stack ?? e}`);
      core.write("done.json", JSON.stringify({ error: String(e?.message ?? e) }));
    });
  }, [core, webgpu]);
  const side = SIDE / PixelRatio.get();
  const Canvas = webgpu?.Canvas ?? View;
  return (
    <View style={styles.screen}>
      <Canvas ref={ref} style={{ width: side, height: side }} />
    </View>
  );
}

const styles = StyleSheet.create({ screen: { flex: 1, backgroundColor: "black", alignItems: "center", justifyContent: "center" } });
