const root = process.argv[2];
const { dialFields, dialOf, checkDial } = await import(`${root}/client/viewer/dial-link.js`);
const { trustedPort } = await import(`${root}/client/viewer/list.js`).catch((e) => ({ trustedPort: null, e }));
const view = { frameCount: 50, width: 2560, height: 3328, bitsStored: 12, codec: "av1", lossy: { q: 8, g: 8, depth: 10, bitsStored: 12 }, sourceFingerprint: "0123456789abcdef" };
for (const [host, file] of [["h.example", "https://h.example/id/62312d7138"], ["h.example", "https://H.example:4433/id/62312d7138"], ["h.example", "https://h.example:4433/id/62312d7138"]]) {
  const port = trustedPort ? trustedPort({ wt_url: file.replace(/\/id\/.*/, "/"), cert_sha256: "" }, host) : "?";
  const dial = dialOf(new URLSearchParams({ series: "b1-q8", ...dialFields(view, port) }), "b1-q8", host);
  let r = "accepted";
  try { checkDial(dial, view, { wt_url: file, cert_sha256: "" }); } catch (e) { r = e.message; }
  console.log(`file ${file}: list's port ${port}, dials ${dial.url}: ${r}`);
}
