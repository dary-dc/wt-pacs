/** The bench in a dedicated worker, where the product decodes and paints. */
import { run } from "./bench.js";

onmessage = async ({ data }) => {
  try {
    const bundle = await (await fetch(data.bundle)).arrayBuffer();
    const digests = data.metadata ? (await (await fetch(data.metadata)).json()).digests?.frames : null;
    await run({ ...data, bundle, digests, emit: (row) => postMessage(row) });
  } catch (e) {
    postMessage({ kind: "error", reason: String(e?.stack ?? e) });
  }
};
