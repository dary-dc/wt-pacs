const real = performance.now.bind(performance);
const ms = Number(process.env.RES || 1);
Object.defineProperty(performance, "now", { value: () => Math.floor(real() / ms) * ms, configurable: true });
const r = await Promise.race([depthOn("probe", servedLink({ rttMs: Number(process.env.RTT || 0), frameMs: Number(process.env.FMS || 0), bytes: 50_000 }), 16, 32), new Promise((r) => setTimeout(() => r("timed out"), 8000))]);
if (r === "timed out") console.log("depth now", String((await telemetryReply()).askDepth));
console.log(JSON.stringify(r, (k, v) => (Number.isNaN(v) ? "NaN" : v)), "frames posted", posted.filter((m) => m.kind === "frame").length);
process.exit(0);
