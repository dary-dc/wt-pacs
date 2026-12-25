// n6: the client's own per-layout probe, as the viewer runs it, and what isConfigSupported says of each layout.
import { codecString, sequence } from "./av1-payload.js";
import { PROBES } from "./av1-probe.js";
import { probe } from "./av1-webcodecs.js";

async function layout(name) {
  const codec = codecString(sequence(Uint8Array.from(atob(PROBES[name].unit), (c) => c.charCodeAt(0))));
  const supported = async (hardwareAcceleration) =>
    (await VideoDecoder.isConfigSupported({ codec, hardwareAcceleration })).supported;
  return { codec, preferSoftware: await supported("prefer-software"), noPreference: await supported("no-preference"), exact: await probe(name) };
}

const run = async () => {
  if (typeof VideoDecoder !== "function") return { videoDecoder: "absent" };
  const out = {};
  for (const name of Object.keys(PROBES)) out[name] = await layout(name).catch((e) => ({ error: `${e.name}: ${e.message}` }));
  return out;
};
run().then((r) => postMessage(r), (e) => postMessage({ error: `${e.name}: ${e.message}` }));
