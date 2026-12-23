/**
 * Lab only: the product's WebSocket carrier, each dial and each session's close posted on `htj2k-transports` with its
 * time, epoch ms. lab/htj2k-transports/README.md, docs/transport/evidence/tcp-controllers.md §12
 */

import { TransportSession as WebSocketSession, type ConnectOptions } from "../../client/transport/ts/ws-session.ts";

export type { ConnectOptions, FrameResult, OpeningFill } from "../../client/transport/ts/ws-session.ts";

const report = new BroadcastChannel("htj2k-transports");
const at = () => performance.timeOrigin + performance.now();

export const TransportSession = {
  async connect(url: string, certSha256: string, options: ConnectOptions = {}) {
    const dial = at();
    const session = await WebSocketSession.connect(url, certSha256, options).catch((e) => {
      report.postMessage({ dial, failed: at() });
      throw e;
    });
    report.postMessage({ dial, open: at() });
    const close = session.close.bind(session);
    let closed = false;
    session.close = () => {
      if (!closed) {
        closed = true;
        // `live`: the downloader gave up on a socket still open (its silence rule, or a recycle), not one that ended.
        const socket = (session as unknown as { socket: WebSocket }).socket;
        const quietMs = performance.now() - session.stats().lastByteAt;
        report.postMessage({ close: at(), live: socket.readyState === WebSocket.OPEN, quietMs });
      }
      close();
    };
    return session;
  },
};
