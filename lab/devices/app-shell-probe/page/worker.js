onmessage = ({ data }) => {
  const wait = data instanceof SharedArrayBuffer ? Atomics.wait(new Int32Array(data), 0, 0, 10) : null;
  postMessage({ started: true, atomicsWait: wait });
};
