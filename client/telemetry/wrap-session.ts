/** Wrap a session so `delivered` (or a failure) stamps when a frame of its list lands or is named lost. */

import { getTap } from "./tap.ts";

type Frame = { frameIndex: number };
type OnError = (frameIndex: number, reason: string) => void;

type SessionLike = {
  want(order: [number, number][], forget: number[], onFrame: (f: Frame) => void, onError?: OnError): void;
};

export function wrapSession<T extends object & SessionLike>(session: T): T {
  const handler: ProxyHandler<T> = {
    get(target, prop, receiver) {
      const v = Reflect.get(target, prop, receiver);
      if (prop === "want") {
        return (order: [number, number][], forget: number[], onFrame: (f: Frame) => void, onError: OnError = () => {}) => {
          getTap()?.gesture();
          target.want(
            order,
            forget,
            (f) => {
              getTap()?.onDelivered(f.frameIndex);
              onFrame(f);
            },
            (i, reason) => {
              getTap()?.onAskFailed(i, reason);
              onError(i, reason);
            },
          );
        };
      }
      if (typeof v === "function") {
        return (v as (...a: unknown[]) => unknown).bind(target);
      }
      return v;
    },
    getPrototypeOf(t) {
      return Reflect.getPrototypeOf(t);
    },
  };
  return new Proxy(session, handler);
}
