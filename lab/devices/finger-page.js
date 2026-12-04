/** The finger check's hook in the viewer, `?finger=TOKEN`: every ask and paint kept in the view worker, every refresh's line here, read over DevTools. lab/devices/README.md §The finger check */
import { now } from "../../client/view/clock.js";

const VIEW_MODULE = new URL("./release-view.js", import.meta.url).href;

export function fingerHooks() {
  const errors = [];
  addEventListener("error", (e) => errors.push(`uncaught: ${e.message}`));
  addEventListener("unhandledrejection", (e) => errors.push(`unhandled: ${e.reason?.message ?? e.reason}`));
  return {
    check: VIEW_MODULE,
    report: ({ error }) => error && errors.push(error),
    arm: () => {},
    failed: (why) => errors.push(String(why)),
    async run(page) {
      await page.view.check("watch");
      const status = document.getElementById("status");
      /** One row a refresh: `[at, the status line's slice, the slice painted, the slice asked]`, 0-based, null where there is none. */
      let refreshes = [];
      const tick = () => {
        const said = /^frame (\d+) of/.exec(status.textContent);
        refreshes.push([now(), said ? Number(said[1]) - 1 : null, page.shown()?.i ?? null, page.view.current]);
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
      globalThis.finger = {
        n: page.n,
        /** Now: the slice asked, the slice painted and its window, the line's slice, the two buttons' words, the picture's place on the page. */
        state() {
          const said = /^frame (\d+) of/.exec(status.textContent);
          const box = (id) => {
            const el = document.getElementById(id);
            const r = el.getBoundingClientRect();
            return { hidden: el.hidden || !r.width, x: r.left + r.width / 2, y: r.top + r.height / 2, top: r.top, bottom: r.bottom, text: el.textContent, className: el.className };
          };
          return { current: page.view.current, shown: page.shown()?.i ?? null, window: page.shown()?.window ?? null, said: said ? Number(said[1]) - 1 : null,
            view: box("view"), finger: box("finger"), lossless: box("lossless"), quality: box("quality") };
        },
        /** The script sets the slice a gesture starts from, as a step to it would. */
        go: (i) => void page.show(i),
        /** What was kept since the last read: the worker's asks and paints (release-view.js), this page's refreshes and errors. */
        async read() {
          const kept = { ...(await page.view.check("read")), refreshes, errors: [...errors, ...page.errors], at: now() };
          refreshes = [];
          errors.length = 0;
          return kept;
        },
      };
    },
  };
}
