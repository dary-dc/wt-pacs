// The page's side of the view worker: a worklets worker runtime given a worker's scope, then client/view/view-worker.js.
import { createWorkletRuntime, getCurrentThreadId, scheduleOnRN, scheduleOnRuntime } from "react-native-worklets";
import { install } from "./view-scope";
import { loaded } from "./view-worker-entry";

/** Returns `post(message)`; the worker's messages reach `onMessage` on this runtime. */
export function startViewWorker(name, core, run, meta, onMessage) {
  const runtime = createWorkletRuntime({ name });
  scheduleOnRuntime(runtime, () => {
    "worklet";
    install(core, run, meta, (m) => scheduleOnRN(onMessage, m), getCurrentThreadId());
  });
  scheduleOnRuntime(runtime, () => {
    "worklet";
    globalThis.scope.loaded = loaded;
  });
  return (m) =>
    scheduleOnRuntime(runtime, () => {
      "worklet";
      globalThis.scope.deliver(m);
    });
}
