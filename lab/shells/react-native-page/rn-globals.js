// view-worker.js assigns the worker's `onmessage`; should React Native's runtime evaluate it too, that global exists.
globalThis.onmessage ??= null;
