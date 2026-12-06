// The case that kills `order.has(d.next + 1)`: append to client/view/window.test.mjs (it uses its `world` and `settle`).
test("a decoder owed only its group's last frame takes no keyframe meanwhile", async () => {
  const w = await world("group-hold-last", { n: 50, g: 8, budget: 15, pauseAt: 23, decoders: 1 });
  await w.downloader({ kind: "want", indices: [16, 17, 18, 19, 20, 21, 22, 23] });
  await settle();
  await w.downloader({ kind: "want", indices: [32, 33, 34, 35, 36, 37, 38, 39, 23] });
  await new Promise((r) => setTimeout(r, 200));
  assert.deepEqual(w.failed.map((m) => `${m.index}: ${m.reason}`), []);
  for (const i of [23, 32, 39]) assert.ok(w.decoded.includes(i), `frame ${i} decoded: ${w.decoded}`);
});
