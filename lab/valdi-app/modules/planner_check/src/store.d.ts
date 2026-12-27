// client/view/store.js, made CommonJS by lab/valdi-app/commonjs.sh: the part this screen calls.
export class FrameStore {
  constructor(options: { arrived: (i: number, frame: unknown) => void; budget?: number; frames?: number });
  near: number;
  put(i: number, frame: unknown): void;
  keys(): IterableIterator<number>;
}
