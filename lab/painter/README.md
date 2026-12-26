# painter

The paint module (`client/paint/paint-worker.js`) on a thread of its own, behind one promise a paint: the paint
check's bench (`client/paint/check.mjs bench`, through `check.html`'s `time`) and [`../paint-reuse/`](../paint-reuse)
time it this way. No product page loads it; the viewer paints through its view worker.

| file | does |
| --- | --- |
| `painter.js` | places nothing itself: transfers the canvas (`transferControlToOffscreen`) to the worker and answers each `paint()` with one promise |
| `painter-worker.js` | runs `paint-worker.js` on its own thread: `start`, then one `painted` a paint |

```js
import { Painter } from "./lab/painter/painter.js";
const painter = new Painter(canvas, { onLost: (why) => status(why) });
await painter.renderer;                                  // rejects when nothing can be painted
await painter.paint(
  { pixels, width, height, bits, components, signed },  // pixels: the consumer's SharedArrayBuffer
  { photometric: "MONOCHROME2", rescale: { slope, intercept },
    voi: { center, width, function: "LINEAR" }, invert: false,
    view: { fit: true, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false } });
```
