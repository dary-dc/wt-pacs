// Appended to client/transport/downloader.test.mjs at cae490725, before its last console.log; run with node.
// Printed: "PROBE idle redial: dials 1, closed [[1,1]]" — the change closed session 1 and dialled nothing.
/** REVIEW PROBE: a change while nothing is owed (between paced asks): does redial dial at once? */
async function reviewIdleRedial() {
  const w = await changeWorld("review-idle", { networkChange: "redial" }, async () => alive(true));
  await onmessage({ data: { kind: "ask", index: 0 } });
  for (let n = 0; n < 50 && !posted.some((m) => m.kind === "frame"); n++) await new Promise((r) => setTimeout(r, 10));
  w.change();
  await new Promise((r) => setTimeout(r, 100));
  console.log(`PROBE idle redial: dials ${w.dials.length}, closed ${JSON.stringify(w.closedAt)}`);
}
await reviewIdleRedial();
