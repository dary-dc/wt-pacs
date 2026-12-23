const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs');
let down = true, hits = 0;
const srv = http.createServer((q, r) => {
  const u = q.url.split('?')[0];
  if (u === '/mod.js') { hits++; if (down) return q.socket.destroy(); }
  r.writeHead(200, { 'content-type': u.endsWith('.html') ? 'text/html' : 'text/javascript', 'cache-control': 'no-store' });
  r.end(fs.readFileSync('site' + u));
}).listen(8797, async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('http://127.0.0.1:8797/index.html');
  console.log('down:', await p.evaluate(() => ask('')), 'hits', hits);
  down = false;
  console.log('up, same url:', await p.evaluate(() => ask('')), 'hits', hits);
  console.log('up, new url:', await p.evaluate(() => ask('?2')), 'hits', hits);
  console.log('chromium', b.version()); await b.close(); srv.close();
});
