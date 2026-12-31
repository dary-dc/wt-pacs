/**
 * Media-complete WebTransport client (TypeScript).
 * Same wire as transport-wasm: FoD on bidi control, envelope on server uni streams.
 */

import { decodeFodBody, encodeFodMsg, hexToBytes, openingAskUrl, type FodMsg } from "./wire.ts";
import {
  ByteAccumulator,
  closedReasonOf,
  fillTo,
  FrameSession,
  le32,
  settleWithin,
  type ConnectOptions,
} from "./frame-session.ts";

export type { ConnectOptions, FrameResult, OpeningFill } from "./frame-session.ts";

export class TransportSession extends FrameSession {
  private constructor(
    private readonly transport: WebTransport,
    private readonly controlWriter: WritableStreamDefaultWriter<Uint8Array>,
    options: ConnectOptions,
  ) {
    super(options);
    this.listStreams = options.listStreams === true;
  }

  static async connect(
    wtUrl: string,
    certSha256: string,
    options: ConnectOptions = {},
  ): Promise<TransportSession> {
    const fill = options.fill;
    // No hash: a CA-signed certificate, verified as any page's is. docs/devices.md §4
    const pinned = certSha256 ? { serverCertificateHashes: [{ algorithm: "sha-256", value: hexToBytes(certSha256) }] } : {};
    let transport: WebTransport;
    try {
      transport = new WebTransport(fill ? openingAskUrl(wtUrl, fill) : wtUrl, pinned);
      await settleWithin(transport.ready, () => transport.close(), options.dialMs);
    } catch (e) {
      // The server never reached, as against a series refused behind `ready`: the downloader may dial the WebSocket.
      throw Object.assign(e as Error, { unreached: true });
    }

    // A series refused at open is closed right behind `ready`: its code, not the stream's error. docs/WIRE.md §Refusing a series
    const bi = await transport.createBidirectionalStream().catch(async (err) => {
      throw new Error(await transport.closed.then(closedReasonOf, () => `session closed: ${err?.message ?? String(err)}`));
    });
    const controlWriter = bi.writable.getWriter();
    const session = new TransportSession(transport, controlWriter, options);
    // The server is already pushing it, so the run is armed and never asked for.
    if (fill) session.armFill(fill.from, fill.to, fill.onFrame, fill.onError);

    session.watchClosed();
    session.pumpUni(transport.incomingUnidirectionalStreams);
    session.pumpControl(bi.readable);

    return session;
  }

  /** docs/CLIENTS.md#a-closed-session-is-noticed-at-once. */
  private watchClosed() {
    this.transport.closed.then(
      (info) => this.failAll(closedReasonOf(info)),
      (err) => this.failAll(`session closed: ${err?.message ?? String(err)}`),
    );
  }

  private async pumpUni(incoming: ReadableStream<ReadableStream<Uint8Array>>) {
    const reader = incoming.getReader();
    try {
      for (;;) {
        const { value: stream, done } = await reader.read();
        if (done || !stream) break;
        // Both stream modes write `[4B BE len][envelope]` per frame. Per-frame mode
        // ends the uni after one frame; shared mode keeps delivering frames on one uni.
        void this.pumpFramedStream(stream);
      }
    } catch {
      /* session closed */
    } finally {
      this.failAll("session closed: the media stream ended");
    }
  }

  private async pumpControl(readable: ReadableStream<Uint8Array>) {
    const reader = readable.getReader();
    const buf = this.newAccumulator();
    try {
      for (;;) this.onControl(await readFodFrom(reader, buf));
    } catch {
      /* control ended */
    }
  }

  /** The connection's own counters where the browser keeps them (WebTransport `getStats`: Firefox, not Chromium 158); ms. */
  async link(): Promise<{ rttMs?: number; packetsSent?: number; packetsLost?: number } | null> {
    const s = await (this.transport as WebTransport & { getStats?: () => Promise<Record<string, number>> }).getStats?.().catch(() => null);
    return s ? { rttMs: s.smoothedRtt, packetsSent: s.packetsSent, packetsLost: s.packetsLost } : null;
  }

  protected async sendFod(msg: FodMsg) {
    if (msg.op === "want" && this.listStreams) return this.sendList(encodeFodMsg(msg));
    await this.controlWriter.write(encodeFodMsg(msg));
  }

  private readonly listStreams: boolean;
  /** Only the newest list waits for its stream. */
  private listWaiting: Uint8Array | null = null;
  private opening = false;

  /** One open at a time, so stream IDs follow the lists; Chromium rejects an open when no stream is free rather than waiting. */
  private async sendList(bytes: Uint8Array) {
    this.listWaiting = bytes;
    if (this.opening) return;
    this.opening = true;
    try {
      while (this.listWaiting && !this.stats().closed) {
        const list = this.listWaiting;
        const stream = await this.transport.createUnidirectionalStream().catch(() => null);
        if (!stream) {
          await new Promise((ok) => setTimeout(ok, LIST_STREAM_RETRY_MS));
          continue;
        }
        if (this.listWaiting === list) this.listWaiting = null;
        const writer = stream.getWriter();
        writer.write(list).catch(() => {});
        writer.close().catch(() => {});
      }
    } finally {
      this.opening = false;
    }
  }

  close() {
    try {
      this.transport.close();
    } catch {
      /* ignore */
    }
  }
}

const LIST_STREAM_RETRY_MS = 10;

async function readFodFrom(
  reader: ReadableStreamDefaultReader<Uint8Array>,
  buf: ByteAccumulator,
): Promise<FodMsg> {
  if (!(await fillTo(reader, buf, 4))) throw new Error("control stream ended");
  const bodyLen = le32(buf.take(4));
  if (!(await fillTo(reader, buf, bodyLen))) throw new Error("control stream ended mid-message");
  return decodeFodBody(buf.take(bodyLen));
}
