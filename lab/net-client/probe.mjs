// Does headless Chromium on this machine reach public origins over QUIC (UDP 443)? One line per origin, then a verdict.
//   NODE_PATH=$(npm root -g) node lab/net-client/probe.mjs [origin ...]
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");
const ORIGINS = process.argv.slice(2).length ? process.argv.slice(2) : ["cloudflare-quic.com", "www.google.com", "www.youtube.com"];

/** The protocol the page's own navigation used, with QUIC forced for the origin: no TCP fallback is allowed for it. */
async function viaQuic(origin) {
  const browser = await chromium.launch({ args: [`--origin-to-force-quic-on=${origin}:443`, "--enable-quic"] });
  try {
    const page = await browser.newPage();
    const t0 = Date.now();
    await page.goto(`https://${origin}/`, { timeout: 15000, waitUntil: "domcontentloaded" });
    const proto = await page.evaluate(() => performance.getEntriesByType("navigation")[0].nextHopProtocol);
    return { origin, proto, ms: Date.now() - t0 };
  } catch (e) {
    return { origin, proto: "failed", error: String(e.message).split("\n")[0] };
  } finally {
    await browser.close();
  }
}

const rows = [];
for (const o of ORIGINS) { const r = await viaQuic(o); rows.push(r); console.log(JSON.stringify(r)); }
const h3 = rows.filter((r) => r.proto === "h3").length;
console.log(`quic-probe: ${h3}/${rows.length} origins reached over h3`);
process.exit(h3 === rows.length ? 0 : 1);
