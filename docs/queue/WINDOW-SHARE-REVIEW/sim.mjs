const [dir, g, w, path] = [process.argv[2], +process.argv[3], +process.argv[4], process.argv[5].split(',').map(Number)];
const { wantOrder, decodedCount } = await import(`${dir}/client/view/controller.js`);
const n = 60; let cur = path[0], last = 0, toward = 0, turned = true, held = new Set();
const newer = dir.includes('ws');
let prev = new Set();
for (const i of path) {
  const sign = Math.sign(i - cur);
  if (newer) { if (sign) { turned = sign !== last; if (!turned) toward = sign; last = sign; } }
  else if (sign) [toward, last] = [sign === last ? sign : 0, sign];
  cur = i;
  const order = newer ? wantOrder(cur, n, g, toward, turned ? held : new Set()) : wantOrder(cur, n, g, toward, held);
  const d = order.slice(0, decodedCount(order, w, g));
  held = new Set(d.map((x) => Math.floor(x / g)));
  const fresh = d.filter((x) => !prev.has(x)); prev = new Set(d);
  console.log(`at ${String(i).padStart(2)} toward ${toward} ${newer?'turned '+(+turned):''} window ${[...d].sort((a,b)=>a-b).join(' ')} | new ${fresh.length}`);
}
