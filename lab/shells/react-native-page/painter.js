// The view worker's painter on WebGPU, in place of client/paint/paint-worker.js: client/native's paint.wgsl, the
// page's window table, and on each frame's first paint the trial's checks. docs/app/evidence/react-native-runs-the-page.md §10
import { tableShape, windowTable } from "../../../client/paint/voi.js";
import { now } from "../../../client/view/clock.js";
import WGSL from "../../../client/native/src/paint.wgsl";

/** The shader mutant adds one code value to every table lookup. */
const MUTANT_WGSL = WGSL.replace("return f32(textureLoad(table", "return 1.0 + f32(textureLoad(table");
const UNIFORM_BYTES = 80;
const ROW_ALIGN = 256;

let gpu = null;
const cached = { pixels: null, samples: null, key: null, table: null };

/** `canvas` is the page's `{ device, context, format, renderer, usage }`; the context is presented here, on this thread. */
export function start(canvas) {
  const { device, context, format, renderer } = canvas;
  const mutant = globalThis.scope?.run.mutant === "shader";
  const module = device.createShaderModule({ code: mutant ? MUTANT_WGSL : WGSL });
  const pipeline = (f) =>
    device.createRenderPipeline({
      layout: "auto",
      vertex: { module, entryPoint: "quad" },
      fragment: { module, entryPoint: "paint", targets: [{ format: f }] },
      primitive: { topology: "triangle-strip" },
    });
  context.configure({ device, format, alphaMode: "opaque" });
  gpu = { ...canvas, onScreen: pipeline(format), offScreen: pipeline("rgba8unorm") };
  return `${renderer}${mutant ? " (shader mutant)" : ""}`;
}

/** As paint-worker.js's: centred, rounded down to a whole pixel, panned; turned clockwise, then flipped. */
function corners(frame, view, width, height, dpr) {
  const v = { fit: true, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false, ...view };
  const q = (((v.rotate / 90) % 4) + 4) % 4;
  if (!Number.isInteger(q)) throw new Error(`rotation ${v.rotate} is not a quarter turn`);
  const dw = q % 2 ? frame.height : frame.width;
  const dh = q % 2 ? frame.width : frame.height;
  const s = (v.fit ? Math.min(width / dw, height / dh) : 1) * v.zoom;
  const x0 = Math.floor((width - s * dw) / 2) + v.panX * dpr;
  const y0 = Math.floor((height - s * dh) / 2) + v.panY * dpr;
  return [[0, 0], [1, 0], [0, 1], [1, 1]].map(([cx, cy]) => {
    const a = v.flipH ? 1 - cx : cx;
    const b = v.flipV ? 1 - cy : cy;
    const uv = [[a, b], [b, 1 - a], [1 - a, 1 - b], [1 - b, a]][q];
    return [((x0 + cx * s * dw) / width) * 2 - 1, 1 - ((y0 + cy * s * dh) / height) * 2, ...uv];
  });
}

function texture(format, width, height, data, bytesPerRow) {
  const { device, usage } = gpu;
  const t = device.createTexture({ size: [width, height], format, usage: usage.GPUTextureUsage.TEXTURE_BINDING | usage.GPUTextureUsage.COPY_DST });
  device.queue.writeTexture({ texture: t }, data, { bytesPerRow }, [width, height]);
  return t;
}

function textures(frame, display) {
  const wide = frame.bits > 8;
  const row = frame.width * frame.components;
  if (cached.pixels !== frame.pixels) {
    cached.samples?.destroy();
    cached.samples = texture(wide ? "r16uint" : "r8uint", row, frame.height, frame.pixels, row * (wide ? 2 : 1));
    cached.pixels = frame.pixels;
  }
  const key = JSON.stringify([display.photometric, display.invert, display.rescale, display.voi, frame.cutShift, frame.bits, frame.signed, frame.components]);
  if (cached.key !== key) {
    cached.table?.destroy();
    cached.lookup = windowTable(frame, display);
    cached.table = texture("r8uint", 256, tableShape(frame).entries / 256, cached.lookup, 256);
    cached.key = key;
  }
}

