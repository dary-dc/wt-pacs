onmessage = ({ data: buffer }) => {
  const tag = Object.prototype.toString.call(buffer);
  try {
    const words = new Int32Array(buffer);
    words[1] = 7;
    postMessage({ step: "ready", tag });
    const wait = Atomics.wait(words, 0, 0, 3000);
    postMessage({ step: "done", wait, seen: words[2] });
  } catch (e) {
    postMessage({ step: "ready", tag, error: `${e.name}: ${e.message}` });
    postMessage({ step: "done", error: `${e.name}: ${e.message}` });
  }
};
