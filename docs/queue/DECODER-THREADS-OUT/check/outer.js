self.onmessage = (e) => {
  const w = new Worker("/lab/decode-threads/zzcheck/inner.js", { type: "module" });
  w.onmessage = (m) => { self.postMessage(m.data); w.terminate(); };
  w.postMessage(e.data);
};
