// Which request the session hands an ended run's frame to once that frame is requested again.
// Run from a checkout of claude/release-v0 at 95c78e0e9: RV=<that checkout> node --experimental-transform-types stray.ts
const { FrameSession } = await import(`${process.env.RV}/client/transport/ts/frame-session.ts`);

class Probe extends FrameSession {
  constructor() { super({}); }
  async sendFod() {}
  close() {}
  land(i: number) { this.deliver(i, new Uint8Array([i]), 0); }
}

const s = new Probe();
const got: string[] = [];
s.fillFrames(0, 9, (f) => got.push(`old run:${f.frameIndex}`));
s.fillFrames(1, 3, (f) => got.push(`new run:${f.frameIndex}`));
s.land(1);
s.land(1);
const asked = s.requestFrame(5).then((f) => got.push(`ask:${f.frameIndex}`));
await Promise.resolve();
s.land(5);
await asked;
s.land(5);
s.land(7);
console.log(got.join(" | "));
