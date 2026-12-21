// Appended to client/transport/downloader.test.mjs at 496f5881c, before its last console.log; run with node.
// Printed: "PROBE 7 idle changes, no frame between: dials after each [2,3,4,5,6,6,6], closed [[1,1],...,[6,6]]"
//          "PROBE then an ask: dials 7, frame 1 true" — the sixth change closed session 6 and dialled nothing.
async function fixReviewProbe() {
  const w = await changeWorld("fix-review-probe", { networkChange: "redial" }, async () => alive(true));
  await onmessage({ data: { kind: "ask", index: 0 } });
  await landed(0);
  const seen = [];
  for (let k = 1; k <= 7; k++) {
    w.change();
    await new Promise((r) => setTimeout(r, 60));
    seen.push(w.dials.length);
  }
  console.log(`PROBE ${seen.length} idle changes, no frame between: dials after each ${JSON.stringify(seen)}, closed ${JSON.stringify(w.closedAt)}`);
  await onmessage({ data: { kind: "ask", index: 1 } });
  await landed(1);
  console.log(`PROBE then an ask: dials ${w.dials.length}, frame 1 ${posted.some((m) => m.kind === "frame" && m.index === 1)}`);
}
await fixReviewProbe();
