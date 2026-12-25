// Times every callback the page's own scripts register, so a hold of the main thread can be told the page's or the
// engine's: docs/app/evidence/viewer-scroll-hold.md §Protocol. A classic script, first in the page's head.
(() => {
  /** [start ms, length ms, kind], performance.now()'s clock; load.js empties it at each phase's start and end. */
  const log = (globalThis.pageCallbacks = []);
  // A frame of the page's own files, not this one's: load.js, run by the shell, has none.
  const ours = () => (new Error().stack ?? "").split("\n").some((at) => at.includes(location.origin) && !at.includes("/callbacks.js"));
  const timed = (kind, f) =>
    typeof f !== "function" || !ours()
      ? f
      : function (...args) {
          const t = performance.now();
          try {
            return f.apply(this, args);
          } finally {
            log.push([t, performance.now() - t, kind]);
          }
        };
  const kindOf = (target, type) => `${target?.constructor?.name ?? "?"} ${type}`;

  const add = EventTarget.prototype.addEventListener;
  const remove = EventTarget.prototype.removeEventListener;
  const wrapped = new WeakMap();
  EventTarget.prototype.addEventListener = function (type, f, options) {
    if (typeof f === "function" && !wrapped.has(f)) wrapped.set(f, timed(kindOf(this, type), f));
    return add.call(this, type, wrapped.get(f) ?? f, options);
  };
  EventTarget.prototype.removeEventListener = function (type, f, options) {
    return remove.call(this, type, wrapped.get(f) ?? f, options);
  };

  // An `on…` property is set on its instance, but defined on the prototype that names the event.
  const handlers = [[Worker.prototype, ["onmessage", "onerror", "onmessageerror"]], [MessagePort.prototype, ["onmessage", "onmessageerror"]],
    [HTMLElement.prototype, ["oninput", "onchange", "onclick"]], [Document.prototype, ["onvisibilitychange"]]];
  for (const [proto, names] of handlers) {
    for (const name of names) {
      const own = Object.getOwnPropertyDescriptor(proto, name) ?? Object.getOwnPropertyDescriptor(Object.getPrototypeOf(proto), name);
      if (!own?.set) continue;
      Object.defineProperty(proto, name, { ...own, set(f) { own.set.call(this, timed(kindOf(this, name.slice(2)), f)); } });
    }
  }

  for (const name of ["setTimeout", "setInterval", "requestAnimationFrame"]) {
    const original = globalThis[name];
    globalThis[name] = function (f, ...rest) {
      return original.call(this, timed(name, f), ...rest);
    };
  }
  for (const name of ["ResizeObserver", "MutationObserver", "IntersectionObserver"]) {
    const Original = globalThis[name];
    if (Original) globalThis[name] = class extends Original { constructor(f, ...rest) { super(timed(name, f), ...rest); } };
  }
})();