function draw(target, pipeline, frame, place) {
  const { device, usage } = gpu;
  const bytes = new ArrayBuffer(UNIFORM_BYTES);
  new Float32Array(bytes, 0, 16).set(place.flat());
  new Uint32Array(bytes, 64, 2).set([frame ? tableShape(frame).offset : 0, frame?.components ?? 1]);
  const uniform = device.createBuffer({ size: UNIFORM_BYTES, usage: usage.GPUBufferUsage.UNIFORM | usage.GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(uniform, 0, bytes);
  const encoder = device.createCommandEncoder();
  const pass = encoder.beginRenderPass({ colorAttachments: [{ view: target.createView(), loadOp: "clear", storeOp: "store", clearValue: [0, 0, 0, 1] }] });
  if (frame) {
    pass.setPipeline(pipeline);
    pass.setBindGroup(
      0,
      device.createBindGroup({
        layout: pipeline.getBindGroupLayout(0),
        entries: [
          { binding: 0, resource: { buffer: uniform } },
          { binding: 1, resource: cached.samples.createView() },
          { binding: 2, resource: cached.table.createView() },
        ],
      }),
    );
    pass.draw(4);
  }
  pass.end();
  return encoder;
}

export async function paint({ frame, display, width, height, dpr }) {
  const t0 = performance.now();
  const { device, context } = gpu;
  if (frame) textures(frame, display);
  const target = context.getCurrentTexture();
  const place = frame ? corners(frame, display.view, width, height, dpr) : [];
  device.queue.submit([draw(target, gpu.onScreen, frame, place).finish()]);
  context.present();
  const i = frame && globalThis.scope?.indexOf.get(frame.pixels);
  if (i !== undefined && !globalThis.scope.checks.some((c) => c.i === i)) globalThis.scope.checks.push(await check(i, frame));
  return { ms: performance.now() - t0, uploaded: true, pixels: null, drawn: now() };
}

/** C4 (the server's digest), C5 (the buffer is the native one) and C6 (painted at 1:1 is the table at each sample). */
async function check(i, frame) {
  const { core, meta } = globalThis.scope;
  const address = core.address(frame.pixels);
  const held = core.heldAddress(i);
  const digest = core.xxh3(frame.pixels);
  const server = meta.digests?.frames?.[i] ?? null;
  return { i, sameMemory: address !== 0 && address === held, digest, server, digestEqual: digest === server, ...(await painted(frame)) };
}

async function painted(frame) {
  const { device, usage } = gpu;
  const { width: w, height: h } = frame;
  const target = device.createTexture({ size: [w, h], format: "rgba8unorm", usage: usage.GPUTextureUsage.RENDER_ATTACHMENT | usage.GPUTextureUsage.COPY_SRC });
  const stride = Math.ceil((w * 4) / ROW_ALIGN) * ROW_ALIGN;
  const out = device.createBuffer({ size: stride * h, usage: usage.GPUBufferUsage.COPY_DST | usage.GPUBufferUsage.MAP_READ });
  const encoder = draw(target, gpu.offScreen, frame, corners(frame, { fit: false, zoom: 1 }, w, h, 1));
  encoder.copyTextureToBuffer({ texture: target }, { buffer: out, bytesPerRow: stride }, [w, h]);
  device.queue.submit([encoder.finish()]);
  await out.mapAsync(usage.GPUMapMode.READ);
  const rgba = new Uint8Array(out.getMappedRange());
  const samples = frame.bits > 8 ? new Uint16Array(frame.pixels) : new Uint8Array(frame.pixels);
  const { offset } = tableShape(frame);
  const mask = frame.bits > 8 ? 0xffff : 0xff;
  let wrong = 0;
  let maxDelta = 0;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      for (let k = 0; k < 3; k++) {
        const s = samples[(y * w + x) * frame.components + Math.min(k, frame.components - 1)];
        const d = Math.abs(rgba[y * stride + x * 4 + k] - cached.lookup[(s + offset) & mask]);
        if (d) wrong += 1;
        if (d > maxDelta) maxDelta = d;
      }
    }
  }
  out.unmap();
  out.destroy();
  target.destroy();
  return { paintedWrong: wrong, paintedMaxDelta: maxDelta, paintedSamples: w * h * 3 };
}
