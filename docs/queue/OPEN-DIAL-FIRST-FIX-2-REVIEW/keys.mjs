// node keys.mjs <tree>: per spelling of wt_url, whether the list's dialling link opens, and the cache key each kind of link files under.
// The ordinary link's key is the transport file's wt_url as written (viewer.js startOf -> cacheOf); the dialling link's is dial.url.
import path from "node:path";
const tree = path.resolve(process.argv[2] ?? ".");
const { checkDial, dialFields, dialOf } = await import(`${tree}/client/viewer/dial-link.js`);
const { trustedPort } = await import(`${tree}/client/viewer/list.js`);
const view = { frameCount: 50, width: 2560, height: 3328, bitsStored: 12, signed: false, codec: "av1", lossy: { q: 8, g: 8, depth: 10, bitsStored: 12 }, sourceFingerprint: "0123456789abcdef" };
for (const wt_url of ["https://h.example/id/62312d7138", "https://h.example:443/id/62312d7138", "https://H.example/id/62312d7138", "https://h.example:4433/id/62312d7138", "https://h.example:4433/id/62312d7138/"]) {
  const file = { wt_url, cert_sha256: "" };
  const port = trustedPort(file, "h.example");
  const dial = dialOf(new URLSearchParams(dialFields(view, port)), "b1-q8", "h.example");
  let opens = "opens";
  try { checkDial(dial, view, file); } catch (e) { opens = "REFUSED"; }
  console.log(`${wt_url.padEnd(42)} ${opens.padEnd(8)} keys ${dial.url === wt_url ? "one" : "TWO"} (dialling ${dial.url})`);
}
