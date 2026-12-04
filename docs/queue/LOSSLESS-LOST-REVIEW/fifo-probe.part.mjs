
/** PROBE (LOSSLESS-LOST-REVIEW): a fast scroll back over several dropped exact slices; the exact series' one decoder serves asks first in, first out. */
test("PROBE fifo: asks in flight and the hand's place after a fast scroll", async () => {
  const r = walkRig({ frames: 24, budget: 4 });
  for (let i = 2; i <= 7; i++) { await r.step(i); await r.c.showExact(); }
  await r.walk(7, 20);
  const queue = [];
  let inFlight = 0, maxInFlight = 0;
  r.c.exactClient.requestFrame = (i) => {
    r.exactAsks.push(i);
    inFlight += 1; maxInFlight = Math.max(maxInFlight, inFlight);
    const d = Promise.withResolvers();
    queue.push({ i, d });
    return d.promise;
  };
  const before = r.exactAsks.length;
  // Fast: every step shown at once, no wait for a paint.
  let back;
  for (let i = 19; i >= 2; i--) back = r.c.show(i);
  for (let k = 0; k < 20; k++) await new Promise(setImmediate);
  const servedBefore = [];
  // The one decoder: first in, first out, one at a time, until the hand's slice is served.
  let handServed = false;
  while (!handServed) {
    for (let k = 0; k < 20; k++) await new Promise(setImmediate);
    const next = queue.shift();
    if (!next) break;
    inFlight -= 1;
    servedBefore.push(next.i);
    next.d.resolve(exactFrame(next.i));
    if (next.i === 2) handServed = true;
  }
  console.log(JSON.stringify({ asksDuringScroll: r.exactAsks.slice(before), maxInFlight, servedUpToHand: servedBefore, handServed }));
});
